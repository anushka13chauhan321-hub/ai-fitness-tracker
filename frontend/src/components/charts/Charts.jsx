import "../../lib/chartSetup";
import { Line, Bar, Doughnut } from "react-chartjs-2";
import { useTheme } from "../../context/ThemeContext";

export function ChartCard({ title, subtitle, children, className = "" }) {
  return (
    <div
      className={`rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800 ${className}`}
    >
      <div className="mb-4">
        <h3 className="text-sm font-semibold text-slate-800 dark:text-slate-100">
          {title}
        </h3>
        {subtitle && (
          <p className="text-xs text-slate-400 dark:text-slate-500">{subtitle}</p>
        )}
      </div>
      <div className="h-64">{children}</div>
    </div>
  );
}

function useAxisOptions(showLegend = false) {
  const { theme } = useTheme();
  const grid = theme === "dark" ? "rgba(148,163,184,0.15)" : "rgba(0,0,0,0.06)";
  const ticks = theme === "dark" ? "#94a3b8" : "#64748b";
  return {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        display: showLegend,
        labels: { color: ticks, boxWidth: 12, font: { size: 11 } },
      },
      tooltip: { mode: "index", intersect: false },
    },
    scales: {
      x: { grid: { color: grid }, ticks: { color: ticks, font: { size: 10 } } },
      y: {
        grid: { color: grid },
        ticks: { color: ticks, font: { size: 10 } },
        beginAtZero: true,
      },
    },
  };
}

export function LineChartView({ data, showLegend = false, options = {} }) {
  const base = useAxisOptions(showLegend);
  return <Line data={data} options={{ ...base, ...options }} />;
}

export function BarChartView({ data, showLegend = false, options = {} }) {
  const base = useAxisOptions(showLegend);
  return <Bar data={data} options={{ ...base, ...options }} />;
}

export function DoughnutChartView({ data, centerText, options = {} }) {
  const { theme } = useTheme();
  const ticks = theme === "dark" ? "#94a3b8" : "#64748b";
  const opts = {
    responsive: true,
    maintainAspectRatio: false,
    cutout: "72%",
    plugins: {
      legend: { display: false },
      tooltip: { enabled: true },
    },
    ...options,
  };
  return (
    <div className="relative h-full">
      <Doughnut data={data} options={opts} />
      {centerText != null && (
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <span
            className="text-3xl font-bold"
            style={{ color: theme === "dark" ? "#e2e8f0" : "#1e293b" }}
          >
            {centerText}
          </span>
          <span className="text-xs" style={{ color: ticks }}>
            complete
          </span>
        </div>
      )}
    </div>
  );
}
