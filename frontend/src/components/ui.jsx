const baseInput =
  "w-full rounded-lg border px-3 py-2 text-sm outline-none transition focus:ring-1 dark:bg-slate-900 dark:text-slate-100 dark:placeholder-slate-500";

function toneClasses(error) {
  return error
    ? "border-red-400 focus:border-red-500 focus:ring-red-500"
    : "border-slate-300 focus:border-brand-500 focus:ring-brand-500 dark:border-slate-600";
}

export function Field({ label, error, children }) {
  return (
    <div>
      <label className="mb-1 block text-sm font-medium text-slate-700 dark:text-slate-300">
        {label}
      </label>
      {children}
      {error && <p className="mt-1 text-xs text-red-600 dark:text-red-400">{error}</p>}
    </div>
  );
}

export function TextInput({ error, ...props }) {
  return <input {...props} className={`${baseInput} ${toneClasses(error)}`} />;
}

export function Select({ error, children, ...props }) {
  return (
    <select
      {...props}
      className={`${baseInput} bg-white ${toneClasses(error)}`}
    >
      {children}
    </select>
  );
}

export function TextArea({ error, ...props }) {
  return <textarea {...props} className={`${baseInput} ${toneClasses(error)}`} />;
}

export function PrimaryButton({ children, ...props }) {
  return (
    <button
      {...props}
      className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-brand-700 disabled:opacity-60"
    >
      {children}
    </button>
  );
}

export function GhostButton({ children, ...props }) {
  return (
    <button
      {...props}
      className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 disabled:opacity-60 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-700"
    >
      {children}
    </button>
  );
}
