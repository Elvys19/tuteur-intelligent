import React, { useState } from 'react';

export default function MenuButton({ icon, label, onClick, isActive = false, badge = null }) {
  return (
    <button
      onClick={onClick}
      className={`
        w-full flex items-center gap-3 px-4 py-3 rounded-2xl
        transition duration-200 text-left
        ${isActive
          ? 'bg-emerald-100 dark:bg-emerald-900 text-emerald-700 dark:text-emerald-300'
          : 'text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-slate-700'
        }
      `}
    >
      <span className="text-xl">{icon}</span>
      <span className="flex-1 font-medium">{label}</span>
      {badge && <span className="bg-red-500 text-white text-xs rounded-full px-2 py-1">{badge}</span>}
    </button>
  );
}
