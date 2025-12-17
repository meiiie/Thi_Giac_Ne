/**
 * Sidebar Component - Thanh điều hướng bên trái
 */
import React from 'react';
import { Activity, Monitor, Image as ImageIcon, Zap, Settings } from 'lucide-react';
import { StatusBadge } from '../common/StatusBadge';

export function Sidebar({
    activeTab,
    onTabChange,
    status,
    totalCount,
    fps,
    onOpenSettings
}) {
    return (
        <aside className="w-56 bg-theme-secondary border-r border-theme flex flex-col">
            {/* Navigation */}
            <nav className="flex-1 px-3 pt-4 space-y-1">
                <NavItem
                    active={activeTab === 'dashboard'}
                    onClick={() => onTabChange('dashboard')}
                    icon={Monitor}
                    label="Giám sát"
                />
                <NavItem
                    active={activeTab === 'gallery'}
                    onClick={() => onTabChange('gallery')}
                    icon={ImageIcon}
                    label="Thư viện"
                />
            </nav>

            {/* Session Stats */}
            <div className="p-3 mx-3 mb-2 rounded-xl bg-gradient-to-br from-indigo-500/10 to-cyan-500/5 border border-indigo-500/20">
                <div className="flex items-center gap-2 mb-2">
                    <Zap size={12} className="text-indigo-400" />
                    <span className="text-[10px] font-semibold text-theme-muted uppercase tracking-wide">Phiên làm việc</span>
                </div>
                <div className="grid grid-cols-2 gap-2">
                    <StatBox label="Tổng" value={totalCount} />
                    <StatBox label="FPS" value={fps.toFixed(1)} highlight />
                </div>
            </div>

            {/* Settings Button */}
            <div className="px-3 mb-2">
                <button
                    onClick={onOpenSettings}
                    className="w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium text-theme-secondary hover:text-theme-primary hover:bg-theme-tertiary transition-all"
                >
                    <Settings size={16} />
                    Cài đặt
                </button>
            </div>

            {/* Status */}
            <div className="p-3 border-t border-theme">
                <StatusBadge status={status} />
            </div>
        </aside>
    );
}

function NavItem({ active, onClick, icon: Icon, label }) {
    return (
        <button
            onClick={onClick}
            className={`
                w-full flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all
                ${active
                    ? 'bg-indigo-500/10 text-indigo-400 border border-indigo-500/20'
                    : 'text-theme-secondary hover:text-theme-primary hover:bg-theme-tertiary'
                }
            `}
        >
            <Icon size={16} />
            {label}
        </button>
    );
}

function StatBox({ label, value, highlight }) {
    return (
        <div className="text-center p-2 rounded-lg bg-theme-tertiary">
            <div className={`text-lg font-bold ${highlight ? 'text-cyan-400' : 'text-theme-primary'}`}>
                {value}
            </div>
            <div className="text-[9px] text-theme-muted uppercase">{label}</div>
        </div>
    );
}

