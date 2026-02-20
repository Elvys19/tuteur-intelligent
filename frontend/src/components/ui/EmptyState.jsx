import React from 'react';
import Button from './Button';

export default function EmptyState({ title = 'Aucun contenu', description = '', cta }) {
  return (
    <div className="py-10 text-center">
      <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-full bg-emerald-50 text-2xl text-emerald-600 dark:bg-emerald-500/20 dark:text-emerald-200">
        {'\uD83C\uDF93'}
      </div>
      <div className="mt-4 text-lg font-semibold text-slate-700 dark:text-slate-200">{title}</div>
      {description && <div className="mt-2 text-sm text-slate-500 dark:text-slate-400">{description}</div>}
      {cta && (
        <div className="mt-4">
          <Button variant="secondary">{cta}</Button>
        </div>
      )}
    </div>
  );
}
