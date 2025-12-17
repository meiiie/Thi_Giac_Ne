/**
 * Gallery Component - Thư viện Ảnh
 * iPhone-style photo gallery with session folders, full-screen viewer, and zoom
 */
import React, { useState, useMemo, useRef } from 'react';
import { Upload, X, ChevronLeft, ChevronRight, Folder, Image as ImageIcon, Clock, Car, Trash2, ZoomIn, ZoomOut, RotateCcw } from 'lucide-react';
import { Button } from '../common/Button';
import { imagesApi } from '../../services/api';

const CLASS_STYLES = {
    car: { emoji: '🚗', color: 'text-emerald-400' },
    truck: { emoji: '🚚', color: 'text-red-400' },
    bus: { emoji: '🚌', color: 'text-blue-400' },
    motorcycle: { emoji: '🏍️', color: 'text-orange-400' },
};

export function Gallery({ images = [], onRefresh, onClearAll, loading }) {
    const [selectedImage, setSelectedImage] = useState(null);
    const [selectedImageIndex, setSelectedImageIndex] = useState(0);

    // Group images by session (date-hour)
    const sessions = useMemo(() => {
        const groups = {};
        images.forEach((img, idx) => {
            const date = new Date(img.timestamp * 1000);
            const sessionKey = `${date.toLocaleDateString()} ${date.getHours()}:00`;
            if (!groups[sessionKey]) {
                groups[sessionKey] = {
                    key: sessionKey,
                    date: date.toLocaleDateString(),
                    time: `${date.getHours()}:00 - ${date.getHours()}:59`,
                    images: []
                };
            }
            groups[sessionKey].images.push({ ...img, globalIndex: idx });
        });
        return Object.values(groups).sort((a, b) =>
            new Date(b.images[0].timestamp * 1000) - new Date(a.images[0].timestamp * 1000)
        );
    }, [images]);

    const openViewer = (image, index) => {
        setSelectedImage(image);
        setSelectedImageIndex(index);
    };

    const closeViewer = () => {
        setSelectedImage(null);
    };

    const goToPrev = () => {
        if (selectedImageIndex > 0) {
            setSelectedImageIndex(selectedImageIndex - 1);
            setSelectedImage(images[selectedImageIndex - 1]);
        }
    };

    const goToNext = () => {
        if (selectedImageIndex < images.length - 1) {
            setSelectedImageIndex(selectedImageIndex + 1);
            setSelectedImage(images[selectedImageIndex + 1]);
        }
    };

    const handleClearAll = async () => {
        if (window.confirm('Xóa tất cả ảnh đã chụp? Không thể hoàn tác.')) {
            await onClearAll();
        }
    };

    // Handle keyboard navigation
    React.useEffect(() => {
        const handleKeyDown = (e) => {
            if (!selectedImage) return;
            if (e.key === 'Escape') closeViewer();
            if (e.key === 'ArrowLeft') goToPrev();
            if (e.key === 'ArrowRight') goToNext();
        };
        window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [selectedImage, selectedImageIndex]);

    return (
        <div className="flex-1 flex flex-col overflow-hidden bg-theme-primary">
            {/* Header */}
            <div className="flex justify-between items-center px-6 py-4 border-b border-theme">
                <div>
                    <h2 className="text-xl font-bold text-theme-primary">Thư viện Sự kiện</h2>
                    <p className="text-sm text-theme-muted mt-0.5">
                        {images.length} ảnh • {sessions.length} phiên
                    </p>
                </div>
                <div className="flex items-center gap-2">
                    {images.length > 0 && (
                        <Button
                            variant="danger"
                            icon={Trash2}
                            onClick={handleClearAll}
                        >
                            Xóa tất cả
                        </Button>
                    )}
                    <Button
                        variant="secondary"
                        icon={Upload}
                        onClick={onRefresh}
                        disabled={loading}
                    >
                        {loading ? 'Đang tải...' : 'Làm mới'}
                    </Button>
                </div>
            </div>

            {/* Content */}
            <div className="flex-1 overflow-y-auto">
                {images.length === 0 ? (
                    <EmptyGallery />
                ) : (
                    <div className="p-4 space-y-6">
                        {sessions.map((session) => (
                            <SessionFolder
                                key={session.key}
                                session={session}
                                onImageClick={openViewer}
                            />
                        ))}
                    </div>
                )}
            </div>

            {/* Full-screen Image Viewer with Zoom */}
            {selectedImage && (
                <ImageViewer
                    image={selectedImage}
                    currentIndex={selectedImageIndex}
                    totalCount={images.length}
                    onClose={closeViewer}
                    onPrev={goToPrev}
                    onNext={goToNext}
                    hasPrev={selectedImageIndex > 0}
                    hasNext={selectedImageIndex < images.length - 1}
                />
            )}
        </div>
    );
}

function EmptyGallery() {
    return (
        <div className="flex flex-col items-center justify-center h-full text-center">
            <div className="w-20 h-20 rounded-2xl bg-theme-tertiary flex items-center justify-center mb-4">
                <ImageIcon size={32} className="text-theme-muted" />
            </div>
            <p className="text-lg text-theme-secondary font-medium">Chưa có Ảnh</p>
            <p className="text-sm text-theme-muted mt-1">
                Xử lý video để bắt đầu chụp
            </p>
        </div>
    );
}

function SessionFolder({ session, onImageClick }) {
    const [isExpanded, setIsExpanded] = useState(true);

    return (
        <div className="rounded-2xl overflow-hidden bg-theme-secondary border border-theme">
            {/* Folder Header */}
            <button
                onClick={() => setIsExpanded(!isExpanded)}
                className="w-full flex items-center gap-4 p-4 hover:bg-theme-tertiary transition-colors"
            >
                <div className="w-12 h-12 rounded-xl bg-indigo-500/10 flex items-center justify-center">
                    <Folder size={24} className="text-indigo-400" />
                </div>
                <div className="flex-1 text-left">
                    <div className="font-semibold text-theme-primary">{session.date}</div>
                    <div className="text-sm text-theme-muted flex items-center gap-2 mt-0.5">
                        <Clock size={12} />
                        <span>{session.time}</span>
                        <span>•</span>
                        <span>{session.images.length} ảnh</span>
                    </div>
                </div>
                <ChevronRight
                    size={20}
                    className={`text-theme-muted transition-transform ${isExpanded ? 'rotate-90' : ''}`}
                />
            </button>

            {/* Image Grid */}
            {isExpanded && (
                <div className="p-2 pt-0">
                    <div className="grid grid-cols-4 md:grid-cols-5 lg:grid-cols-6 xl:grid-cols-8 gap-1">
                        {session.images.map((img) => (
                            <GalleryThumbnail
                                key={img.id}
                                image={img}
                                onClick={() => onImageClick(img, img.globalIndex)}
                            />
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}

function GalleryThumbnail({ image, onClick }) {
    const style = CLASS_STYLES[image.class_name] || CLASS_STYLES.car;

    return (
        <button
            onClick={onClick}
            className="aspect-square relative overflow-hidden rounded-md group focus:outline-none focus:ring-2 focus:ring-indigo-500"
        >
            <img
                src={imagesApi.getImageUrl(image.id)}
                className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-200"
                alt={image.class_name}
                loading="lazy"
            />
            {/* Hover overlay */}
            <div className="absolute inset-0 bg-black/0 group-hover:bg-black/40 transition-colors flex items-end justify-center opacity-0 group-hover:opacity-100">
                <span className="text-white text-xs font-bold uppercase mb-2 px-2 py-1 rounded bg-black/50">
                    {style.emoji} {image.class_name}
                </span>
            </div>
        </button>
    );
}

function ImageViewer({ image, currentIndex, totalCount, onClose, onPrev, onNext, hasPrev, hasNext }) {
    const style = CLASS_STYLES[image.class_name] || CLASS_STYLES.car;
    const trackId = image.id.split('_')[1] || '000';
    const confidence = image.confidence ? Math.round(image.confidence * 100) : null;

    // Zoom state
    const [zoom, setZoom] = useState(1);
    const [pan, setPan] = useState({ x: 0, y: 0 });
    const [isDragging, setIsDragging] = useState(false);
    const dragStart = useRef({ x: 0, y: 0 });
    const imageRef = useRef(null);

    const handleZoomIn = () => setZoom(z => Math.min(z + 0.5, 5));
    const handleZoomOut = () => setZoom(z => Math.max(z - 0.5, 1));
    const handleResetZoom = () => { setZoom(1); setPan({ x: 0, y: 0 }); };

    // Mouse wheel zoom
    const handleWheel = (e) => {
        e.preventDefault();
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

    // Reset zoom when image changes
    React.useEffect(() => {
        setZoom(1);
        setPan({ x: 0, y: 0 });
    }, [image]);

    return (
        <div
            className="fixed inset-0 z-50 bg-black/95 flex flex-col"
            onClick={onClose}
        >
            {/* Top Bar */}
            <div
                className="flex items-center justify-between px-6 py-4"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="flex items-center gap-4">
                    <span className="text-2xl">{style.emoji}</span>
                    <div>
                        <div className={`text-lg font-bold uppercase ${style.color}`}>
                            {image.class_name}
                        </div>
                        <div className="text-sm text-slate-500">
                            Theo dõi #{trackId} • {new Date(image.timestamp * 1000).toLocaleString()}
                        </div>
                    </div>
                </div>

                <div className="flex items-center gap-4">
                    {/* Zoom Controls */}
                    <div className="flex items-center gap-1 bg-slate-800 rounded-lg p-1">
                        <button
                            onClick={handleZoomOut}
                            disabled={zoom <= 1}
                            className="w-8 h-8 flex items-center justify-center rounded hover:bg-slate-700 disabled:opacity-30 transition-colors"
                        >
                            <ZoomOut size={16} className="text-white" />
                        </button>
                        <span className="text-xs text-white font-mono px-2">{Math.round(zoom * 100)}%</span>
                        <button
                            onClick={handleZoomIn}
                            disabled={zoom >= 5}
                            className="w-8 h-8 flex items-center justify-center rounded hover:bg-slate-700 disabled:opacity-30 transition-colors"
                        >
                            <ZoomIn size={16} className="text-white" />
                        </button>
                        {zoom > 1 && (
                            <button
                                onClick={handleResetZoom}
                                className="w-8 h-8 flex items-center justify-center rounded hover:bg-slate-700 transition-colors"
                            >
                                <RotateCcw size={14} className="text-white" />
                            </button>
                        )}
                    </div>

                    {/* Counter */}
                    <span className="text-slate-400 text-sm">
                        {currentIndex + 1} / {totalCount}
                    </span>

                    {/* Stats */}
                    {confidence && (
                        <div className="text-right">
                            <span className="text-white font-bold">{confidence}%</span>
                            <span className="text-slate-500 text-sm ml-1">độ tin cậy</span>
                        </div>
                    )}

                    {/* Close Button */}
                    <button
                        onClick={onClose}
                        className="w-10 h-10 rounded-full bg-slate-800 hover:bg-slate-700 flex items-center justify-center transition-colors"
                    >
                        <X size={20} className="text-white" />
                    </button>
                </div>
            </div>

            {/* Image with Zoom */}
            <div
                className="flex-1 flex items-center justify-center p-4 relative overflow-hidden"
                onClick={(e) => e.stopPropagation()}
                onWheel={handleWheel}
                onMouseDown={handleMouseDown}
                onMouseMove={handleMouseMove}
                onMouseUp={handleMouseUp}
                onMouseLeave={handleMouseUp}
                style={{ cursor: zoom > 1 ? (isDragging ? 'grabbing' : 'grab') : 'default' }}
            >
                {/* Prev Button */}
                {hasPrev && (
                    <button
                        onClick={onPrev}
                        className="absolute left-4 w-12 h-12 rounded-full bg-black/50 hover:bg-black/80 flex items-center justify-center transition-colors z-10"
                    >
                        <ChevronLeft size={24} className="text-white" />
                    </button>
                )}

                {/* Full Image with Zoom */}
                <img
                    ref={imageRef}
                    src={imagesApi.getImageUrl(image.id)}
                    className="max-h-full max-w-full object-contain rounded-lg transition-transform duration-100"
                    alt={image.class_name}
                    style={{
                        transform: `scale(${zoom}) translate(${pan.x / zoom}px, ${pan.y / zoom}px)`,
                    }}
                    draggable={false}
                />

                {/* Next Button */}
                {hasNext && (
                    <button
                        onClick={onNext}
                        className="absolute right-4 w-12 h-12 rounded-full bg-black/50 hover:bg-black/80 flex items-center justify-center transition-colors z-10"
                    >
                        <ChevronRight size={24} className="text-white" />
                    </button>
                )}
            </div>

            {/* Bottom Info */}
            <div
                className="px-6 py-4 flex items-center justify-center gap-8 text-sm"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="text-center">
                    <div className="text-slate-500">Khung hình</div>
                    <div className="text-white font-mono">#{image.frame || 'N/A'}</div>
                </div>
                <div className="text-center">
                    <div className="text-slate-500">Vùng</div>
                    <div className="text-white">{image.region || 'Đường đếm'}</div>
                </div>
                <div className="text-center">
                    <div className="text-slate-500">Thời gian</div>
                    <div className="text-white">{new Date(image.timestamp * 1000).toLocaleTimeString()}</div>
                </div>
            </div>
        </div>
    );
}

