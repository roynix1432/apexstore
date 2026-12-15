import React from 'react';

interface BadgeProps {
  children: React.ReactNode;
  variant?:
    | 'default'
    | 'brand'
    | 'success'
    | 'warning'
    | 'danger'
    | 'outline'
    | 'solid-blue'
    | 'solid-indigo'
    | 'solid-emerald'
    | 'solid-dark';
  size?: 'sm' | 'md';
  className?: string;
}

export const Badge: React.FC<BadgeProps> = ({
  children,
  variant = 'default',
  size = 'md',
  className = '',
}) => {
  const sizeStyles = {
    sm: 'text-[10px] px-2 py-0.5 font-semibold uppercase tracking-wider',
    md: 'text-xs px-2.5 py-1 font-medium',
  };

  const variantStyles = {
    default: 'bg-slate-100 text-slate-800 border border-slate-200',
    brand: 'bg-brand-50 text-brand-700 border border-brand-200 font-semibold',
    success: 'bg-emerald-50 text-emerald-700 border border-emerald-200',
    warning: 'bg-amber-50 text-amber-700 border border-amber-200',
    danger: 'bg-rose-50 text-rose-700 border border-rose-200',
    outline: 'border border-slate-300 text-slate-700 bg-transparent',
    'solid-blue': 'bg-blue-600 text-white shadow-sm',
    'solid-indigo': 'bg-indigo-600 text-white shadow-sm',
    'solid-emerald': 'bg-emerald-600 text-white shadow-sm',
    'solid-dark': 'bg-slate-900 text-white shadow-sm',
  };

  return (
    <span
      className={`inline-flex items-center justify-center rounded-full ${sizeStyles[size]} ${variantStyles[variant]} ${className}`}
    >
      {children}
    </span>
  );
};
