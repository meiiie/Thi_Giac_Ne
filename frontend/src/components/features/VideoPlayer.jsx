/**
 * VideoPlayer Component
 * Displays video feed, preview, or empty state
 */
import React from 'react';
import { Video } from 'lucide-react';

export function VideoPlayer({
    videoUrl,
    previewUrl,
    videoPath,
    status,
    frameIdx,
    isProcessing,
    onStreamError
}) {
    const showLive = videoUrl && isProcessing;
    const showPreview = !videoUrl && previewUrl;
    const showEmpty = !videoUrl && !previewUrl;

    return (
        <div className="h-full bg-black/60 rounded-2xl border border-slate-800 overflow-hidden relative flex flex-col">
            {/* Status Badge */}
            <div className="absolute top-3 left-3 z-10 px-2.5 py-1 bg-black/70 backdrop-blur rounded-full text-xs font-mono text-white/80 border border-white/10 flex items-center gap-2">
                <div className={`w-1.5 h-1.5 rounded-full ${status === 'running' ? 'bg-red-500 animate-pulse' : 'bg-slate-500'}`} />
                {status === 'running' ? 'LIVE' : status.toUpperCase()}
            </div>

            {/* Video Content */}
            <div className="flex-1 flex items-center justify-center bg-gradient-to-br from-slate-900 to-black">
                {showLive && (
                    <img
                        src={videoUrl}
                        className="max-w-full max-h-full object-contain"
                        alt="Live Feed"
                        onError={onStreamError}
                    />
                )}

                {showPreview && (
                    <div className="relative">
                        <img
                            src={previewUrl}
                            className="max-w-full max-h-full object-contain opacity-60"
                            alt="Preview"
                        />
                        <div className="absolute inset-0 flex items-center justify-center">
                            <div className="px-4 py-2 bg-black/70 rounded-lg text-sm text-white/80">
                                Press Start to begin analysis
                            </div>
                        </div>
                    </div>
                )}

                {showEmpty && (
                    <div className="text-center text-slate-600">
                        <Video size={48} className="mx-auto mb-3 opacity-30" />
                        <p className="text-slate-400">No Video</p>
                        <p className="text-xs text-slate-600">Import a video to start</p>
                    </div>
                )}
            </div>

            {/* Footer */}
            <div className="bg-slate-900/80 border-t border-slate-800 p-2 px-4 flex justify-between text-xs text-slate-500">
                <span className="truncate max-w-md">{videoPath || "No file selected"}</span>
                <span>Frame: {frameIdx}</span>
            </div>
        </div>
    );
}
