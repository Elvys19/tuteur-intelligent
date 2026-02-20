import React, { useEffect, useState } from 'react';

export default function ReadingProgressBar({ readingMinutes = 1 }) {
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const updateProgress = () => {
      const root = document.documentElement;
      const maxScroll = root.scrollHeight - window.innerHeight;
      if (maxScroll <= 0) {
        setProgress(0);
        return;
      }
      const next = Math.max(0, Math.min(100, Math.round((window.scrollY / maxScroll) * 100)));
      setProgress(next);
    };

    updateProgress();
    window.addEventListener('scroll', updateProgress, { passive: true });
    window.addEventListener('resize', updateProgress);

    return () => {
      window.removeEventListener('scroll', updateProgress);
      window.removeEventListener('resize', updateProgress);
    };
  }, []);

  return (
    <div className="sticky top-0 z-40 -mx-4 border-b border-slate-200 bg-white/95 px-4 py-2 backdrop-blur sm:-mx-6 sm:px-6 dark:border-slate-800 dark:bg-slate-950/90">
      <div className="mx-auto flex w-full max-w-[760px] items-center justify-between gap-3">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-600 dark:text-slate-300">
          Lecture {progress}%
        </p>
        <p className="text-xs font-semibold text-slate-600 dark:text-slate-300">{readingMinutes} min</p>
      </div>
      <progress
        className="mx-auto mt-2 block h-2 w-full max-w-[760px] overflow-hidden rounded-full [&::-webkit-progress-bar]:rounded-full [&::-webkit-progress-bar]:bg-slate-200 [&::-webkit-progress-value]:rounded-full [&::-webkit-progress-value]:bg-emerald-500 [&::-moz-progress-bar]:rounded-full [&::-moz-progress-bar]:bg-emerald-500 dark:[&::-webkit-progress-bar]:bg-slate-800"
        value={progress}
        max={100}
        aria-label="Progression de lecture"
      />
    </div>
  );
}
