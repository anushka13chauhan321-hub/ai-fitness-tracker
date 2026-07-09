import { NavLink } from "react-router-dom";
import { navItems } from "../lib/navItems";


// Shared nav list, reused by the desktop sidebar and the mobile drawer.
export function NavList({ onNavigate }) {
  return (
    <nav className="flex flex-col gap-1 p-3">
      {navItems.map((item) => (
        <NavLink
          key={item.label}
          to={item.to}
          onClick={onNavigate}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition ${
              isActive
                ? "bg-brand-50 text-brand-700 dark:bg-brand-500/15 dark:text-brand-100"
                : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-700"
            }`
          }
        >
          <span aria-hidden="true">{item.icon}</span>
          {item.label}
        </NavLink>
      ))}
    </nav>
  );
}

function Brand() {
  return (
    <div className="flex h-16 items-center gap-2 border-b border-slate-200 px-6 dark:border-slate-700">
      <span aria-hidden="true" className="text-xl">💪</span>
      <span className="font-semibold text-slate-800 dark:text-slate-100">FitTrack</span>
    </div>
  );
}

export default function Sidebar() {
  return (
    <aside className="hidden w-60 shrink-0 overflow-y-auto border-r border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-800 md:block">
      <div className="sticky top-0 bg-white dark:bg-slate-800">
        <Brand />
      </div>
      <NavList />
    </aside>
  );
}

// Slide-in drawer for small screens.
export function MobileSidebar({ open, onClose }) {
  return (
    <div
      className={`fixed inset-0 z-50 md:hidden ${open ? "" : "pointer-events-none"}`}
      aria-hidden={!open}
    >
      <div
        className={`absolute inset-0 bg-black/40 transition-opacity ${
          open ? "opacity-100" : "opacity-0"
        }`}
        onClick={onClose}
      />
      <div
        role="dialog"
        aria-label="Navigation menu"
        className={`absolute left-0 top-0 h-full w-64 overflow-y-auto bg-white shadow-xl transition-transform dark:bg-slate-800 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between border-b border-slate-200 px-6 py-4 dark:border-slate-700">
          <span className="font-semibold text-slate-800 dark:text-slate-100">
            💪 FitTrack
          </span>
          <button
            onClick={onClose}
            aria-label="Close menu"
            className="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
          >
            ✕
          </button>
        </div>
        <NavList onNavigate={onClose} />
      </div>
    </div>
  );
}
