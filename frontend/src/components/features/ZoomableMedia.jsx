/**
 * ZoomableMedia Component - Component hỗ trợ Zoom In/Out
 * Dùng cho cả video preview, live stream, và ảnh tĩnh
 */
import React, { useState, useRef, useEffect } from 'react';
import { ZoomIn, ZoomOut, RotateCcw, Move } from 'lucide-react';

export function ZoomableMedia({
    src,
    alt = '',
    className = '',
    onError,
    onLoad,
    showControls = true,
    resetOnSrcChange = true
}) {
    const [zoom, setZoom] = useState(1);
    const [pan, setPan] = useState({ x: 0, y: 0 });
    const [isDragging, setIsDragging] = useState(false);
    const dragStart = useRef({ x: 0, y: 0 });
    const containerRef = useRef(null);

    // Zoom functions
    const handleZoomIn = () => setZoom(z => Math.min(z + 0.5, 5));
    const handleZoomOut = () => setZoom(z => Math.max(z - 0.5, 1));
    const handleResetZoom = () => { setZoom(1); setPan({ x: 0, y: 0 }); };

    // Mouse wheel zoom
    const handleWheel = (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (e.deltaY < 0) handleZoomIn();
        else handleZoomOut();
    };

    // Pan functionality
    const handleMouseDown = (e) => {
        if (zoom > 1) {
            setIsDragging(true);
            dragStart.current = { x: e.clientX - pan.x, y: e.clientY - pan.y };
        }
    };

    const handleMouseMove = (e) => {
        if (isDragging && zoom > 1) {
            setPan({
                x: e.clientX - dragStart.current.x,
                y: e.clientY - dragStart.current.y
            });
        }
    };

    const handleMouseUp = () => setIsDragging(false);

    // Reset zoom when src changes
    useEffect(() => {
        if (resetOnSrcChange) {
            setZoom(1);
            setPan({ x: 0, y: 0 });
        }
    }, [src, resetOnSrcChange]);

    // Keyboard shortcuts
    useEffect(() => {
        const handleKeyDown = (e) => {
            if (e.key === '+' || e.key === '=') handleZoomIn();
            if (e.key === '-') handleZoomOut();
            if (e.key === '0') handleResetZoom();
        };
        window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, []);

    return (
        <div className="relative w-full h-full flex flex-col">
            {/* Zoom Controls */}
            {showControls && (
                <div className="absolute top-2 right-2 z-20 flex items-center gap-1 bg-black/60 backdrop-blur-sm rounded-lg p-1">
                    <button
                        onClick={handleZoomOut}
                        disabled={zoom <= 1}
                        className="w-7 h-7 flex items-center justify-center rounded hover:bg-white/10 disabled:opacity-30 transition-colors"
                        title="Thu nhỏ (-)"
                    >
                        <ZoomOut size={14} className="text-white" />
                    </button>
                    <span className="text-[10px] text-white font-mono px-1.5 min-w-[40px] text-center">
                        {Math.round(zoom * 100)}%
                    </span>
                    <button
                        onClick={handleZoomIn}
                        disabled={zoom >= 5}
                        className="w-7 h-7 flex items-center justify-center rounded hover:bg-white/10 disabled:opacity-30 transition-colors"
                        title="Phóng to (+)"
                    >
                        <ZoomIn size={14} className="text-white" />
                    </button>
                    {zoom > 1 && (
                        <button
                            onClick={handleResetZoom}
                            className="w-7 h-7 flex items-center justify-center rounded hover:bg-white/10 transition-colors"
                            title="Đặt lại (0)"
                        >
                            <RotateCcw size={12} className="text-white" />
                        </button>
                    )}
                </div>
            )}

            {/* Zoom hint */}
            {zoom > 1 && (
                <div className="absolute bottom-2 left-1/2 -translate-x-1/2 z-20 flex items-center gap-1.5 px-2 py-1 bg-black/60 backdrop-blur-sm rounded text-[10px] text-white/70">
                    <Move size={10} />
                    Kéo để di chuyển
                </div>
            )}

            {/* Image container */}
            <div
                ref={containerRef}
                className="flex-1 flex items-center justify-center overflow-hidden"
                onWheel={handleWheel}
                onMouseDown={handleMouseDown}
                onMouseMove={handleMouseMove}
                onMouseUp={handleMouseUp}
                onMouseLeave={handleMouseUp}
                style={{ cursor: zoom > 1 ? (isDragging ? 'grabbing' : 'grab') : 'default' }}
            >
                <img
                    src={src}
                    alt={alt}
                    className={`max-w-full max-h-full object-contain transition-transform duration-75 ${className}`}
                    style={{
                        transform: `scale(${zoom}) translate(${pan.x / zoom}px, ${pan.y / zoom}px)`,
                    }}
                    draggable={false}
                    onError={onError}
                    onLoad={onLoad}
                />
            </div>
        </div>
    );
}

export default ZoomableMedia;
