/**
 * Card Component
 * Reusable card container with variants
 */
import React from 'react';

export function Card({
    children,
    className = '',
    padding = 'p-4',
    ...props
}) {
    return (
        <div
            className={`
                bg-slate-900/40 rounded-2xl border border-slate-800 
                backdrop-blur-md ${padding} ${className}
            `}
            {...props}
        >
            {children}
        </div>
    );
}

export function CardHeader({ children, className = '' }) {
    return (
        <div className={`mb-4 ${className}`}>
            {children}
        </div>
    );
}

export function CardTitle({ children, icon: Icon, className = '' }) {
    return (
        <h3 className={`font-semibold text-slate-300 flex items-center gap-2 ${className}`}>
            {Icon && <Icon size={18} className="text-indigo-400" />}
            {children}
        </h3>
    );
}

export function CardContent({ children, className = '' }) {
    return (
        <div className={className}>
            {children}
        </div>
    );
}
