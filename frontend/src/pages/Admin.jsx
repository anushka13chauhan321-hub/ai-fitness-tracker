import { useCallback, useEffect, useState } from "react";
import { adminApi } from "../api/adminApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import ConfirmDialog from "../components/ConfirmDialog";
import { PrimaryButton } from "../components/ui";

function StatBox({ label, value }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-800">
      <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-1 text-2xl font-bold text-slate-800 dark:text-slate-100">
        {value}
      </p>
    </div>
  );
}

export default function Admin() {
  const toast = useToast();
  const [state, setState] = useState("loading"); // loading | denied | ready
  const [stats, setStats] = useState(null);
  const [users, setUsers] = useState([]);
  const [logs, setLogs] = useState([]);
  const [search, setSearch] = useState("");
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const [claiming, setClaiming] = useState(false);

  const loadAll = useCallback(async (searchTerm = "") => {
    try {
      const [s, u, l] = await Promise.all([
        adminApi.stats(),
        adminApi.users({ size: 50, search: searchTerm || undefined }),
        adminApi.auditLogs(),
      ]);
      setStats(s);
      setUsers(u.items);
      setLogs(l);
      setState("ready");
    } catch (err) {
      if (err?.response?.status === 403) {
        setState("denied");
      } else {
        toast.error(getErrorMessage(err, "Failed to load admin data."));
        setState("error");
      }
    }
  }, [toast]);

  useEffect(() => {
    loadAll();
  }, [loadAll]);

  async function claim() {
    setClaiming(true);
    try {
      await adminApi.claim();
      toast.success("You are now an admin.");
      setState("loading");
      loadAll();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not claim admin access."));
    } finally {
      setClaiming(false);
    }
  }

  async function toggleActive(u) {
    try {
      const updated = u.is_active
        ? await adminApi.deactivate(u.id)
        : await adminApi.activate(u.id);
      setUsers((prev) => prev.map((x) => (x.id === u.id ? updated : x)));
      toast.success(updated.is_active ? "User activated." : "User deactivated.");
    } catch (err) {
      toast.error(getErrorMessage(err, "Action failed."));
    }
  }

  async function handleDelete() {
    setDeleting(true);
    try {
      await adminApi.remove(deleteTarget.id);
      setUsers((prev) => prev.filter((x) => x.id !== deleteTarget.id));
      toast.success("User deleted.");
      setDeleteTarget(null);
      loadAll(search);
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete user."));
    } finally {
      setDeleting(false);
    }
  }

  if (state === "loading") {
    return (
      <div className="mx-auto max-w-5xl">
        <div className="h-96 animate-pulse rounded-2xl border border-slate-200 bg-slate-100 dark:border-slate-700 dark:bg-slate-800" />
      </div>
    );
  }

  if (state === "denied") {
    return (
      <div className="mx-auto max-w-lg animate-fade-in rounded-2xl border border-slate-200 bg-white p-8 text-center dark:border-slate-700 dark:bg-slate-800">
        <p className="text-4xl">🔒</p>
        <h2 className="mt-3 text-xl font-bold text-slate-800 dark:text-slate-100">
          Admin access required
        </h2>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          You don't have admin privileges. If no admin exists yet, you can claim
          the role (first-come, first-served).
        </p>
        <div className="mt-5">
          <PrimaryButton onClick={claim} disabled={claiming}>
            {claiming ? "Claiming…" : "Claim admin access"}
          </PrimaryButton>
        </div>
      </div>
    );
  }

  if (state === "error") {
    return (
      <div className="mx-auto max-w-lg animate-fade-in rounded-2xl border border-slate-200 bg-white p-8 text-center dark:border-slate-700 dark:bg-slate-800">
        <p className="text-4xl">⚠️</p>
        <h2 className="mt-3 text-xl font-bold text-slate-800 dark:text-slate-100">
          Couldn't load the admin panel
        </h2>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          Something went wrong loading admin data. Please try again.
        </p>
        <div className="mt-5">
          <PrimaryButton
            onClick={() => {
              setState("loading");
              loadAll(search);
            }}
          >
            Retry
          </PrimaryButton>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl animate-fade-in">
      <h2 className="mb-6 text-2xl font-bold text-slate-800 dark:text-slate-100">
        Admin Panel
      </h2>

      <div className="mb-8 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-5">
        <StatBox label="Users" value={stats.total_users} />
        <StatBox label="Active" value={stats.active_users} />
        <StatBox label="Inactive" value={stats.inactive_users} />
        <StatBox label="Verified" value={stats.verified_users} />
        <StatBox label="Admins" value={stats.admin_users} />
        <StatBox label="Workouts" value={stats.total_workouts} />
        <StatBox label="Diet logs" value={stats.total_diet_entries} />
        <StatBox label="Water logs" value={stats.total_water_entries} />
        <StatBox label="Weigh-ins" value={stats.total_weight_entries} />
        <StatBox label="Goals" value={stats.total_goals} />
      </div>

      <div className="mb-3 flex items-center gap-3">
        <h3 className="font-semibold text-slate-800 dark:text-slate-100">Users</h3>
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && loadAll(search)}
          placeholder="Search name or email…"
          className="ml-auto rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-100"
        />
        <button
          onClick={() => loadAll(search)}
          className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm dark:border-slate-600 dark:text-slate-300"
        >
          Search
        </button>
      </div>

      <div className="mb-8 overflow-x-auto rounded-2xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-800">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500 dark:bg-slate-900/50 dark:text-slate-400">
            <tr>
              <th className="px-4 py-3">ID</th>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Email</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
            {users.map((u) => (
              <tr key={u.id} className="hover:bg-slate-50 dark:hover:bg-slate-700/40">
                <td className="px-4 py-3 text-slate-500">{u.id}</td>
                <td className="px-4 py-3 font-medium text-slate-800 dark:text-slate-100">
                  {u.full_name}
                  {u.is_admin && (
                    <span className="ml-2 rounded-full bg-violet-100 px-2 py-0.5 text-xs text-violet-700 dark:bg-violet-500/20 dark:text-violet-300">
                      admin
                    </span>
                  )}
                </td>
                <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                  {u.email}
                </td>
                <td className="px-4 py-3">
                  <span
                    className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                      u.is_active
                        ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300"
                        : "bg-slate-100 text-slate-500 dark:bg-slate-700 dark:text-slate-400"
                    }`}
                  >
                    {u.is_active ? "active" : "inactive"}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  <button
                    onClick={() => toggleActive(u)}
                    className="mr-3 text-brand-600 hover:underline"
                  >
                    {u.is_active ? "Deactivate" : "Activate"}
                  </button>
                  <button
                    onClick={() => setDeleteTarget(u)}
                    className="text-red-600 hover:underline"
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <h3 className="mb-3 font-semibold text-slate-800 dark:text-slate-100">
        Recent Audit Logs
      </h3>
      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-800">
        {logs.length === 0 ? (
          <div className="p-6 text-center text-sm text-slate-400">No logs yet.</div>
        ) : (
          <ul className="divide-y divide-slate-100 text-sm dark:divide-slate-700">
            {logs.slice(0, 20).map((l) => (
              <li key={l.id} className="flex items-center gap-3 px-4 py-2.5">
                <span className="font-mono text-xs text-brand-600 dark:text-brand-400">
                  {l.action}
                </span>
                <span className="text-slate-500 dark:text-slate-400">
                  {l.detail || ""}
                </span>
                <span className="ml-auto text-xs text-slate-400">
                  {new Date(l.created_at).toLocaleString()}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <ConfirmDialog
        open={!!deleteTarget}
        title="Delete user"
        message={`Permanently delete ${deleteTarget?.email}? This removes all their data.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
        loading={deleting}
      />
    </div>
  );
}
