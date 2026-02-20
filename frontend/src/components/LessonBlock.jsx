import React from 'react';

const BLOCK_STYLES = {
  summary: {
    icon: '\uD83D\uDCDD',
    title: 'Resume',
    className:
      'border-blue-200 bg-blue-50 text-blue-950 dark:border-blue-500/30 dark:bg-blue-500/10 dark:text-blue-100',
  },
  tip: {
    icon: '\uD83D\uDCA1',
    title: 'Astuce',
    className:
      'border-emerald-200 bg-emerald-50 text-emerald-950 dark:border-emerald-500/30 dark:bg-emerald-500/10 dark:text-emerald-100',
  },
  warning: {
    icon: '\u26A0\uFE0F',
    title: 'Attention',
    className:
      'border-amber-200 bg-amber-50 text-amber-950 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-100',
  },
  example: {
    icon: '\uD83D\uDD0E',
    title: 'Exemple',
    className:
      'border-violet-200 bg-violet-50 text-violet-950 dark:border-violet-500/30 dark:bg-violet-500/10 dark:text-violet-100',
  },
};

export default function LessonBlock({ type = 'summary', title, children, className = '' }) {
  const style = BLOCK_STYLES[type] || BLOCK_STYLES.summary;

  return (
    <div className={`rounded-xl border p-4 sm:p-5 transition-all duration-200 ${style.className} ${className}`}>
      <div className="mb-2 flex items-center gap-2 text-base font-semibold sm:text-lg">
        <span aria-hidden="true">{style.icon}</span>
        <h4>{title || style.title}</h4>
      </div>
      <div className="text-[17px] leading-[1.65] font-normal">{children}</div>
    </div>
  );
}
