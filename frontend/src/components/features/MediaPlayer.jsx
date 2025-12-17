/**
 * MediaPlayer Component - Trình phát Video và Hình ảnh
 */
import React, { useState, useRef, useEffect } from 'react';
import { Video, Image as ImageIcon, Upload, Loader, Camera, Pencil, Play, Pause, Square, FileVideo } from 'lucide-react';
import { staticImageApi, countingLineApi } from '../../services/api';
import { LineDrawer } from './LineDrawer';
import { ZoomableMedia } from './ZoomableMedia';

const CLASS_STYLES = {
    car: { emoji: '🚗', color: 'text-emerald-400' },
    truck: { emoji: '🚚', color: 'text-red-400' },
    bus: { emoji: '🚌', color: 'text-blue-400' },
    motorcycle: { emoji: '🏍️', color: 'text-orange-400' },
};

export function MediaPlayer({
    videoUrl,
    previewUrl,
    videoPath,
    status,
    frameIdx,
    isProcessing,
    onStreamError,
    onImportVideo,
    onStart,
    onStop,
    onPause,
    onResume
}) {
    const [mode, setMode] = useState('video'); // 'video' or 'image'
    const [imageResult, setImageResult] = useState(null);
    const [uploading, setUploading] = useState(false);
    const [drawingMode, setDrawingMode] = useState(false);
    const [customLine, setCustomLine] = useState(null);
    const [videoDimensions, setVideoDimensions] = useState({ width: 1280, height: 720 });
    const fileInputRef = useRef(null);
    const previewContainerRef = useRef(null);
    const previewImgRef = useRef(null);

    // Get video dimensions from preview image
    const handlePreviewLoad = (e) => {
        const img = e.target;
        setVideoDimensions({
            width: img.naturalWidth,
            height: img.naturalHeight
        });
    };

    // Handle line change from LineDrawer
    const handleLineChange = async (line) => {
        setCustomLine(line);
        if (line) {
            try {
                await countingLineApi.setLine(line);
                console.log('Counting line set:', line);
            } catch (err) {
                console.error('Failed to set counting line:', err);
            }
        } else {
            try {
                await countingLineApi.clearLine();
                console.log('Counting line cleared');
            } catch (err) {
                console.error('Failed to clear counting line:', err);
            }
        }
    };

    // Toggle drawing mode
    const toggleDrawingMode = () => {
        setDrawingMode(!drawingMode);
    };

    const handleImageUpload = async (file) => {
        if (!file || !file.type.startsWith('image/')) return;

        setUploading(true);
        try {
            const result = await staticImageApi.detectImage(file);
            setImageResult(result);
        } catch (e) {
            alert('Lỗi phát hiện: ' + e.message);
        } finally {
            setUploading(false);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        const file = e.dataTransfer.files[0];
        if (file?.type.startsWith('image/')) {
            handleImageUpload(file);
        }
    };

    const handleFileSelect = (e) => {
        const file = e.target.files[0];
        if (file) handleImageUpload(file);
    };

    const showLive = videoUrl && isProcessing;
    const showPreview = !videoUrl && previewUrl;
    const showStartButton = videoPath && (!isProcessing || showPreview);

    return (
        <div className="h-full flex flex-col bg-theme-tertiary rounded-2xl border border-theme overflow-hidden">
            {/* Mode Tabs + Controls */}
            <div className="flex items-center gap-1 p-2 bg-theme-secondary border-b border-theme">
                <ModeTab
                    active={mode === 'video'}
                    onClick={() => setMode('video')}
                    icon={Video}
                    label="Video"
                />
                <ModeTab
                    active={mode === 'image'}
                    onClick={() => setMode('image')}
                    icon={ImageIcon}
                    label="Hình ảnh"
                />

                {/* Draw Line Button - only show when preview is available */}
                {showPreview && mode === 'video' && (
                    <button
                        onClick={toggleDrawingMode}
                        className={`
                            flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all ml-1
                            ${drawingMode
                                ? 'bg-red-500/20 text-red-400 border border-red-500/30'
                                : 'bg-theme-tertiary text-theme-secondary hover:text-theme-primary'
                            }
                        `}
                    >
                        <Pencil size={12} />
                        {drawingMode ? 'Thoát' : 'Vẽ đường'}
                    </button>
                )}

                {/* Spacer */}
                <div className="flex-1" />

                {/* Video Controls - in tab bar */}
                {mode === 'video' && (
                    <div className="flex items-center gap-1.5">
                        {/* Import Button */}
                        <button
                            onClick={onImportVideo}
                            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-theme-tertiary text-theme-secondary hover:text-theme-primary transition-all"
                        >
                            <FileVideo size={14} />
                            Nhập video
                        </button>

                        {/* Start Button */}
                        {showStartButton && (
                            <button
                                onClick={onStart}
                                className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg text-xs font-semibold bg-gradient-to-r from-indigo-600 to-indigo-500 text-white hover:from-indigo-500 hover:to-indigo-400 transition-all shadow-lg shadow-indigo-500/30"
                            >
                                <Play size={14} />
                                Bắt đầu
                            </button>
                        )}

                        {/* Processing controls */}
                        {isProcessing && (
                            <>
                                {status === 'running' ? (
                                    <button
                                        onClick={onPause}
                                        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-amber-500/20 text-amber-400 border border-amber-500/30 hover:bg-amber-500/30 transition-all"
                                    >
                                        <Pause size={14} />
                                        Tạm dừng
                                    </button>
                                ) : status === 'paused' && (
                                    <button
                                        onClick={onResume}
                                        className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/30 transition-all"
                                    >
                                        <Play size={14} />
                                        Tiếp tục
                                    </button>
                                )}
                                <button
                                    onClick={onStop}
                                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-red-500/20 text-red-400 border border-red-500/30 hover:bg-red-500/30 transition-all"
                                >
                                    <Square size={14} />
                                    Dừng
                                </button>
                            </>
                        )}
                    </div>
                )}

                {/* Status Badge */}
                <div className="flex items-center gap-2 px-3 py-1 rounded-full bg-theme-tertiary text-xs ml-2">
                    <div className={`w-1.5 h-1.5 rounded-full ${status === 'running' ? 'bg-red-500 animate-pulse' : 'bg-slate-500'}`} />
                    <span className="text-theme-secondary">
                        {status === 'running' ? 'ĐANG CHẠY' : status === 'paused' ? 'TẠM DỪNG' : 'SẴN SÀNG'}
                    </span>
                </div>
            </div>

            {/* Content */}
            <div className="flex-1 flex items-center justify-center relative bg-black/30">
                {mode === 'video' ? (
                    // Video Mode
                    <>
                        {showLive && (
                            <ZoomableMedia
                                src={videoUrl}
                                alt="Luồng trực tiếp"
                                onError={onStreamError}
                                showControls={true}
                                resetOnSrcChange={false}
                            />
                        )}

                        {showPreview && (
                            <div ref={previewContainerRef} className="relative">
                                <img
                                    ref={previewImgRef}
                                    src={previewUrl}
                                    className={`max-w-full max-h-full object-contain ${drawingMode ? 'opacity-90' : 'opacity-70'}`}
                                    alt="Xem trước"
                                    onLoad={handlePreviewLoad}
                                />

                                {/* Line Drawer Overlay */}
                                {drawingMode && (
                                    <LineDrawer
                                        containerRef={previewContainerRef}
                                        videoWidth={videoDimensions.width}
                                        videoHeight={videoDimensions.height}
                                        onLineChange={handleLineChange}
                                        initialLine={customLine}
                                        disabled={false}
                                    />
                                )}

                                {!drawingMode && (
                                    <div className="absolute inset-0 flex items-center justify-center">
                                        <div className="px-4 py-2 bg-black/70 rounded-lg text-sm text-white/80">
                                            {customLine ? 'Đã đặt đường đếm. Nhấn Bắt đầu' : 'Vẽ đường đếm hoặc nhấn Bắt đầu'}
                                        </div>
                                    </div>
                                )}
                            </div>
                        )}

                        {!showLive && !showPreview && (
                            <div className="text-center text-theme-muted">
                                <Video size={48} className="mx-auto mb-3 opacity-30" />
                                <p className="text-theme-secondary">Chưa có Video</p>
                                <p className="text-xs text-theme-muted mb-4">Nhập video để bắt đầu</p>
                                <button
                                    onClick={onImportVideo}
                                    className="px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium transition-colors"
                                >
                                    Nhập Video
                                </button>
                            </div>
                        )}
                    </>
                ) : (
                    // Image Mode
                    <>
                        {uploading ? (
                            <div className="text-center">
                                <Loader size={48} className="mx-auto mb-3 text-indigo-400 animate-spin" />
                                <p className="text-theme-secondary">Đang phân tích hình ảnh...</p>
                            </div>
                        ) : imageResult ? (
                            // Show detection result centered with option to upload new
                            <div className="flex flex-col items-center gap-4 p-4">
                                <ZoomableMedia
                                    src={staticImageApi.getImageUrl(imageResult.image_id)}
                                    alt="Kết quả phát hiện"
                                    className="rounded-lg"
                                    showControls={true}
                                />
                                <button
                                    onClick={() => {
                                        setImageResult(null);
                                        fileInputRef.current?.click();
                                    }}
                                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-medium transition-colors"
                                >
                                    <Upload size={16} />
                                    Tải ảnh mới
                                </button>
                            </div>
                        ) : (
                            // Compact upload area
                            <div
                                onDragOver={(e) => e.preventDefault()}
                                onDrop={handleDrop}
                                onClick={() => fileInputRef.current?.click()}
                                className="flex flex-col items-center gap-3 p-8 rounded-xl border-2 border-dashed border-theme hover:border-indigo-500/50 cursor-pointer transition-all"
                            >
                                <input
                                    ref={fileInputRef}
                                    type="file"
                                    accept="image/*"
                                    onChange={handleFileSelect}
                                    className="hidden"
                                />
                                <Camera size={32} className="text-theme-muted" />
                                <div className="text-center">
                                    <p className="text-theme-secondary text-sm">Kéo ảnh vào đây hoặc click để chọn</p>
                                    <p className="text-[10px] text-theme-muted mt-1">Hỗ trợ JPG, PNG</p>
                                </div>
                            </div>
                        )}
                    </>
                )}
            </div>

            {/* Footer */}
            <div className="bg-theme-secondary border-t border-theme p-2 px-4 flex justify-between text-xs text-theme-muted">
                {mode === 'video' ? (
                    <>
                        <span className="truncate max-w-md">{videoPath || "Chưa chọn file"}</span>
                        <span>Khung hình: {frameIdx}</span>
                    </>
                ) : (
                    <>
                        <span>{imageResult ? imageResult.filename : 'Chưa có ảnh'}</span>
                        {imageResult && (
                            <span className="flex items-center gap-2">
                                {Object.entries(imageResult.counts || {}).map(([cls, count]) => (
                                    <span key={cls}>{CLASS_STYLES[cls]?.emoji} {count}</span>
                                ))}
                                <span className="font-bold text-theme-primary">= {imageResult.total_vehicles}</span>
                            </span>
                        )}
                    </>
                )}
            </div>
        </div>
    );
}

function ModeTab({ active, onClick, icon: Icon, label }) {
    return (
        <button
            onClick={onClick}
            className={`
                flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium transition-all
                ${active
                    ? 'bg-indigo-500/20 text-indigo-400 border border-indigo-500/30'
                    : 'text-theme-secondary hover:text-theme-primary hover:bg-theme-tertiary'
                }
            `}
        >
            <Icon size={14} />
            {label}
        </button>
    );
}

