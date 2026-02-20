import React from 'react';

export default function Card({
  children,
  className = '',
  header,
  footer,
  title,
  subtitle,
  variant = 'default',
  onClick = null,
  elevation = 'default',
}) {
  const variantClasses = {
    default: 'bg-white border border-slate-200 shadow-sm dark:bg-slate-900/60 dark:border-slate-800 dark:shadow-none',
    gradient: 'bg-gradient-to-br from-white to-slate-50 border border-slate-200 shadow-sm dark:from-slate-900/70 dark:to-slate-900/40 dark:border-slate-800 dark:shadow-none',
    elevated: 'bg-white border border-slate-200 shadow-sm dark:bg-slate-900/60 dark:border-slate-800 dark:shadow-none',
  };

  const elevationClasses = {
    default: '',
    high: 'shadow-md dark:shadow-none',
    floating: 'shadow-lg dark:shadow-none',
  };

  const variantClass = variantClasses[variant] || variantClasses.default;
  const elevClass = elevationClasses[elevation] || elevationClasses.default;
  const cursorClass = onClick ? 'cursor-pointer' : '';
  const hoverable = String(className || '').includes('hoverable');

  return (
    <div
      onClick={onClick}
      className={`
        rounded-2xl overflow-hidden
        transform transition-all duration-200
        ${onClick ? 'hover:-translate-y-0.5' : ''}
        ${hoverable ? 'hover:shadow-md dark:hover:bg-slate-900/80' : ''}
        ${variantClass}
        ${elevClass}
        ${cursorClass}
        ${className}
      `}
    >
      {(header || title || subtitle) && (
        <div className="border-b border-slate-100 bg-gradient-to-r from-emerald-50 to-sky-50 px-4 py-4 sm:px-5 dark:border-slate-800 dark:from-slate-900/80 dark:to-slate-900/60">
          {header ? (
            typeof header === 'string' ? (
              <h3 className="font-semibold text-slate-900 dark:text-white">{header}</h3>
            ) : (
              header
            )
          ) : (
            <div>
              {title && <h3 className="font-semibold text-slate-900 dark:text-white">{title}</h3>}
              {subtitle && <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{subtitle}</p>}
            </div>
          )}
        </div>
      )}
      <div className="p-4 sm:p-5">{children}</div>
      {footer && <div className="border-t border-slate-100 bg-slate-50 px-4 py-4 sm:px-5 dark:border-slate-800 dark:bg-slate-900/50">{footer}</div>}
    </div>
  );
}
