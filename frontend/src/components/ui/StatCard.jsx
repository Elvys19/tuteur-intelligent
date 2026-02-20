import React from 'react';

export default function StatCard({ icon, label, value, subValue = null, color = 'emerald' }) {
  const colorClasses = {
    emerald: 'bg-emerald-100 dark:bg-emerald-900 text-emerald-700 dark:text-emerald-300',
    blue: 'bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300',
    orange: 'bg-orange-100 dark:bg-orange-900 text-orange-700 dark:text-orange-300',
    purple: 'bg-purple-100 dark:bg-purple-900 text-purple-700 dark:text-purple-300',
  };

  return (
    <div className="bg-white dark:bg-slate-800 rounded-3xl p-6 shadow-sm hover:shadow-md transition duration-200 border border-gray-100 dark:border-slate-700">
      <div className="flex items-center gap-4">
        {icon && (
          <div className={`inline-flex items-center justify-center w-16 h-16 rounded-full ${colorClasses[color]}`}>
            {icon}
          </div>
        )}
        <div>
          <p className="text-sm text-gray-500 dark:text-gray-400">{label}</p>
          <div className="flex items-baseline gap-2">
            <p className="text-3xl font-bold text-slate-900 dark:text-white">{value}</p>
            {subValue && <span className="text-sm text-gray-500 dark:text-gray-400">{subValue}</span>}
          </div>
        </div>
      </div>
    </div>
  );
}
