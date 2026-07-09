import { useCallback, useEffect, useMemo, useState } from "react";
import { workoutApi } from "../api/workoutApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import Modal from "../components/Modal";
import ConfirmDialog from "../components/ConfirmDialog";
import {
  Field,
  TextInput,
  Select,
  TextArea,
  PrimaryButton,
  GhostButton,
} from "../components/ui";

const CATEGORIES = ["strength", "cardio", "flexibility", "sports", "other"];

const emptyForm = {
  exercise_name: "",
  category: "strength",
  sets: 0,
  reps: 0,
  weight: 0,
  duration_minutes: 0,
  calories_burned: 0,
  notes: "",
  workout_date: new Date().toISOString().slice(0, 10),
};

export default function WorkoutTracker() {
  const toast = useToast();

  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");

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
      const params = {};
      if (search.trim()) params.search = search.trim();
      if (category) params.category = category;
      const data = await workoutApi.list(params);
      setItems(data);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load workouts."));
    } finally {
      setLoading(false);
    }
  }, [search, category]);

  // Debounce search / react to filter changes.
  useEffect(() => {
    const t = setTimeout(fetchItems, 300);
    return () => clearTimeout(t);
  }, [fetchItems]);

  function openAdd() {
    setEditing(null);
    setForm(emptyForm);
    setFormErrors({});
    setModalOpen(true);
  }

  function openEdit(item) {
    setEditing(item);
    setForm({
      exercise_name: item.exercise_name,
      category: item.category,
      sets: item.sets,
      reps: item.reps,
      weight: item.weight,
      duration_minutes: item.duration_minutes,
      calories_burned: item.calories_burned,
      notes: item.notes || "",
      workout_date: item.workout_date,
    });
    setFormErrors({});
    setModalOpen(true);
  }

  function validate() {
    const e = {};
    if (!form.exercise_name.trim())
      e.exercise_name = "Exercise name is required.";
    if (!form.category) e.category = "Category is required.";
    if (!form.workout_date) e.workout_date = "Date is required.";
    for (const [k, label] of [
      ["sets", "Sets"],
      ["reps", "Reps"],
      ["weight", "Weight"],
      ["duration_minutes", "Duration"],
      ["calories_burned", "Calories"],
    ]) {
      if (form[k] === "" || Number(form[k]) < 0)
        e[k] = `${label} must be 0 or more.`;
    }
    setFormErrors(e);
    return Object.keys(e).length === 0;
  }

  async function handleSubmit(ev) {
    ev.preventDefault();
    if (!validate()) return;
    setSaving(true);
    const payload = {
      ...form,
      exercise_name: form.exercise_name.trim(),
      sets: Number(form.sets),
      reps: Number(form.reps),
      weight: Number(form.weight),
      duration_minutes: Number(form.duration_minutes),
      calories_burned: Number(form.calories_burned),
      notes: form.notes.trim() || null,
    };
    try {
      if (editing) {
        await workoutApi.update(editing.id, payload);
        toast.success("Workout updated.");
      } else {
        await workoutApi.create(payload);
        toast.success("Workout added.");
      }
      setModalOpen(false);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not save workout."));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await workoutApi.remove(deleteTarget.id);
      toast.success("Workout deleted.");
      setDeleteTarget(null);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete workout."));
    } finally {
      setDeleting(false);
    }
  }

  const totalCalories = useMemo(
    () => items.reduce((sum, w) => sum + (w.calories_burned || 0), 0),
    [items]
  );

  return (
    <div className="mx-auto max-w-6xl">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Workout Tracker</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {items.length} entries · {totalCalories.toFixed(0)} kcal burned
          </p>
        </div>
        <PrimaryButton onClick={openAdd}>+ Add Workout</PrimaryButton>
      </div>

      {/* Search + filter */}
      <div className="mb-4 flex flex-wrap gap-3">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search exercise…"
          className="min-w-[200px] flex-1 rounded-lg border border-slate-300 dark:border-slate-600 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500"
        />
        <select
          value={category}
          onChange={(e) => setCategory(e.target.value)}
          className="rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500"
        >
          <option value="">All categories</option>
          {CATEGORIES.map((c) => (
            <option key={c} value={c}>
              {c[0].toUpperCase() + c.slice(1)}
            </option>
          ))}
        </select>
      </div>

      {/* Table / states */}
      <div className="overflow-hidden rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800">
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-400">
            Loading workouts…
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
            No workouts found. Add your first one!
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 dark:bg-slate-900 text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">Exercise</th>
                  <th className="px-4 py-3">Category</th>
                  <th className="px-4 py-3">Sets×Reps</th>
                  <th className="px-4 py-3">Weight</th>
                  <th className="px-4 py-3">Duration</th>
                  <th className="px-4 py-3">Calories</th>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
                {items.map((w) => (
                  <tr key={w.id} className="hover:bg-slate-50 dark:hover:bg-slate-700/40">
                    <td className="px-4 py-3 font-medium text-slate-800 dark:text-slate-100">
                      {w.exercise_name}
                    </td>
                    <td className="px-4 py-3 capitalize text-slate-600 dark:text-slate-300">
                      {w.category}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {w.sets}×{w.reps}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{w.weight} kg</td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {w.duration_minutes} min
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {w.calories_burned} kcal
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {w.workout_date}
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => openEdit(w)}
                        className="mr-3 text-brand-600 hover:underline"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => setDeleteTarget(w)}
                        className="text-red-600 dark:text-red-400 hover:underline"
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

      {/* Add / Edit modal */}
      <Modal
        open={modalOpen}
        title={editing ? "Edit Workout" : "Add Workout"}
        onClose={() => setModalOpen(false)}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <Field label="Exercise name" error={formErrors.exercise_name}>
            <TextInput
              value={form.exercise_name}
              error={formErrors.exercise_name}
              onChange={(e) =>
                setForm({ ...form, exercise_name: e.target.value })
              }
              placeholder="e.g. Bench Press"
            />
          </Field>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Category" error={formErrors.category}>
              <Select
                value={form.category}
                error={formErrors.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
              >
                {CATEGORIES.map((c) => (
                  <option key={c} value={c}>
                    {c[0].toUpperCase() + c.slice(1)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Date" error={formErrors.workout_date}>
              <TextInput
                type="date"
                value={form.workout_date}
                error={formErrors.workout_date}
                onChange={(e) =>
                  setForm({ ...form, workout_date: e.target.value })
                }
              />
            </Field>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Sets" error={formErrors.sets}>
              <TextInput
                type="number"
                min="0"
                value={form.sets}
                error={formErrors.sets}
                onChange={(e) => setForm({ ...form, sets: e.target.value })}
              />
            </Field>
            <Field label="Reps" error={formErrors.reps}>
              <TextInput
                type="number"
                min="0"
                value={form.reps}
                error={formErrors.reps}
                onChange={(e) => setForm({ ...form, reps: e.target.value })}
              />
            </Field>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <Field label="Weight (kg)" error={formErrors.weight}>
              <TextInput
                type="number"
                min="0"
                step="0.5"
                value={form.weight}
                error={formErrors.weight}
                onChange={(e) => setForm({ ...form, weight: e.target.value })}
              />
            </Field>
            <Field label="Duration (min)" error={formErrors.duration_minutes}>
              <TextInput
                type="number"
                min="0"
                value={form.duration_minutes}
                error={formErrors.duration_minutes}
                onChange={(e) =>
                  setForm({ ...form, duration_minutes: e.target.value })
                }
              />
            </Field>
            <Field label="Calories" error={formErrors.calories_burned}>
              <TextInput
                type="number"
                min="0"
                value={form.calories_burned}
                error={formErrors.calories_burned}
                onChange={(e) =>
                  setForm({ ...form, calories_burned: e.target.value })
                }
              />
            </Field>
          </div>

          <Field label="Notes (optional)">
            <TextArea
              rows={2}
              value={form.notes}
              onChange={(e) => setForm({ ...form, notes: e.target.value })}
              placeholder="Any notes…"
            />
          </Field>

          <div className="flex justify-end gap-3 pt-2">
            <GhostButton type="button" onClick={() => setModalOpen(false)}>
              Cancel
            </GhostButton>
            <PrimaryButton type="submit" disabled={saving}>
              {saving ? "Saving…" : editing ? "Update" : "Add"}
            </PrimaryButton>
          </div>
        </form>
      </Modal>

      <ConfirmDialog
        open={!!deleteTarget}
        title="Delete workout"
        message={`Delete "${deleteTarget?.exercise_name}"? This cannot be undone.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
        loading={deleting}
      />
    </div>
  );
}
