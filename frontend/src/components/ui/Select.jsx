import React from 'react';

export default function Select({ label, children, className = '', ...props }) {
  return (
    <div className={`w-full ${className}`}>
      {label && <label className="mb-1 block text-sm font-medium text-gray-700">{label}</label>}
      <select
        className="w-full rounded-2xl border border-gray-200 bg-white px-4 py-2.5 text-sm focus:outline-none focus:ring-4 focus:ring-emerald-100"
        {...props}
      >
        {children}
      </select>
    </div>
  );
}
