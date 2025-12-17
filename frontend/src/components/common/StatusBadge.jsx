/**
 * StatusBadge Component
 * Shows system status with appropriate styling
 */
import React from 'react';

const statusStyles = {
    idle: { color: 'text-slate-400', bg: 'bg-slate-600', label: 'Chờ' },
    ready: { color: 'text-blue-400', bg: 'bg-blue-500', label: 'Sẵn sàng' },
    running: { color: 'text-emerald-400', bg: 'bg-emerald-500', label: 'Đang chạy', animate: true },
    paused: { color: 'text-amber-400', bg: 'bg-amber-500', label: 'Tạm dừng' },
    stopped: { color: 'text-slate-400', bg: 'bg-slate-600', label: 'Đã dừng' },
    completed: { color: 'text-indigo-400', bg: 'bg-indigo-500', label: 'Hoàn thành' },
    error: { color: 'text-rose-400', bg: 'bg-rose-500', label: 'Lỗi' },
};

export function StatusBadge({ status, showLabel = true, size = 'md' }) {
    const config = statusStyles[status] || statusStyles.idle;

    const dotSizes = {
        sm: 'w-1.5 h-1.5',
        md: 'w-2 h-2',
        lg: 'w-3 h-3',
    };

    return (
        <div className="flex items-center gap-2">
            <div
                className={`
                    ${dotSizes[size]} rounded-full ${config.bg}
                    ${config.animate ? 'animate-pulse shadow-lg shadow-emerald-500/50' : ''}
                `}
            />
            {showLabel && (
                <span className={`text-sm font-medium ${config.color} capitalize`}>
                    {config.label}
                </span>
            )}
        </div>
    );
}
