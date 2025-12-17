/**
 * EventFeed Component
 * Real-time sidebar showing captured vehicle images
 * 
 * Design: Clean, large images without obstruction
 */
import React from 'react';
import { Camera, Car, Clock } from 'lucide-react';
import { imagesApi } from '../../services/api';

const CLASS_STYLES = {
    car: { emoji: '🚗', color: 'text-emerald-400', bg: 'bg-emerald-500' },
    truck: { emoji: '🚚', color: 'text-red-400', bg: 'bg-red-500' },
    bus: { emoji: '🚌', color: 'text-blue-400', bg: 'bg-blue-500' },
    motorcycle: { emoji: '🏍️', color: 'text-orange-400', bg: 'bg-orange-500' },
};

export function EventFeed({ images = [] }) {
    const latestImage = images[0];
    const historyImages = images.slice(1, 6);

    return (
        <div className="w-[380px] border-l border-theme bg-theme-secondary flex flex-col">
            {/* Header */}
            <div className="px-5 py-4 border-b border-theme">
                <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <Camera size={18} className="text-indigo-400" />
                        <span className="font-semibold text-theme-primary">Phát hiện Gần đây</span>
                    </div>
                    {images.length > 0 && (
                        <span className="text-xs px-2 py-1 rounded-full bg-indigo-500/20 text-indigo-300">
                            {images.length} đã bắt
                        </span>
                    )}
                </div>
            </div>

            {/* Content */}
            <div className="flex-1 overflow-y-auto p-4">
                {images.length === 0 ? (
                    <EmptyState />
                ) : (
                    <div className="space-y-4">
                        {/* Latest Detection - Large Card */}
                        {latestImage && <LatestCard image={latestImage} />}

                        {/* History */}
                        {historyImages.length > 0 && (
                            <>
                                <div className="flex items-center gap-2 pt-2">
                                    <Clock size={12} className="text-theme-muted" />
                                    <span className="text-[11px] text-theme-muted uppercase tracking-wider font-medium">
                                        Trước đó
                                    </span>
                                    <div className="flex-1 h-px bg-theme-tertiary"></div>
                                </div>
                                <div className="space-y-3">
                                    {historyImages.map((img) => (
                                        <HistoryCard key={img.id} image={img} />
                                    ))}
                                </div>
                            </>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}

function EmptyState() {
    return (
        <div className="flex flex-col items-center justify-center h-full text-center px-6">
            <Car size={40} className="text-theme-muted mb-4" />
            <p className="text-theme-secondary font-medium">Chưa có Phát hiện</p>
            <p className="text-xs text-theme-muted mt-1">
                Bắt đầu xử lý để bắt phương tiện
            </p>
        </div>
    );
}

function LatestCard({ image }) {
    const style = CLASS_STYLES[image.class_name] || CLASS_STYLES.car;
    const trackId = image.id.split('_')[1] || '000';
    const confidence = image.confidence ? Math.round(image.confidence * 100) : null;

    return (
        <div className="rounded-2xl overflow-hidden bg-theme-tertiary border border-indigo-500/30 shadow-xl shadow-indigo-500/10">
            {/* Status Bar */}
            <div className="flex items-center justify-between px-4 py-2.5 bg-indigo-500/10 border-b border-indigo-500/20">
                <div className="flex items-center gap-2">
                    <span className="relative flex h-2.5 w-2.5">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-indigo-500"></span>
                    </span>
                    <span className="text-xs font-bold text-indigo-400 uppercase">Mới phát hiện</span>
                </div>
                <span className="text-[11px] text-theme-muted">
                    {new Date(image.timestamp * 1000).toLocaleTimeString()}
                </span>
            </div>

            {/* Image - Full width, no overlay */}
            <div className="relative">
                <img
                    src={imagesApi.getImageUrl(image.id)}
                    className="w-full aspect-[4/3] object-contain bg-black"
                    alt={image.class_name}
                />
            </div>

            {/* Info Bar - Below image */}
            <div className="p-4 bg-theme-secondary border-t border-theme">
                <div className="flex items-center justify-between">
                    {/* Class + ID */}
                    <div className="flex items-center gap-3">
                        <span className="text-2xl">{style.emoji}</span>
                        <div>
                            <div className={`text-sm font-bold uppercase ${style.color}`}>
                                {image.class_name}
                            </div>
                            <div className="text-xs text-theme-muted">Theo dõi #{trackId}</div>
                        </div>
                    </div>

                    {/* Stats */}
                    <div className="flex items-center gap-3">
                        {confidence && (
                            <div className="text-right">
                                <div className="text-lg font-bold text-theme-primary">{confidence}%</div>
                                <div className="text-[10px] text-theme-muted uppercase">Độ tin cậy</div>
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}

function HistoryCard({ image }) {
    const style = CLASS_STYLES[image.class_name] || CLASS_STYLES.car;
    const trackId = image.id.split('_')[1] || '000';

    return (
        <div className="flex gap-4 p-3 rounded-xl bg-theme-tertiary border border-theme hover:border-indigo-500/30 transition-all">
            {/* Thumbnail */}
            <div className="w-24 h-16 rounded-lg overflow-hidden bg-black flex-shrink-0">
                <img
                    src={imagesApi.getImageUrl(image.id)}
                    className="w-full h-full object-contain"
                    alt={image.class_name}
                    loading="lazy"
                />
            </div>

            {/* Info */}
            <div className="flex-1 flex flex-col justify-center min-w-0">
                <div className="flex items-center gap-2">
                    <span className="text-lg">{style.emoji}</span>
                    <span className={`text-sm font-bold uppercase ${style.color}`}>
                        {image.class_name}
                    </span>
                </div>
                <div className="flex items-center gap-3 mt-1 text-[11px] text-theme-muted">
                    <span>#{trackId}</span>
                    <span>•</span>
                    <span>{new Date(image.timestamp * 1000).toLocaleTimeString()}</span>
                </div>
            </div>
        </div>
    );
}
