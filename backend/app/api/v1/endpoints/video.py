
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from backend.app.services.engine import engine
from backend.app.schemas.command import ImageInfo
from typing import List
import cv2
import io

router = APIRouter()

@router.get("/images", response_model=List[ImageInfo])
def get_gallery_images(limit: int = 100):
    if not engine.storage:
        return []
    images = engine.storage.get_all_images()
    result = []
    for img in images[-limit:]:
        result.append(ImageInfo(
            id=img.image_id,
            class_name=img.class_name,
            timestamp=img.timestamp,
            region=img.region_name,
            frame=img.frame_number
        ))
    return result

@router.delete("/images")
def clear_gallery_images():
    """Clear all captured images from the gallery"""
    if engine.storage:
        engine.storage.clear_all()
    return {"status": "cleared", "message": "All images deleted"}

@router.get("/image/{image_id}")
def get_image_content(image_id: str):
    if not engine.storage:
        raise HTTPException(status_code=404, detail="Storage not ready")
    img_obj = engine.storage.get_image_by_id(image_id)
    if not img_obj:
        raise HTTPException(status_code=404, detail="Image not found")
    
    img_bgr = cv2.cvtColor(img_obj.image_data, cv2.COLOR_RGB2BGR)
    _, img_encoded = cv2.imencode('.jpg', img_bgr)
    return StreamingResponse(io.BytesIO(img_encoded.tobytes()), media_type="image/jpeg")

def generate_mjpeg_stream():
    while True:
        if engine.status in ["stopped", "error"]:
            break
        if engine.frame_queue.empty():
            import time
            time.sleep(0.01)
            continue
        
        frame = engine.frame_queue.get()
        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret: continue
        yield (b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')

@router.get("/feed")
def video_feed():
    return StreamingResponse(generate_mjpeg_stream(), media_type='multipart/x-mixed-replace; boundary=frame')
