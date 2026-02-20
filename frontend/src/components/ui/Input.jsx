import React from 'react';

export default function Input({ label, helper, error, className = '', ...props }) {
  return (
    <div className={`w-full ${className}`}>
      {label && <label className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-200">{label}</label>}
      <input
        className={`w-full min-h-[44px] rounded-full border px-4 py-2 text-base text-slate-900 placeholder-slate-400 transition-all duration-200 focus:outline-none focus:ring-4 focus:ring-emerald-200 sm:text-sm dark:bg-slate-950/40 dark:text-slate-100 dark:placeholder-slate-500 dark:focus:ring-emerald-500/30 ${
          error ? 'border-red-300 dark:border-red-500/60' : 'border-slate-200 bg-white dark:border-slate-800'
        }`}
        {...props}
      />
      {helper && <div className="mt-1 text-xs text-slate-500 dark:text-slate-400">{helper}</div>}
      {error && <div className="mt-1 text-xs text-red-600 dark:text-red-300">{error}</div>}
    </div>
  );
}
