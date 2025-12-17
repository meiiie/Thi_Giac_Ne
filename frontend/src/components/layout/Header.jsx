/**
 * Header Component - Thanh thống kê đếm xe
 */
import React from 'react';

const VEHICLE_CLASSES = [
    { key: 'car', label: 'Ô tô', emoji: '🚗' },
    { key: 'motorcycle', label: 'Xe máy', emoji: '🏍️' },
    { key: 'bus', label: 'Xe buýt', emoji: '🚌' },
    { key: 'truck', label: 'Xe tải', emoji: '🚚' }
];

export function Header({ counts, status }) {
    const total = Object.values(counts || {}).reduce((a, b) => a + b, 0);

    return (
        <header className="h-12 border-b border-theme flex items-center justify-between px-4 bg-theme-secondary">
            {/* Vehicle Counts */}
            <div className="flex items-center gap-4">
                {VEHICLE_CLASSES.map(({ key, label, emoji }) => (
                    <div key={key} className="flex items-center gap-1.5">
                        <span className="text-base">{emoji}</span>
                        <span className="text-xs text-theme-muted">{label}</span>
                        <span className="text-sm font-bold font-mono text-theme-primary">
                            {counts[key] || 0}
                        </span>
                    </div>
                ))}
            </div>

            {/* Total */}
            <div className="flex items-center gap-2 px-3 py-1 rounded-lg bg-indigo-500/10 border border-indigo-500/20">
                <span className="text-xs text-indigo-400 font-medium">Tổng cộng</span>
                <span className="text-lg font-bold font-mono text-indigo-400">{total}</span>
            </div>
        </header>
    );
}

