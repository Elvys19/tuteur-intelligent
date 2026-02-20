import React from 'react';

export default function Badge({ children, variant = 'default', className = '' }) {
  const styles = {
    default: 'bg-slate-100 text-slate-700 dark:bg-slate-700/30 dark:text-slate-200',
    neutral: 'bg-slate-100 text-slate-700 dark:bg-slate-700/30 dark:text-slate-200',
    info: 'bg-sky-50 text-sky-700 dark:bg-sky-500/20 dark:text-sky-200',
    success: 'bg-emerald-50 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-200',
    warn: 'bg-amber-50 text-amber-700 dark:bg-amber-500/20 dark:text-amber-200',
    danger: 'bg-red-50 text-red-700 dark:bg-red-500/20 dark:text-red-200',
  };
  const s = styles[variant] || styles.default;
  return (
    <span className={`inline-block text-xs px-2 py-1 rounded-full ${s} ${className}`}>{children}</span>
  );
}
