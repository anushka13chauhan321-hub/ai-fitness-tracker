import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { overviewApi } from "../api/overviewApi";
import { getErrorMessage } from "../lib/errors";
import { DoughnutChartView } from "../components/charts/Charts";

function StatCard({ icon, label, value, unit, accent }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
      <div className={`mb-3 inline-flex h-10 w-10 items-center justify-center rounded-xl text-xl ${accent}`}>
        {icon}
      </div>
      <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
      <p className="mt-1 text-2xl font-bold text-slate-800 dark:text-slate-100">
        {value}
        {unit && <span className="ml-1 text-base font-medium text-slate-400">{unit}</span>}
      </p>
    </div>
  );
}

function ProgressCard({ label, percent, color }) {
  const pct = Math.round(percent);
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
      <div className="mb-2 flex items-center justify-between">
        <p className="text-sm font-medium text-slate-600 dark:text-slate-300">{label}</p>
        <span className="text-sm font-bold text-slate-800 dark:text-slate-100">{pct}%</span>
      </div>
      <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-700">
        <div
          className={`h-full rounded-full ${color}`}
          style={{ width: `${Math.min(100, pct)}%` }}
        />
      </div>
    </div>
  );
}

const COLORS = { emerald: "#10b981", indigo: "#4f46e5" };

const quickLinks = [
  { to: "/workouts", label: "Log Workout", icon: "🏋" },
  { to: "/diet", label: "Log Meal", icon: "🥗" },
  { to: "/water", label: "Log Water", icon: "💧" },
  { to: "/weight", label: "Log Weight", icon: "⚖" },
  { to: "/goals", label: "Set Goal", icon: "🎯" },
  { to: "/analytics", label: "Analytics", icon: "📈" },
];

export default function Dashboard() {
  const { user } = useAuth();
  const [ov, setOv] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    (async () => {
      setLoading(true);
      setError("");
      try {
        const data = await overviewApi.overview();
        if (active) setOv(data);
      } catch (err) {
        if (active) setError(getErrorMessage(err, "Failed to load dashboard."));
      } finally {
        if (active) setLoading(false);
      }
    })();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="mx-auto max-w-6xl">
      <div className="mb-8">
        <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
          Welcome, {user?.full_name?.split(" ")[0] || "there"} 👋
        </h2>
        <p className="text-slate-500 dark:text-slate-400">Here's your overview for today.</p>
      </div>

      {loading ? (
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <div
              key={i}
              className="h-32 animate-pulse rounded-2xl border border-slate-200 bg-slate-100 dark:border-slate-700 dark:bg-slate-800"
            />
          ))}
        </div>
      ) : error ? (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-sm text-red-600 dark:border-red-500/30 dark:bg-red-500/10 dark:text-red-400">
          {error}
        </div>
      ) : (
        <>
          {/* Primary stats */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              icon="⚖"
              label="Current Weight"
              value={ov.current_weight != null ? ov.current_weight : "—"}
              unit={ov.current_weight != null ? "kg" : ""}
              accent="bg-violet-50 dark:bg-violet-500/15"
            />
            <StatCard
              icon="🎯"
              label="Target Weight"
              value={ov.target_weight != null ? ov.target_weight : "—"}
              unit={ov.target_weight != null ? "kg" : ""}
              accent="bg-brand-50 dark:bg-brand-500/15"
            />
            <StatCard
              icon="📉"
              label="Remaining"
              value={ov.remaining_weight != null ? Math.abs(ov.remaining_weight) : "—"}
              unit={ov.remaining_weight != null ? "kg" : ""}
              accent="bg-amber-50 dark:bg-amber-500/15"
            />
            <StatCard
              icon="🏅"
              label="Activity Score"
              value={Math.round(ov.daily_activity_score)}
              unit="/100"
              accent="bg-emerald-50 dark:bg-emerald-500/15"
            />
            <StatCard
              icon="🔥"
              label="Calories Burned"
              value={ov.calories_burned_today.toFixed(0)}
              unit="kcal"
              accent="bg-orange-50 dark:bg-orange-500/15"
            />
            <StatCard
              icon="🍽"
              label="Calories Consumed"
              value={ov.calories_consumed_today.toFixed(0)}
              unit="kcal"
              accent="bg-emerald-50 dark:bg-emerald-500/15"
            />
            <StatCard
              icon="💧"
              label="Water Intake"
              value={ov.water_ml_today}
              unit={`ml · ${ov.water_glasses_today}💧`}
              accent="bg-sky-50 dark:bg-sky-500/15"
            />
            <StatCard
              icon="🏋"
              label="Workouts"
              value={ov.workout_count_today}
              unit={`today · ${ov.workout_count_week} wk`}
              accent="bg-indigo-50 dark:bg-indigo-500/15"
            />
          </div>

          {/* Progress */}
          <h3 className="mb-3 mt-8 text-sm font-semibold uppercase tracking-wide text-slate-400">
            Progress
          </h3>
          <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
            <div className="space-y-4 lg:col-span-2">
              <ProgressCard
                label="Weekly Progress"
                percent={ov.weekly_progress_percent}
                color="bg-brand-500"
              />
              <ProgressCard
                label="Monthly Progress"
                percent={ov.monthly_progress_percent}
                color="bg-indigo-500"
              />
              <ProgressCard
                label="Daily Activity Score"
                percent={ov.daily_activity_score}
                color="bg-emerald-500"
              />
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
              <p className="mb-2 text-sm font-medium text-slate-600 dark:text-slate-300">
                Goal Completion
              </p>
              <div className="h-48">
                <DoughnutChartView
                  centerText={`${Math.round(ov.goal_completion_percent)}%`}
                  data={{
                    labels: ["Complete", "Remaining"],
                    datasets: [
                      {
                        data: [
                          Math.round(ov.goal_completion_percent),
                          100 - Math.round(ov.goal_completion_percent),
                        ],
                        backgroundColor: [COLORS.emerald, "#94a3b833"],
                        borderWidth: 0,
                      },
                    ],
                  }}
                />
              </div>
              {!ov.has_active_goal && (
                <p className="mt-2 text-center text-xs text-slate-400">
                  <Link to="/goals" className="text-brand-600 hover:underline">
                    Set a goal
                  </Link>{" "}
                  to track completion.
                </p>
              )}
            </div>
          </div>

          {/* Quick actions */}
          <h3 className="mb-3 mt-8 text-sm font-semibold uppercase tracking-wide text-slate-400">
            Quick actions
          </h3>
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
            {quickLinks.map((q) => (
              <Link
                key={q.to}
                to={q.to}
                className="flex flex-col items-center gap-2 rounded-2xl border border-slate-200 bg-white p-5 text-center transition hover:border-brand-300 hover:shadow-sm dark:border-slate-700 dark:bg-slate-800 dark:hover:border-brand-500"
              >
                <span className="text-2xl">{q.icon}</span>
                <span className="text-sm font-medium text-slate-700 dark:text-slate-200">
                  {q.label}
                </span>
              </Link>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
