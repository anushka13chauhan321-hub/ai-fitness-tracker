import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

const TITLES = {
  "/dashboard": "Dashboard",
  "/workouts": "Workout Tracker",
  "/diet": "Diet Tracker",
  "/water": "Water Tracker",
  "/weight": "Weight Tracker",
  "/goals": "Goal Tracker",
  "/analytics": "Analytics",
  "/bmi": "BMI Calculator",
  "/ai": "AI Coach",
  "/reports": "Reports",
  "/reminders": "Reminders",
  "/profile": "Profile",
  "/admin": "Admin Panel",
};

export default function Navbar({ onMenuClick }) {
  const { user, logout } = useAuth();
  const { theme, toggle } = useTheme();
  const navigate = useNavigate();
  const location = useLocation();
  const title = TITLES[location.pathname] || "FitTrack";

  function handleLogout() {
    logout();
    navigate("/login", { replace: true });
  }

  const initial = user?.full_name?.charAt(0)?.toUpperCase() || "?";

  return (
    <header className="flex h-16 items-center justify-between border-b border-slate-200 bg-white px-4 dark:border-slate-700 dark:bg-slate-800 sm:px-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          aria-label="Open menu"
          className="flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 text-slate-500 transition hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-700 md:hidden"
        >
          ☰
        </button>
        <h1 className="text-lg font-semibold text-slate-800 dark:text-slate-100">
          {title}
        </h1>
      </div>
      <div className="flex items-center gap-3">
        <button
          onClick={toggle}
          className="flex h-9 w-9 items-center justify-center rounded-lg border border-slate-200 text-slate-500 transition hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-700"
          title={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
          aria-label="Toggle dark mode"
        >
          {theme === "dark" ? "☀️" : "🌙"}
        </button>
        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-100 text-sm font-semibold text-brand-700 dark:bg-brand-500/20 dark:text-brand-100">
          {initial}
        </div>
        <div className="hidden text-right sm:block">
          <p className="text-sm font-medium text-slate-700 dark:text-slate-200">
            {user?.full_name}
          </p>
          <p className="text-xs text-slate-400 dark:text-slate-500">
            {user?.email}
          </p>
        </div>
        <button
          onClick={handleLogout}
          className="rounded-lg border border-slate-200 px-3 py-1.5 text-sm font-medium text-slate-600 transition hover:bg-slate-100 dark:border-slate-600 dark:text-slate-300 dark:hover:bg-slate-700"
        >
          Logout
        </button>
      </div>
    </header>
  );
}
