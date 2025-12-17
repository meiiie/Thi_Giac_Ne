/**
 * LineDrawer Component
 * Canvas overlay for drawing counting line on video preview
 */
import React, { useRef, useState, useEffect, useCallback } from 'react';
import { MousePointer2, Trash2, Check, Move } from 'lucide-react';

export function LineDrawer({
    containerRef,
    videoWidth,
    videoHeight,
    onLineChange,
    initialLine = null,
    disabled = false
}) {
    const canvasRef = useRef(null);
    const [isDrawing, setIsDrawing] = useState(false);
    const [startPoint, setStartPoint] = useState(null);
    const [endPoint, setEndPoint] = useState(null);
    const [line, setLine] = useState(initialLine);

    // Get canvas coordinates from mouse event
    const getCanvasCoords = useCallback((e) => {
        const canvas = canvasRef.current;
        if (!canvas) return null;

        const rect = canvas.getBoundingClientRect();
        const scaleX = videoWidth / rect.width;
        const scaleY = videoHeight / rect.height;

        return {
            x: Math.round((e.clientX - rect.left) * scaleX),
            y: Math.round((e.clientY - rect.top) * scaleY),
            canvasX: e.clientX - rect.left,
            canvasY: e.clientY - rect.top
        };
    }, [videoWidth, videoHeight]);

    // Draw line on canvas
    const drawLine = useCallback(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const rect = canvas.getBoundingClientRect();

        // Clear canvas
        ctx.clearRect(0, 0, canvas.width, canvas.height);

        // Scale factors
        const scaleX = rect.width / videoWidth;
        const scaleY = rect.height / videoHeight;

        // Draw existing/current line
        const lineToDraw = line || (startPoint && endPoint ? [[startPoint.x, startPoint.y], [endPoint.x, endPoint.y]] : null);

        if (lineToDraw) {
            const [p1, p2] = lineToDraw;

            ctx.beginPath();
            ctx.moveTo(p1[0] * scaleX, p1[1] * scaleY);
            ctx.lineTo(p2[0] * scaleX, p2[1] * scaleY);

            // Main line
            ctx.strokeStyle = '#ef4444';
            ctx.lineWidth = 3;
            ctx.stroke();

            // Glow effect
            ctx.shadowColor = '#ef4444';
            ctx.shadowBlur = 10;
            ctx.stroke();
            ctx.shadowBlur = 0;

            // Draw endpoints
            [p1, p2].forEach(p => {
                ctx.beginPath();
                ctx.arc(p[0] * scaleX, p[1] * scaleY, 6, 0, Math.PI * 2);
                ctx.fillStyle = '#ef4444';
                ctx.fill();
                ctx.strokeStyle = 'white';
                ctx.lineWidth = 2;
                ctx.stroke();
            });

            // Draw direction arrow at midpoint
            const midX = ((p1[0] + p2[0]) / 2) * scaleX;
            const midY = ((p1[1] + p2[1]) / 2) * scaleY;

            ctx.beginPath();
            ctx.arc(midX, midY, 4, 0, Math.PI * 2);
            ctx.fillStyle = 'white';
            ctx.fill();
        }

        // Draw current drawing line
        if (isDrawing && startPoint && !line) {
            const canvas = canvasRef.current;
            const rect = canvas.getBoundingClientRect();

            if (endPoint) {
                ctx.beginPath();
                ctx.moveTo(startPoint.x * scaleX, startPoint.y * scaleY);
                ctx.lineTo(endPoint.x * scaleX, endPoint.y * scaleY);
                ctx.strokeStyle = 'rgba(239, 68, 68, 0.6)';
                ctx.lineWidth = 2;
                ctx.setLineDash([5, 5]);
                ctx.stroke();
                ctx.setLineDash([]);
            }
        }
    }, [line, startPoint, endPoint, isDrawing, videoWidth, videoHeight]);

    // Update canvas size and redraw
    useEffect(() => {
        const canvas = canvasRef.current;
        const container = containerRef?.current;
        if (!canvas || !container) return;

        const updateSize = () => {
            const rect = container.getBoundingClientRect();
            canvas.width = rect.width;
            canvas.height = rect.height;
            drawLine();
        };

        updateSize();
        window.addEventListener('resize', updateSize);
        return () => window.removeEventListener('resize', updateSize);
    }, [containerRef, drawLine]);

    // Redraw when line changes
    useEffect(() => {
        drawLine();
    }, [drawLine]);

    // Mouse handlers
    const handleMouseDown = (e) => {
        if (disabled || line) return;

        const coords = getCanvasCoords(e);
        if (!coords) return;

        setIsDrawing(true);
        setStartPoint({ x: coords.x, y: coords.y });
        setEndPoint(null);
    };

    const handleMouseMove = (e) => {
        if (!isDrawing || disabled) return;

        const coords = getCanvasCoords(e);
        if (!coords) return;

        setEndPoint({ x: coords.x, y: coords.y });
    };

    const handleMouseUp = (e) => {
        if (!isDrawing || disabled) return;

        const coords = getCanvasCoords(e);
        if (!coords || !startPoint) {
            setIsDrawing(false);
            return;
        }

        // Create line if distance is sufficient
        const dx = coords.x - startPoint.x;
        const dy = coords.y - startPoint.y;
        const distance = Math.sqrt(dx * dx + dy * dy);

        if (distance > 20) {
            const newLine = [[startPoint.x, startPoint.y], [coords.x, coords.y]];
            setLine(newLine);
            onLineChange?.(newLine);
        }

        setIsDrawing(false);
        setStartPoint(null);
        setEndPoint(null);
    };

    const handleClear = () => {
        setLine(null);
        setStartPoint(null);
        setEndPoint(null);
        onLineChange?.(null);
    };

    return (
        <>
            {/* Canvas overlay */}
            <canvas
                ref={canvasRef}
                className="absolute inset-0 z-10"
                style={{ cursor: disabled ? 'default' : (line ? 'default' : 'crosshair') }}
                onMouseDown={handleMouseDown}
                onMouseMove={handleMouseMove}
                onMouseUp={handleMouseUp}
                onMouseLeave={() => {
                    if (isDrawing) {
                        setIsDrawing(false);
                        setStartPoint(null);
                        setEndPoint(null);
                    }
                }}
            />

            {/* Controls */}
            <div className="absolute top-2 left-2 z-20 flex items-center gap-2">
                {!line && !disabled && (
                    <div className="flex items-center gap-1.5 px-2 py-1 rounded-lg bg-black/70 text-xs text-white/80">
                        <MousePointer2 size={12} />
                        Click and drag to draw line
                    </div>
                )}

                {line && (
                    <>
                        <div className="flex items-center gap-1.5 px-2 py-1 rounded-lg bg-emerald-500/20 text-xs text-emerald-400 border border-emerald-500/30">
                            <Check size={12} />
                            Line set
                        </div>
                        <button
                            onClick={handleClear}
                            className="flex items-center gap-1 px-2 py-1 rounded-lg bg-red-500/20 text-xs text-red-400 border border-red-500/30 hover:bg-red-500/30 transition-colors"
                        >
                            <Trash2 size={12} />
                            Clear
                        </button>
                    </>
                )}
            </div>
        </>
    );
}
