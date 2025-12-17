/**
 * ImageUpload Component
 * Upload static images for vehicle detection
 */
import React, { useState, useRef } from 'react';
import { Upload, Image as ImageIcon, Camera, X, Check, Loader } from 'lucide-react';
import { staticImageApi } from '../../services/api';
import { Button } from '../common/Button';

const CLASS_STYLES = {
    car: { emoji: '🚗', color: 'text-emerald-400' },
    truck: { emoji: '🚚', color: 'text-red-400' },
    bus: { emoji: '🚌', color: 'text-blue-400' },
    motorcycle: { emoji: '🏍️', color: 'text-orange-400' },
};

export function ImageUpload() {
    const [dragOver, setDragOver] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [results, setResults] = useState([]);
    const [selectedResult, setSelectedResult] = useState(null);
    const fileInputRef = useRef(null);

    const handleDrop = (e) => {
        e.preventDefault();
        setDragOver(false);
        const files = Array.from(e.dataTransfer.files).filter(f => f.type.startsWith('image/'));
        if (files.length > 0) {
            handleFiles(files);
        }
    };

    const handleFileSelect = (e) => {
        const files = Array.from(e.target.files);
        if (files.length > 0) {
            handleFiles(files);
        }
    };

    const handleFiles = async (files) => {
        setUploading(true);
        try {
            for (const file of files) {
                const result = await staticImageApi.detectImage(file);
                setResults(prev => [result, ...prev]);
            }
        } catch (e) {
            alert('Detection failed: ' + e.message);
        } finally {
            setUploading(false);
        }
    };

    const loadHistory = async () => {
        try {
            const data = await staticImageApi.getResults();
            setResults(data);
        } catch (e) {
            console.error('Failed to load history:', e);
        }
    };

    React.useEffect(() => {
        loadHistory();
    }, []);

    return (
        <div className="flex-1 flex overflow-hidden">
            {/* Main Upload Area */}
            <div className="flex-1 p-6 flex flex-col">
                <div className="flex justify-between items-center mb-6">
                    <div>
                        <h2 className="text-xl font-bold text-white">Static Image Detection</h2>
                        <p className="text-sm text-slate-500 mt-0.5">
                            Upload images to detect and count vehicles
                        </p>
                    </div>
                    <Button variant="secondary" icon={Upload} onClick={loadHistory}>
                        Refresh
                    </Button>
                </div>

                {/* Drop Zone */}
                <div
                    onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
                    onDragLeave={() => setDragOver(false)}
                    onDrop={handleDrop}
                    onClick={() => fileInputRef.current?.click()}
                    className={`
                        flex-1 min-h-64 rounded-2xl border-2 border-dashed cursor-pointer
                        flex flex-col items-center justify-center gap-4 transition-all
                        ${dragOver
                            ? 'border-indigo-500 bg-indigo-500/10'
                            : 'border-slate-700 hover:border-slate-600 bg-slate-900/30'
                        }
                        ${uploading ? 'opacity-50 pointer-events-none' : ''}
                    `}
                >
                    <input
                        ref={fileInputRef}
                        type="file"
                        accept="image/*"
                        multiple
                        onChange={handleFileSelect}
                        className="hidden"
                    />

                    {uploading ? (
                        <>
                            <Loader size={48} className="text-indigo-400 animate-spin" />
                            <p className="text-slate-400">Analyzing image...</p>
                        </>
                    ) : (
                        <>
                            <div className="w-16 h-16 rounded-2xl bg-slate-800 flex items-center justify-center">
                                <Camera size={32} className="text-slate-500" />
                            </div>
                            <div className="text-center">
                                <p className="text-slate-300 font-medium">
                                    {dragOver ? 'Drop image here' : 'Drag & drop images'}
                                </p>
                                <p className="text-sm text-slate-500 mt-1">
                                    or click to browse
                                </p>
                            </div>
                        </>
                    )}
                </div>

                {/* Results Grid */}
                {results.length > 0 && (
                    <div className="mt-6">
                        <h3 className="text-sm font-semibold text-slate-400 uppercase mb-3">
                            Detection Results ({results.length})
                        </h3>
                        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
                            {results.map((result) => (
                                <ResultCard
                                    key={result.image_id}
                                    result={result}
                                    onClick={() => setSelectedResult(result)}
                                />
                            ))}
                        </div>
                    </div>
                )}
            </div>

            {/* Detail Panel */}
            {selectedResult && (
                <ResultDetail
                    result={selectedResult}
                    onClose={() => setSelectedResult(null)}
                />
            )}
        </div>
    );
}

function ResultCard({ result, onClick }) {
    return (
        <button
            onClick={onClick}
            className="group rounded-xl overflow-hidden bg-slate-900 border border-slate-800 hover:border-indigo-500/50 transition-all text-left"
        >
            <div className="aspect-video relative">
                <img
                    src={staticImageApi.getImageUrl(result.image_id)}
                    className="w-full h-full object-cover"
                    alt={result.filename}
                    loading="lazy"
                />
                <div className="absolute top-2 right-2 px-2 py-1 rounded-lg bg-black/70 text-xs font-bold text-white">
                    {result.total_vehicles} vehicles
                </div>
            </div>
            <div className="p-3">
                <p className="text-xs text-slate-400 truncate">{result.filename}</p>
                <div className="flex gap-2 mt-1">
                    {Object.entries(result.counts || {}).map(([cls, count]) => (
                        <span key={cls} className="text-[10px] text-slate-500">
                            {CLASS_STYLES[cls]?.emoji || '🚗'} {count}
                        </span>
                    ))}
                </div>
            </div>
        </button>
    );
}

function ResultDetail({ result, onClose }) {
    return (
        <div className="w-96 border-l border-slate-800 bg-slate-900/50 flex flex-col">
            <div className="p-4 border-b border-slate-800 flex justify-between items-center">
                <h3 className="font-semibold text-white">Detection Details</h3>
                <button onClick={onClose} className="text-slate-400 hover:text-white">
                    <X size={18} />
                </button>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {/* Main Image */}
                <img
                    src={staticImageApi.getImageUrl(result.image_id)}
                    className="w-full rounded-xl"
                    alt="Detection result"
                />

                {/* Summary */}
                <div className="p-4 rounded-xl bg-slate-800/50">
                    <div className="text-2xl font-bold text-white mb-1">
                        {result.total_vehicles} Vehicles
                    </div>
                    <p className="text-xs text-slate-500">{result.filename}</p>
                    <div className="flex gap-3 mt-3">
                        {Object.entries(result.counts || {}).map(([cls, count]) => (
                            <div key={cls} className="text-center">
                                <div className="text-lg">{CLASS_STYLES[cls]?.emoji || '🚗'}</div>
                                <div className={`text-sm font-bold ${CLASS_STYLES[cls]?.color || 'text-white'}`}>
                                    {count}
                                </div>
                                <div className="text-[10px] text-slate-500 uppercase">{cls}</div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Individual Detections */}
                <div>
                    <h4 className="text-xs font-semibold text-slate-400 uppercase mb-2">
                        Detections
                    </h4>
                    <div className="space-y-2">
                        {(result.detections || []).map((det, idx) => (
                            <div key={idx} className="flex items-center gap-3 p-2 rounded-lg bg-slate-800/30">
                                <img
                                    src={staticImageApi.getCropUrl(result.image_id, idx)}
                                    className="w-12 h-12 rounded object-cover"
                                    alt={det.class}
                                />
                                <div className="flex-1">
                                    <div className={`text-sm font-bold uppercase ${CLASS_STYLES[det.class]?.color || 'text-white'}`}>
                                        {det.class}
                                    </div>
                                    <div className="text-xs text-slate-500">
                                        {(det.confidence * 100).toFixed(1)}% confidence
                                    </div>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}
