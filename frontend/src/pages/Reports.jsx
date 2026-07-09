import { useState } from "react";
import { reportsApi } from "../api/reportsApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";

const PERIODS = [
  { id: "weekly", label: "Weekly", desc: "Last 7 days" },
  { id: "monthly", label: "Monthly", desc: "Last 30 days" },
  { id: "yearly", label: "Yearly", desc: "Last 365 days" },
];

const FORMATS = [
  { id: "pdf", label: "PDF", icon: "📄" },
  { id: "csv", label: "CSV", icon: "📊" },
  { id: "excel", label: "Excel", icon: "📈" },
];

export default function Reports() {
  const toast = useToast();
  const [period, setPeriod] = useState("weekly");
  const [busy, setBusy] = useState("");

  async function download(format) {
    setBusy(format);
    try {
      await reportsApi.download(period, format);
      toast.success(`${format.toUpperCase()} report downloaded.`);
    } catch (err) {
      toast.error(getErrorMessage(err, "Failed to generate report."));
    } finally {
      setBusy("");
    }
  }

  return (
    <div className="mx-auto max-w-3xl animate-fade-in">
      <div className="mb-6">
        <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
          Reports
        </h2>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Export your fitness summary with charts and AI recommendations.
        </p>
      </div>

      <div className="mb-6">
        <p className="mb-2 text-sm font-medium text-slate-600 dark:text-slate-300">
          Report period
        </p>
        <div className="grid grid-cols-3 gap-3">
          {PERIODS.map((p) => (
            <button
              key={p.id}
              onClick={() => setPeriod(p.id)}
              className={`rounded-2xl border p-4 text-left transition ${
                period === p.id
                  ? "border-brand-500 bg-brand-50 dark:bg-brand-500/10"
                  : "border-slate-200 bg-white hover:border-brand-300 dark:border-slate-700 dark:bg-slate-800"
              }`}
            >
              <p className="font-semibold text-slate-800 dark:text-slate-100">
                {p.label}
              </p>
              <p className="text-xs text-slate-400">{p.desc}</p>
            </button>
          ))}
        </div>
      </div>

      <div>
        <p className="mb-2 text-sm font-medium text-slate-600 dark:text-slate-300">
          Download format
        </p>
        <div className="grid grid-cols-3 gap-3">
          {FORMATS.map((f) => (
            <button
              key={f.id}
              onClick={() => download(f.id)}
              disabled={!!busy}
              className="flex flex-col items-center gap-2 rounded-2xl border border-slate-200 bg-white p-5 transition hover:border-brand-300 hover:shadow-sm disabled:opacity-60 dark:border-slate-700 dark:bg-slate-800 dark:hover:border-brand-500"
            >
              <span className="text-2xl">{f.icon}</span>
              <span className="text-sm font-medium text-slate-700 dark:text-slate-200">
                {busy === f.id ? "Generating…" : f.label}
              </span>
            </button>
          ))}
        </div>
      </div>

      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-4 text-xs text-slate-500 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-400">
        Each report includes your profile, workout/diet/water summaries, weight
        progress, goal progress, BMI &amp; BMR, a chart, and AI recommendations.
      </div>
    </div>
  );
}
