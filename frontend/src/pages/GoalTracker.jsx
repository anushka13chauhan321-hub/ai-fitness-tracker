import { useCallback, useEffect, useState } from "react";
import { goalApi } from "../api/goalApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import Modal from "../components/Modal";
import ConfirmDialog from "../components/ConfirmDialog";
import { Field, TextInput, Select, PrimaryButton, GhostButton } from "../components/ui";

const STATUSES = ["active", "completed", "abandoned"];
const PAGE_SIZE = 10;

const emptyForm = {
  target_weight: "",
  target_calories: "",
  target_water: "",
  target_workouts_per_week: "",
  target_steps: "",
  deadline: "",
  status: "active",
};

const statusBadge = {
  active: "bg-brand-50 text-brand-700 dark:bg-brand-500/15 dark:text-brand-100",
  completed:
    "bg-emerald-50 text-emerald-700 dark:bg-emerald-500/15 dark:text-emerald-300",
  abandoned: "bg-slate-100 text-slate-500 dark:bg-slate-700 dark:text-slate-400",
};

export default function GoalTracker() {
  const toast = useToast();

  const [items, setItems] = useState([]);
  const [total, setTotal] = useState(0);
  const [pages, setPages] = useState(0);
  const [page, setPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [formErrors, setFormErrors] = useState({});
  const [saving, setSaving] = useState(false);

  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const fetchItems = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const params = { page, size: PAGE_SIZE };
      if (statusFilter) params.status = statusFilter;
      const data = await goalApi.list(params);
      setItems(data.items);
      setTotal(data.total);
      setPages(data.pages);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load goals."));
    } finally {
      setLoading(false);
    }
  }, [page, statusFilter]);

  useEffect(() => {
    fetchItems();
  }, [fetchItems]);

  function openAdd() {
    setEditing(null);
    setForm(emptyForm);
    setFormErrors({});
    setModalOpen(true);
  }

  function openEdit(g) {
    setEditing(g);
    setForm({
      target_weight: g.target_weight ?? "",
      target_calories: g.target_calories ?? "",
      target_water: g.target_water ?? "",
      target_workouts_per_week: g.target_workouts_per_week ?? "",
      target_steps: g.target_steps ?? "",
      deadline: g.deadline ?? "",
      status: g.status,
    });
    setFormErrors({});
    setModalOpen(true);
  }

  function num(v) {
    return v === "" ? null : Number(v);
  }

  function intNum(v) {
    // Integer backend fields — round so a typed decimal doesn't trigger a 422.
    return v === "" ? null : Math.round(Number(v));
  }

  function validate() {
    const e = {};
    const targets = [
      form.target_weight,
      form.target_calories,
      form.target_water,
      form.target_workouts_per_week,
      form.target_steps,
    ];
    if (targets.every((t) => t === "" || t === null)) {
      e._form = "Set at least one target.";
    }
    if (form.target_weight !== "" && Number(form.target_weight) <= 0)
      e.target_weight = "Must be greater than 0.";
    if (
      form.target_workouts_per_week !== "" &&
      (Number(form.target_workouts_per_week) < 0 ||
        Number(form.target_workouts_per_week) > 21)
    )
      e.target_workouts_per_week = "Must be between 0 and 21.";
    setFormErrors(e);
    return Object.keys(e).length === 0;
  }

  async function handleSubmit(ev) {
    ev.preventDefault();
    if (!validate()) return;
    setSaving(true);
    const payload = {
      target_weight: num(form.target_weight),
      target_calories: num(form.target_calories),
      target_water: intNum(form.target_water),
      target_workouts_per_week: intNum(form.target_workouts_per_week),
      target_steps: intNum(form.target_steps),
      deadline: form.deadline || null,
      status: form.status,
    };
    try {
      if (editing) {
        await goalApi.update(editing.id, payload);
        toast.success("Goal updated.");
      } else {
        await goalApi.create(payload);
        toast.success("Goal created.");
      }
      setModalOpen(false);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not save goal."));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await goalApi.remove(deleteTarget.id);
      toast.success("Goal deleted.");
      setDeleteTarget(null);
      // If we removed the last item on a page, step back a page.
      if (items.length === 1 && page > 1) setPage((p) => p - 1);
      else fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete goal."));
    } finally {
      setDeleting(false);
    }
  }

  function targetSummary(g) {
    const parts = [];
    if (g.target_weight != null) parts.push(`${g.target_weight} kg`);
    if (g.target_calories != null) parts.push(`${g.target_calories} kcal`);
    if (g.target_water != null) parts.push(`${g.target_water} ml water`);
    if (g.target_workouts_per_week != null)
      parts.push(`${g.target_workouts_per_week} workouts/wk`);
    if (g.target_steps != null) parts.push(`${g.target_steps} steps`);
    return parts.join(" · ") || "—";
  }

  return (
    <div className="mx-auto max-w-6xl">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
            Goal Tracker
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {total} goal{total === 1 ? "" : "s"}
          </p>
        </div>
        <PrimaryButton onClick={openAdd}>+ New Goal</PrimaryButton>
      </div>

      <div className="mb-4 flex flex-wrap gap-3">
        <select
          value={statusFilter}
          onChange={(e) => {
            setPage(1);
            setStatusFilter(e.target.value);
          }}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-100"
        >
          <option value="">All statuses</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {s[0].toUpperCase() + s.slice(1)}
            </option>
          ))}
        </select>
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-800">
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-400">
            Loading goals…
          </div>
        ) : error ? (
          <div className="p-10 text-center">
            <p className="text-sm text-red-600 dark:text-red-400">{error}</p>
            <button
              onClick={fetchItems}
              className="mt-3 text-sm font-medium text-brand-600 hover:underline"
            >
              Retry
            </button>
          </div>
        ) : items.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-400">
            No goals yet. Set your first goal!
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-wide text-slate-500 dark:bg-slate-900/50 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">Targets</th>
                  <th className="px-4 py-3">Deadline</th>
                  <th className="px-4 py-3">Status</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
                {items.map((g) => (
                  <tr
                    key={g.id}
                    className="hover:bg-slate-50 dark:hover:bg-slate-700/40"
                  >
                    <td className="px-4 py-3 font-medium text-slate-800 dark:text-slate-100">
                      {targetSummary(g)}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {g.deadline || "—"}
                    </td>
                    <td className="px-4 py-3">
                      <span
                        className={`rounded-full px-2 py-0.5 text-xs font-medium capitalize ${statusBadge[g.status]}`}
                      >
                        {g.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => openEdit(g)}
                        className="mr-3 text-brand-600 hover:underline"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => setDeleteTarget(g)}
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
        )}
      </div>

      {pages > 1 && (
        <div className="mt-4 flex items-center justify-center gap-3">
          <GhostButton disabled={page <= 1} onClick={() => setPage((p) => p - 1)}>
            Previous
          </GhostButton>
          <span className="text-sm text-slate-500 dark:text-slate-400">
            Page {page} of {pages}
          </span>
          <GhostButton
            disabled={page >= pages}
            onClick={() => setPage((p) => p + 1)}
          >
            Next
          </GhostButton>
        </div>
      )}

      <Modal
        open={modalOpen}
        title={editing ? "Edit Goal" : "New Goal"}
        onClose={() => setModalOpen(false)}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          {formErrors._form && (
            <div className="rounded-lg bg-red-50 px-3 py-2 text-xs text-red-600 dark:bg-red-500/10 dark:text-red-400">
              {formErrors._form}
            </div>
          )}
          <div className="grid grid-cols-2 gap-4">
            <Field label="Target weight (kg)" error={formErrors.target_weight}>
              <TextInput
                type="number"
                min="0"
                step="0.1"
                value={form.target_weight}
                error={formErrors.target_weight}
                onChange={(e) =>
                  setForm({ ...form, target_weight: e.target.value })
                }
              />
            </Field>
            <Field label="Target calories (kcal)">
              <TextInput
                type="number"
                min="0"
                value={form.target_calories}
                onChange={(e) =>
                  setForm({ ...form, target_calories: e.target.value })
                }
              />
            </Field>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Target water (ml)">
              <TextInput
                type="number"
                min="0"
                value={form.target_water}
                onChange={(e) =>
                  setForm({ ...form, target_water: e.target.value })
                }
              />
            </Field>
            <Field
              label="Workouts / week"
              error={formErrors.target_workouts_per_week}
            >
              <TextInput
                type="number"
                min="0"
                max="21"
                value={form.target_workouts_per_week}
                error={formErrors.target_workouts_per_week}
                onChange={(e) =>
                  setForm({ ...form, target_workouts_per_week: e.target.value })
                }
              />
            </Field>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Target steps">
              <TextInput
                type="number"
                min="0"
                value={form.target_steps}
                onChange={(e) =>
                  setForm({ ...form, target_steps: e.target.value })
                }
              />
            </Field>
            <Field label="Deadline">
              <TextInput
                type="date"
                value={form.deadline}
                onChange={(e) => setForm({ ...form, deadline: e.target.value })}
              />
            </Field>
          </div>

          <Field label="Status">
            <Select
              value={form.status}
              onChange={(e) => setForm({ ...form, status: e.target.value })}
            >
              {STATUSES.map((s) => (
                <option key={s} value={s}>
                  {s[0].toUpperCase() + s.slice(1)}
                </option>
              ))}
            </Select>
          </Field>

          <div className="flex justify-end gap-3 pt-2">
            <GhostButton type="button" onClick={() => setModalOpen(false)}>
              Cancel
            </GhostButton>
            <PrimaryButton type="submit" disabled={saving}>
              {saving ? "Saving…" : editing ? "Update" : "Create"}
            </PrimaryButton>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={!!deleteTarget}
        title="Delete goal"
        message="Delete this goal? This cannot be undone."
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
        loading={deleting}
      />
    </div>
  );
}
