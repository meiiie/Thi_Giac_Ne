/**
 * Button Component
 * Reusable button with multiple variants
 */
import React from 'react';

const variants = {
    primary: 'bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-500/25',
    secondary: 'bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700',
    success: 'bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-500 border border-emerald-500/20',
    warning: 'bg-amber-500/10 hover:bg-amber-500/20 text-amber-500 border border-amber-500/20',
    danger: 'bg-rose-500/10 hover:bg-rose-500/20 text-rose-500 border border-rose-500/20',
    ghost: 'bg-transparent hover:bg-slate-800/50 text-slate-400 hover:text-white',
};

const sizes = {
    sm: 'px-3 py-1.5 text-xs',
    md: 'px-4 py-2 text-sm',
    lg: 'px-6 py-3 text-base',
};

export function Button({
    children,
    variant = 'primary',
    size = 'md',
    icon: Icon,
    iconPosition = 'left',
    disabled = false,
    className = '',
    ...props
}) {
    return (
        <button
            disabled={disabled}
            className={`
                flex items-center justify-center gap-2 rounded-lg font-medium transition-all
                ${variants[variant]} 
                ${sizes[size]}
                ${disabled ? 'opacity-50 cursor-not-allowed' : ''}
                ${className}
            `}
            {...props}
        >
            {Icon && iconPosition === 'left' && <Icon size={16} />}
            {children}
            {Icon && iconPosition === 'right' && <Icon size={16} />}
        </button>
    );
}
