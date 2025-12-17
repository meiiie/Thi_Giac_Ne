"""
Settings and Static Image Detection API Endpoints
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import numpy as np
import cv2
import io
import os
import logging

from backend.app.core.runtime_settings import settings_manager
from backend.app.services.static_storage import static_storage
from backend.app.services.vision.detector import YOLODetector
from backend.app.core.config import settings as app_settings

logger = logging.getLogger(__name__)
router = APIRouter()

# Lazy-loaded detector for static images
_static_detector: Optional[YOLODetector] = None

def get_static_detector() -> YOLODetector:
    """Get or create detector for static images"""
    global _static_detector
    if _static_detector is None:
        runtime = settings_manager.get_all()
        _static_detector = YOLODetector(
            model_path=app_settings.MODEL_PATH,
            conf_threshold=runtime['detection']['conf_threshold'],
            iou_threshold=runtime['detection']['iou_threshold']
        )
    return _static_detector


# ============ Settings Endpoints ============

class DetectionSettingsUpdate(BaseModel):
    conf_threshold: Optional[float] = Field(None, ge=0.1, le=1.0)
    iou_threshold: Optional[float] = Field(None, ge=0.1, le=1.0)


class TrackingSettingsUpdate(BaseModel):
    max_age: Optional[int] = Field(None, ge=1, le=120)
    min_hits: Optional[int] = Field(None, ge=1, le=10)
    iou_threshold: Optional[float] = Field(None, ge=0.05, le=1.0)


@router.get("/settings")
def get_settings():
    """Get current detection and tracking settings"""
    return settings_manager.get_all()


@router.put("/settings/detection")
def update_detection_settings(update: DetectionSettingsUpdate):
    """Update detection settings (confidence, IoU)"""
    global _static_detector
    
    updates = {k: v for k, v in update.model_dump().items() if v is not None}
    if updates:
        result = settings_manager.update_detection(updates)
        # Reset static detector to apply new settings
        _static_detector = None
        return {"status": "updated", "detection": result.model_dump()}
    return {"status": "no_changes"}


@router.put("/settings/tracking")
def update_tracking_settings(update: TrackingSettingsUpdate):
    """Update tracking settings (max_age, min_hits, iou)"""
    updates = {k: v for k, v in update.model_dump().items() if v is not None}
    if updates:
        result = settings_manager.update_tracking(updates)
        return {"status": "updated", "tracking": result.model_dump()}
    return {"status": "no_changes"}


@router.post("/settings/reset")
def reset_settings():
    """Reset all settings to defaults"""
    global _static_detector
    settings_manager.reset()
    _static_detector = None
    return {"status": "reset", "settings": settings_manager.get_all()}


# ============ Static Image Detection ============

CLASS_COLORS = {
    2: (0, 255, 0),    # car - green
    3: (0, 165, 255),  # motorcycle - orange
    5: (255, 0, 0),    # bus - blue
    7: (0, 0, 255),    # truck - red
}


@router.post("/detect-image")
async def detect_image(file: UploadFile = File(...)):
    """
    Detect and count vehicles in uploaded image.
    Saves result to static image storage (separate from video).
    """
    # Validate file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(400, "File must be an image")
    
    try:
        # Read image
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(400, "Could not decode image")
        
        # Get detector with current settings
        detector = get_static_detector()
        
        # Run detection
        detections = detector.detect(image, classes=app_settings.COUNTING_CLASSES)
        
        # Create annotated image and crop vehicles
        annotated = image.copy()
        vehicle_crops = []
        
        for idx, det in enumerate(detections):
            x1, y1, x2, y2 = det['bbox']
            cls = det['cls']
            cls_name = det['cls_name']
            conf = det['conf']
            
            # Draw on annotated image
            color = CLASS_COLORS.get(cls, (0, 255, 0))
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Label
            label = f"{cls_name} {conf:.2f}"
            (lw, lh), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(annotated, (x1, y1 - lh - 10), (x1 + lw, y1), color, -1)
            cv2.putText(annotated, label, (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Crop vehicle
            crop = image[max(0, y1):min(image.shape[0], y2), max(0, x1):min(image.shape[1], x2)]
            if crop.size > 0:
                vehicle_crops.append({
                    'index': idx,
                    'image': crop.copy(),
                    'class_name': cls_name,
                    'confidence': conf,
                    'bbox': det['bbox']
                })
        
        # Count by class
        counts = {}
        for det in detections:
            cls_name = det['cls_name']
            counts[cls_name] = counts.get(cls_name, 0) + 1
        
        # Save to static storage
        image_id = static_storage.save_result(
            original=image,
            annotated=annotated,
            detections=detections,
            source_filename=file.filename,
            vehicle_crops=vehicle_crops
        )
        
        return {
            "status": "success",
            "image_id": image_id,
            "filename": file.filename,
            "total_vehicles": len(detections),
            "counts": counts,
            "detections": [
                {
                    "class": d['cls_name'],
                    "confidence": round(d['conf'], 3),
                    "bbox": d['bbox']
                }
                for d in detections
            ]
        }
        
    except Exception as e:
        logger.error(f"Image detection failed: {e}")
        raise HTTPException(500, f"Detection failed: {str(e)}")


@router.get("/static-images")
def get_static_images():
    """Get all static image detection results"""
    return static_storage.get_all()


@router.get("/static-image/{image_id}")
def get_static_image(image_id: str, type: str = "annotated"):
    """
    Get static image by ID.
    type: 'annotated' (default) or 'original'
    """
    result = static_storage.get_by_id(image_id)
    if not result:
        raise HTTPException(404, "Image not found")
    
    image = result.annotated_image if type == "annotated" else result.original_image
    _, buffer = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 90])
    
    return StreamingResponse(
        io.BytesIO(buffer.tobytes()),
        media_type="image/jpeg"
    )


@router.get("/static-image/{image_id}/crop/{crop_idx}")
def get_static_crop(image_id: str, crop_idx: int):
    """Get specific vehicle crop from static detection"""
    result = static_storage.get_by_id(image_id)
    if not result:
        raise HTTPException(404, "Image not found")
    
    if crop_idx < 0 or crop_idx >= len(result.vehicle_crops):
        raise HTTPException(404, "Crop not found")
    
    crop = result.vehicle_crops[crop_idx]['image']
    _, buffer = cv2.imencode('.jpg', crop, [cv2.IMWRITE_JPEG_QUALITY, 90])
    
    return StreamingResponse(
        io.BytesIO(buffer.tobytes()),
        media_type="image/jpeg"
    )
