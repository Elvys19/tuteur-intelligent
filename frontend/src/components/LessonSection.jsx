import React from 'react';
import Card from './ui/Card';

export default function LessonSection({ title, subtitle, children, action = null, className = '' }) {
  return (
    <Card className={`transition-all duration-300 ${className}`}>
      <div className="space-y-4">
        {(title || subtitle || action) && (
          <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
            <div className="space-y-1">
              {title && <h3 className="text-xl font-bold text-slate-900 dark:text-slate-100">{title}</h3>}
              {subtitle && <p className="text-sm font-normal text-slate-600 dark:text-slate-300">{subtitle}</p>}
            </div>
            {action ? <div className="sm:shrink-0">{action}</div> : null}
          </div>
        )}
        {children}
      </div>
    </Card>
  );
}
