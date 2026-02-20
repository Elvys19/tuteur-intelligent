import React, { useId, useState } from 'react';

export default function PasswordField({
  label,
  value,
  onChange,
  placeholder,
  required = false,
  name,
  autoComplete,
  error,
}) {
  const [visible, setVisible] = useState(false);
  const inputId = useId();

  return (
    <div className="w-full">
      {label ? <label htmlFor={inputId} className="mb-1 block text-sm font-medium text-slate-700">{label}</label> : null}
      <div className="relative">
        <input
          id={inputId}
          name={name}
          type={visible ? 'text' : 'password'}
          value={value}
          onChange={onChange}
          placeholder={placeholder}
          required={required}
          autoComplete={autoComplete}
          className={`w-full min-h-[44px] rounded-full border px-4 py-2 pr-12 text-base text-slate-900 placeholder-slate-400 transition-all duration-200 focus:outline-none focus:ring-4 focus:ring-emerald-200 sm:text-sm ${
            error ? 'border-red-300 bg-white' : 'border-slate-200 bg-white'
          }`}
        />
        <button
          type="button"
          onClick={() => setVisible((prev) => !prev)}
          className="absolute right-3 top-1/2 flex -translate-y-1/2 items-center justify-center text-slate-600 hover:text-slate-900 focus:outline-none focus:ring-2 focus:ring-primary-300 rounded-md"
          aria-label={visible ? 'Masquer le mot de passe' : 'Afficher le mot de passe'}
          aria-pressed={visible}
        >
          {visible ? (
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="h-5 w-5" aria-hidden>
              <path d="M3 3l18 18" />
              <path d="M10.58 10.58A2 2 0 0013.42 13.42" />
              <path d="M9.88 5.09A9.77 9.77 0 0112 4c5 0 9 4 10 8a11.82 11.82 0 01-4.11 5.77" />
              <path d="M6.61 6.61A11.76 11.76 0 002 12c1 4 5 8 10 8a9.74 9.74 0 005.39-1.61" />
            </svg>
          ) : (
            <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="h-5 w-5" aria-hidden>
              <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8S1 12 1 12z" />
              <circle cx="12" cy="12" r="3" />
            </svg>
          )}
        </button>
      </div>
      {error ? <p className="mt-1 text-sm text-red-600">{error}</p> : null}
    </div>
  );
}
