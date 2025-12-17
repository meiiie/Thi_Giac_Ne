/**
 * SettingsPanel Component - Bảng Cài đặt
 * Sliders điều chỉnh thông số phát hiện và theo dõi
 */
import React, { useState, useEffect } from 'react';
import { Settings, RotateCcw, Check, Sliders } from 'lucide-react';
import { settingsApi } from '../../services/api';
import { Button } from '../common/Button';

export function SettingsPanel({ onClose }) {
    const [detection, setDetection] = useState({
        conf_threshold: 0.48,
        iou_threshold: 0.45
    });
    const [tracking, setTracking] = useState({
        max_age: 60,
        min_hits: 3,
        iou_threshold: 0.1
    });
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [saved, setSaved] = useState(false);

    useEffect(() => {
        loadSettings();
    }, []);

    const loadSettings = async () => {
        try {
            setLoading(true);
            const data = await settingsApi.getSettings();
            setDetection(data.detection);
            setTracking(data.tracking);
        } catch (e) {
            console.error('Lỗi tải cài đặt:', e);
        } finally {
            setLoading(false);
        }
    };

    const handleSave = async () => {
        try {
            setSaving(true);
            await settingsApi.updateDetection(detection);
            await settingsApi.updateTracking(tracking);
            setSaved(true);
            setTimeout(() => setSaved(false), 2000);
        } catch (e) {
            console.error('Lỗi lưu cài đặt:', e);
        } finally {
            setSaving(false);
        }
    };

    const handleReset = async () => {
        try {
            const data = await settingsApi.reset();
            setDetection(data.settings.detection);
            setTracking(data.settings.tracking);
        } catch (e) {
            console.error('Lỗi đặt lại cài đặt:', e);
        }
    };

    if (loading) {
        return (
            <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm">
                <div className="p-6 text-center text-theme-secondary">
                    Đang tải cài đặt...
                </div>
            </div>
        );
    }

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm" onClick={onClose}>
            <div
                className="w-full max-w-lg bg-theme-secondary rounded-2xl border border-theme shadow-2xl"
                onClick={(e) => e.stopPropagation()}
            >
                {/* Header */}
                <div className="flex items-center justify-between p-5 border-b border-theme">
                    <div className="flex items-center gap-3">
                        <Sliders size={20} className="text-indigo-400" />
                        <h2 className="text-lg font-bold text-theme-primary">Cài đặt Phát hiện</h2>
                    </div>
                    <button onClick={onClose} className="text-theme-muted hover:text-theme-primary transition-colors">
                        ✕
                    </button>
                </div>

                {/* Content */}
                <div className="p-5 space-y-6">
                    {/* Detection Settings */}
                    <div>
                        <h3 className="text-sm font-semibold text-theme-muted uppercase tracking-wider mb-4">
                            Phát hiện
                        </h3>
                        <div className="space-y-4">
                            <SliderControl
                                label="Ngưỡng Độ tin cậy"
                                value={detection.conf_threshold}
                                min={0.1}
                                max={1.0}
                                step={0.01}
                                onChange={(v) => setDetection({ ...detection, conf_threshold: v })}
                                description="Độ tin cậy tối thiểu để phát hiện phương tiện"
                            />
                            <SliderControl
                                label="Ngưỡng IoU (NMS)"
                                value={detection.iou_threshold}
                                min={0.1}
                                max={1.0}
                                step={0.01}
                                onChange={(v) => setDetection({ ...detection, iou_threshold: v })}
                                description="Ngưỡng chồng lấn để loại bỏ phát hiện trùng lặp"
                            />
                        </div>
                    </div>

                    {/* Tracking Settings */}
                    <div>
                        <h3 className="text-sm font-semibold text-theme-muted uppercase tracking-wider mb-4">
                            Theo dõi
                        </h3>
                        <div className="space-y-4">
                            <SliderControl
                                label="Tuổi tối đa"
                                value={tracking.max_age}
                                min={1}
                                max={120}
                                step={1}
                                onChange={(v) => setTracking({ ...tracking, max_age: v })}
                                description="Số khung hình ghi nhớ đối tượng mất dấu"
                                suffix=" khung"
                            />
                            <SliderControl
                                label="Lần phát hiện tối thiểu"
                                value={tracking.min_hits}
                                min={1}
                                max={10}
                                step={1}
                                onChange={(v) => setTracking({ ...tracking, min_hits: v })}
                                description="Số lần phát hiện cần để xác nhận đối tượng"
                            />
                            <SliderControl
                                label="IoU Theo dõi"
                                value={tracking.iou_threshold}
                                min={0.05}
                                max={1.0}
                                step={0.01}
                                onChange={(v) => setTracking({ ...tracking, iou_threshold: v })}
                                description="Ngưỡng IoU để liên kết đối tượng"
                            />
                        </div>
                    </div>
                </div>

                {/* Footer */}
                <div className="flex items-center justify-between p-5 border-t border-theme">
                    <Button variant="ghost" icon={RotateCcw} onClick={handleReset}>
                        Đặt lại
                    </Button>
                    <div className="flex items-center gap-2">
                        <Button variant="secondary" onClick={onClose}>
                            Hủy
                        </Button>
                        <Button
                            variant="primary"
                            icon={saved ? Check : null}
                            onClick={handleSave}
                            disabled={saving}
                        >
                            {saved ? 'Đã lưu!' : saving ? 'Đang lưu...' : 'Áp dụng'}
                        </Button>
                    </div>
                </div>
            </div>
        </div>
    );
}

function SliderControl({ label, value, min, max, step, onChange, description, suffix = '' }) {
    return (
        <div className="space-y-2">
            <div className="flex justify-between items-center">
                <label className="text-sm text-theme-secondary">{label}</label>
                <span className="text-sm font-mono text-indigo-400">
                    {typeof value === 'number' ? value.toFixed(step < 1 ? 2 : 0) : value}{suffix}
                </span>
            </div>
            <input
                type="range"
                min={min}
                max={max}
                step={step}
                value={value}
                onChange={(e) => onChange(parseFloat(e.target.value))}
                className="w-full h-2 bg-theme-tertiary rounded-lg appearance-none cursor-pointer accent-indigo-500"
            />
            {description && (
                <p className="text-xs text-theme-muted">{description}</p>
            )}
        </div>
    );
}

