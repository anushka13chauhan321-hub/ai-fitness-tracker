import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { aiApi } from "../api/aiApi";
import { getErrorMessage } from "../lib/errors";

function Card({ title, icon, children, className = "" }) {
  return (
    <div
      className={`glass animate-slide-up rounded-2xl p-5 ${className}`}
    >
      <div className="mb-3 flex items-center gap-2">
        <span className="text-xl">{icon}</span>
        <h3 className="font-semibold text-slate-800 dark:text-slate-100">
          {title}
        </h3>
      </div>
      {children}
    </div>
  );
}

function Stat({ label, value, unit }) {
  return (
    <div className="rounded-xl bg-white/50 p-3 text-center dark:bg-slate-900/40">
      <p className="text-xs text-slate-400">{label}</p>
      <p className="text-lg font-bold text-slate-800 dark:text-slate-100">
        {value}
        {unit && <span className="ml-0.5 text-xs font-medium text-slate-400">{unit}</span>}
      </p>
    </div>
  );
}

export default function AIAssistant() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setData(await aiApi.recommendations());
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load recommendations."));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) {
    return (
      <div className="mx-auto max-w-5xl">
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {Array.from({ length: 4 }).map((_, i) => (
            <div
              key={i}
              className="h-56 animate-pulse rounded-2xl border border-slate-200 bg-slate-100 dark:border-slate-700 dark:bg-slate-800"
            />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="mx-auto max-w-5xl rounded-2xl border border-red-200 bg-red-50 p-6 text-center text-sm text-red-600 dark:border-red-500/30 dark:bg-red-500/10 dark:text-red-400">
        {error}
        <div>
          <button onClick={load} className="mt-3 font-medium text-brand-600 hover:underline">
            Retry
          </button>
        </div>
      </div>
    );
  }

  const { workout, diet, tips, goal_suggestions } = data;

  return (
    <div className="mx-auto max-w-5xl">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
            🤖 AI Fitness Coach
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Personalized from your profile, history, goals, and BMI/BMR.
          </p>
        </div>
        <button
          onClick={load}
          className="rounded-lg border border-slate-200 px-4 py-2 text-sm font-medium text-slate-600 transition hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-700"
        >
          ↻ Refresh
        </button>
      </div>

      {!data.profile_complete && (
        <div className="mb-4 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-700 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-300">
          Complete your{" "}
          <Link to="/profile" className="font-semibold underline">
            profile
          </Link>{" "}
          (height, age, gender) for BMR-based diet targets.
        </div>
      )}

      <div className="mb-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Stat label="BMI" value={data.bmi ?? "—"} />
        <Stat label="BMR" value={data.bmr ?? "—"} unit={data.bmr ? "kcal" : ""} />
        <Stat label="Calories" value={data.calorie_recommendation} unit="kcal" />
        <Stat label="Water" value={data.water_recommendation_ml} unit="ml" />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <Card title="Workout Recommendation" icon="🏋">
          <div className="mb-2 flex flex-wrap gap-2">
            <span className="rounded-full bg-brand-100 px-2.5 py-0.5 text-xs font-medium text-brand-700 dark:bg-brand-500/20 dark:text-brand-200">
              {workout.focus}
            </span>
            <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-700 dark:text-slate-300">
              {workout.intensity}
            </span>
            <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-700 dark:text-slate-300">
              {workout.duration_minutes} min
            </span>
            {workout.rest_day_recommended && (
              <span className="rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-medium text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-300">
                Rest day
              </span>
            )}
          </div>
          <ul className="mb-2 list-inside list-disc text-sm text-slate-600 dark:text-slate-300">
            {workout.suggested_exercises.map((e) => (
              <li key={e}>{e}</li>
            ))}
          </ul>
          <p className="text-xs text-slate-400">{workout.rationale}</p>
        </Card>

        <Card title="Diet Recommendation" icon="🥗">
          <div className="mb-3 grid grid-cols-3 gap-2">
            <Stat label="Protein" value={diet.protein_g} unit="g" />
            <Stat label="Carbs" value={diet.carbohydrates_g} unit="g" />
            <Stat label="Fats" value={diet.fats_g} unit="g" />
          </div>
          <ul className="mb-2 space-y-1 text-sm text-slate-600 dark:text-slate-300">
            {diet.sample_meals.map((m) => (
              <li key={m}>• {m}</li>
            ))}
          </ul>
          <p className="text-xs text-slate-400">{diet.rationale}</p>
        </Card>

        <Card title="Fitness Tips" icon="💡">
          <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-400">
            Daily
          </p>
          <ul className="mb-3 space-y-1 text-sm text-slate-600 dark:text-slate-300">
            {tips.daily_tips.map((t, i) => (
              <li key={i}>• {t.message}</li>
            ))}
          </ul>
          <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-slate-400">
            Weekly
          </p>
          <ul className="space-y-1 text-sm text-slate-600 dark:text-slate-300">
            {tips.weekly_tips.map((t, i) => (
              <li key={i}>• {t.message}</li>
            ))}
          </ul>
        </Card>

        <Card title="Goal Suggestions" icon="🎯">
          <ul className="space-y-2 text-sm text-slate-600 dark:text-slate-300">
            {goal_suggestions.map((s, i) => (
              <li key={i} className="flex gap-2">
                <span className="text-brand-500">→</span>
                {s}
              </li>
            ))}
          </ul>
        </Card>
      </div>
    </div>
  );
}
