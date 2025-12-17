/**
 * TitleBar Component - Thanh tiêu đề tùy chỉnh
 * Với logo, nút theme, và window controls
 */
import React, { useState, useEffect } from 'react';
import { Activity, Sun, Moon, Minus, Square, X, Maximize2 } from 'lucide-react';
import { useTheme } from '../../contexts/ThemeContext';

export function TitleBar() {
    const { theme, toggleTheme } = useTheme();
    const [isMaximized, setIsMaximized] = useState(false);

    // Check maximized state
    useEffect(() => {
        const checkMaximized = async () => {
            if (window.electron?.windowControls?.isMaximized) {
                const max = await window.electron.windowControls.isMaximized();
                setIsMaximized(max);
            }
        };
        checkMaximized();

        // Listen for resize to update maximized state
        const handleResize = () => checkMaximized();
        window.addEventListener('resize', handleResize);
        return () => window.removeEventListener('resize', handleResize);
    }, []);

    const handleMinimize = () => {
        window.electron?.windowControls?.minimize();
    };

    const handleMaximize = async () => {
        await window.electron?.windowControls?.maximize();
        const max = await window.electron?.windowControls?.isMaximized();
        setIsMaximized(max);
    };

    const handleClose = () => {
        window.electron?.windowControls?.close();
    };

    return (
        <header className="title-bar h-10 bg-slate-950 dark:bg-slate-950 light:bg-white border-b border-slate-800 dark:border-slate-800 light:border-slate-200 flex items-center justify-between select-none">
            {/* Logo - Draggable region */}
            <div className="flex items-center gap-3 px-4 flex-1 app-drag-region" style={{ WebkitAppRegion: 'drag' }}>
                <div className="w-7 h-7 rounded-lg bg-gradient-to-tr from-indigo-500 to-cyan-400 flex items-center justify-center shadow-lg shadow-indigo-500/30">
                    <Activity size={14} className="text-white" />
                </div>
                <div className="flex items-baseline gap-2">
                    <h1 className="text-sm font-bold text-white dark:text-white light:text-slate-900">TrafficAI</h1>
                    <span className="text-[10px] text-slate-500 dark:text-slate-500 light:text-slate-400">Hệ thống Đếm Phương tiện</span>
                </div>
            </div>

            {/* Controls - Non-draggable */}
            <div className="flex items-center" style={{ WebkitAppRegion: 'no-drag' }}>
                {/* Theme Toggle */}
                <button
                    onClick={toggleTheme}
                    className="w-10 h-10 flex items-center justify-center text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                    title={theme === 'dark' ? 'Chế độ Sáng' : 'Chế độ Tối'}
                >
                    {theme === 'dark' ? <Sun size={16} /> : <Moon size={16} />}
                </button>

                {/* Window Controls */}
                <button
                    onClick={handleMinimize}
                    className="w-12 h-10 flex items-center justify-center text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                    title="Thu nhỏ"
                >
                    <Minus size={16} />
                </button>
                <button
                    onClick={handleMaximize}
                    className="w-12 h-10 flex items-center justify-center text-slate-400 hover:text-white hover:bg-slate-800 transition-colors"
                    title={isMaximized ? 'Thu nhỏ cửa sổ' : 'Phóng to'}
                >
                    {isMaximized ? <Maximize2 size={14} /> : <Square size={14} />}
                </button>
                <button
                    onClick={handleClose}
                    className="w-12 h-10 flex items-center justify-center text-slate-400 hover:text-white hover:bg-red-600 transition-colors"
                    title="Đóng"
                >
                    <X size={16} />
                </button>
            </div>
        </header>
    );
}
