import { useCallback, useEffect, useState } from "react";
import { analyticsApi } from "../api/analyticsApi";
import { overviewApi } from "../api/overviewApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import {
  ChartCard,
  LineChartView,
  BarChartView,
  DoughnutChartView,
} from "../components/charts/Charts";

const COLORS = {
  indigo: "#4f46e5",
  emerald: "#10b981",
  sky: "#0ea5e9",
  amber: "#f59e0b",
  violet: "#8b5cf6",
  red: "#ef4444",
};

const shortDate = (d) => d.slice(5); // MM-DD

function lineData(labels, label, values, color, fill = true) {
  return {
    labels,
    datasets: [
      {
        label,
        data: values,
        borderColor: color,
        backgroundColor: fill ? `${color}22` : color,
        fill,
        tension: 0.35,
        pointRadius: 2,
        borderWidth: 2,
      },
    ],
  };
}

function barData(labels, label, values, color) {
  return {
    labels,
    datasets: [
      {
        label,
        data: values,
        backgroundColor: `${color}cc`,
        borderRadius: 4,
      },
    ],
  };
}

const RANGES = [7, 30, 90];

export default function Analytics() {
  const toast = useToast();
  const [days, setDays] = useState(30);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [data, setData] = useState(null);

  const fetchAll = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [weight, workouts, diet, water, weekly, monthly, overview] =
        await Promise.all([
          analyticsApi.weightProgress({ days: 0 }),
          analyticsApi.workouts({ days }),
          analyticsApi.diet({ days }),
          analyticsApi.water({ days }),
          analyticsApi.weekly(),
          analyticsApi.monthly(),
          overviewApi.overview(),
        ]);
      setData({ weight, workouts, diet, water, weekly, monthly, overview });
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load analytics."));
      toast.error("Failed to load analytics.");
    } finally {
      setLoading(false);
    }
  }, [days, toast]);

  useEffect(() => {
    fetchAll();
  }, [fetchAll]);

  if (loading) {
    return (
      <div className="mx-auto max-w-6xl">
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          {Array.from({ length: 6 }).map((_, i) => (
            <div
              key={i}
              className="h-72 animate-pulse rounded-2xl border border-slate-200 bg-slate-100 dark:border-slate-700 dark:bg-slate-800"
            />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="mx-auto max-w-6xl">
        <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-center text-sm text-red-600 dark:border-red-500/30 dark:bg-red-500/10 dark:text-red-400">
          {error}
          <div>
            <button
              onClick={fetchAll}
              className="mt-3 text-sm font-medium text-brand-600 hover:underline"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  const { weight, workouts, diet, water, weekly, monthly, overview } = data;

  const weightLabels = weight.series.map((p) => shortDate(p.date));
  const workoutLabels = workouts.daily.map((p) => shortDate(p.date));
  const dietLabels = diet.daily.map((p) => shortDate(p.date));
  const waterLabels = water.daily.map((p) => shortDate(p.date));
  const weeklyLabels = weekly.daily.map((p) => shortDate(p.date));
  const monthlyLabels = monthly.daily.map((p) => shortDate(p.date));

  const goalPct = Math.round(overview.goal_completion_percent);

  return (
    <div className="mx-auto max-w-6xl">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
            Analytics
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Trends across your activity
          </p>
        </div>
        <div className="flex gap-1 rounded-lg border border-slate-200 bg-white p-1 dark:border-slate-700 dark:bg-slate-800">
          {RANGES.map((r) => (
            <button
              key={r}
              onClick={() => setDays(r)}
              className={`rounded-md px-3 py-1 text-sm font-medium transition ${
                days === r
                  ? "bg-brand-600 text-white"
                  : "text-slate-500 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-700"
              }`}
            >
              {r}d
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <ChartCard
          title="Weight Progress"
          subtitle={
            weight.change != null
              ? `Change: ${weight.change > 0 ? "+" : ""}${weight.change} kg`
              : "All history"
          }
        >
          {weight.series.length ? (
            <LineChartView
              data={lineData(
                weightLabels,
                "Weight (kg)",
                weight.series.map((p) => p.weight),
                COLORS.violet
              )}
            />
          ) : (
            <Empty />
          )}
        </ChartCard>

        <ChartCard title="Goal Progress" subtitle="Completion of your active goal">
          <DoughnutChartView
            centerText={`${goalPct}%`}
            data={{
              labels: ["Complete", "Remaining"],
              datasets: [
                {
                  data: [goalPct, 100 - goalPct],
                  backgroundColor: [COLORS.emerald, "#e2e8f033"],
                  borderWidth: 0,
                },
              ],
            }}
          />
        </ChartCard>

        <ChartCard title="Calories Burned" subtitle={`Last ${days} days`}>
          <LineChartView
            data={lineData(
              workoutLabels,
              "Calories burned",
              workouts.daily.map((p) => p.calories),
              COLORS.amber
            )}
          />
        </ChartCard>

        <ChartCard title="Calories Intake" subtitle={`Last ${days} days`}>
          <LineChartView
            data={lineData(
              dietLabels,
              "Calories consumed",
              diet.daily.map((p) => p.calories),
              COLORS.emerald
            )}
          />
        </ChartCard>

        <ChartCard title="Water Intake" subtitle={`Last ${days} days`}>
          <BarChartView
            data={barData(
              waterLabels,
              "Water (ml)",
              water.daily.map((p) => p.ml),
              COLORS.sky
            )}
          />
        </ChartCard>

        <ChartCard title="Workout Frequency" subtitle={`Last ${days} days`}>
          <BarChartView
            data={barData(
              workoutLabels,
              "Workouts",
              workouts.daily.map((p) => p.workouts),
              COLORS.indigo
            )}
          />
        </ChartCard>

        <ChartCard title="Weekly Progress" subtitle="Burned vs consumed (7 days)">
          <LineChartView
            showLegend
            data={{
              labels: weeklyLabels,
              datasets: [
                {
                  label: "Burned",
                  data: weekly.daily.map((p) => p.calories_burned),
                  borderColor: COLORS.amber,
                  backgroundColor: `${COLORS.amber}22`,
                  fill: true,
                  tension: 0.35,
                  borderWidth: 2,
                  pointRadius: 2,
                },
                {
                  label: "Consumed",
                  data: weekly.daily.map((p) => p.calories_consumed),
                  borderColor: COLORS.emerald,
                  backgroundColor: `${COLORS.emerald}22`,
                  fill: true,
                  tension: 0.35,
                  borderWidth: 2,
                  pointRadius: 2,
                },
              ],
            }}
          />
        </ChartCard>

        <ChartCard title="Monthly Progress" subtitle="Net calories (30 days)">
          <BarChartView
            data={barData(
              monthlyLabels,
              "Net calories",
              monthly.daily.map((p) => p.calories_consumed - p.calories_burned),
              COLORS.red
            )}
          />
        </ChartCard>
      </div>
    </div>
  );
}

function Empty() {
  return (
    <div className="flex h-full items-center justify-center text-sm text-slate-400">
      No data yet
    </div>
  );
}
