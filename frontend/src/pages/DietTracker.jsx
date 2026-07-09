import { useCallback, useEffect, useMemo, useState } from "react";
import { dietApi } from "../api/dietApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import Modal from "../components/Modal";
import ConfirmDialog from "../components/ConfirmDialog";
import {
  Field,
  TextInput,
  Select,
  PrimaryButton,
  GhostButton,
} from "../components/ui";

const MEAL_TYPES = ["breakfast", "lunch", "dinner", "snack"];

const emptyForm = {
  meal_type: "breakfast",
  food_name: "",
  calories: 0,
  protein: 0,
  carbohydrates: 0,
  fats: 0,
  meal_time: "",
  date: new Date().toISOString().slice(0, 10),
};

export default function DietTracker() {
  const toast = useToast();

  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [search, setSearch] = useState("");
  const [mealType, setMealType] = useState("");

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
      if (mealType) params.meal_type = mealType;
      const data = await dietApi.list(params);
      setItems(data);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load meals."));
    } finally {
      setLoading(false);
    }
  }, [search, mealType]);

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
      meal_type: item.meal_type,
      food_name: item.food_name,
      calories: item.calories,
      protein: item.protein,
      carbohydrates: item.carbohydrates,
      fats: item.fats,
      meal_time: item.meal_time ? item.meal_time.slice(0, 5) : "",
      date: item.date,
    });
    setFormErrors({});
    setModalOpen(true);
  }

  function validate() {
    const e = {};
    if (!form.food_name.trim()) e.food_name = "Food name is required.";
    if (!form.meal_type) e.meal_type = "Meal type is required.";
    if (!form.date) e.date = "Date is required.";
    for (const [k, label] of [
      ["calories", "Calories"],
      ["protein", "Protein"],
      ["carbohydrates", "Carbs"],
      ["fats", "Fats"],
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
      food_name: form.food_name.trim(),
      calories: Number(form.calories),
      protein: Number(form.protein),
      carbohydrates: Number(form.carbohydrates),
      fats: Number(form.fats),
      meal_time: form.meal_time ? form.meal_time : null,
    };
    try {
      if (editing) {
        await dietApi.update(editing.id, payload);
        toast.success("Meal updated.");
      } else {
        await dietApi.create(payload);
        toast.success("Meal added.");
      }
      setModalOpen(false);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not save meal."));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await dietApi.remove(deleteTarget.id);
      toast.success("Meal deleted.");
      setDeleteTarget(null);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete meal."));
    } finally {
      setDeleting(false);
    }
  }

  const totalCalories = useMemo(
    () => items.reduce((sum, m) => sum + (m.calories || 0), 0),
    [items]
  );

  return (
    <div className="mx-auto max-w-6xl">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Diet Tracker</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {items.length} meals · {totalCalories.toFixed(0)} kcal consumed
          </p>
        </div>
        <PrimaryButton onClick={openAdd}>+ Add Meal</PrimaryButton>
      </div>

      <div className="mb-4 flex flex-wrap gap-3">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search food…"
          className="min-w-[200px] flex-1 rounded-lg border border-slate-300 dark:border-slate-600 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500"
        />
        <select
          value={mealType}
          onChange={(e) => setMealType(e.target.value)}
          className="rounded-lg border border-slate-300 dark:border-slate-600 bg-white dark:bg-slate-800 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500"
        >
          <option value="">All meals</option>
          {MEAL_TYPES.map((m) => (
            <option key={m} value={m}>
              {m[0].toUpperCase() + m.slice(1)}
            </option>
          ))}
        </select>
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800">
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-400">
            Loading meals…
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
            No meals found. Log your first meal!
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 dark:bg-slate-900 text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">Food</th>
                  <th className="px-4 py-3">Meal</th>
                  <th className="px-4 py-3">Calories</th>
                  <th className="px-4 py-3">Protein</th>
                  <th className="px-4 py-3">Carbs</th>
                  <th className="px-4 py-3">Fats</th>
                  <th className="px-4 py-3">Time</th>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
                {items.map((m) => (
                  <tr key={m.id} className="hover:bg-slate-50 dark:hover:bg-slate-700/40">
                    <td className="px-4 py-3 font-medium text-slate-800 dark:text-slate-100">
                      {m.food_name}
                    </td>
                    <td className="px-4 py-3 capitalize text-slate-600 dark:text-slate-300">
                      {m.meal_type}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {m.calories} kcal
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{m.protein} g</td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {m.carbohydrates} g
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{m.fats} g</td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {m.meal_time ? m.meal_time.slice(0, 5) : "—"}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{m.date}</td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => openEdit(m)}
                        className="mr-3 text-brand-600 hover:underline"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => setDeleteTarget(m)}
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

      <Modal
        open={modalOpen}
        title={editing ? "Edit Meal" : "Add Meal"}
        onClose={() => setModalOpen(false)}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <Field label="Food name" error={formErrors.food_name}>
            <TextInput
              value={form.food_name}
              error={formErrors.food_name}
              onChange={(e) => setForm({ ...form, food_name: e.target.value })}
              placeholder="e.g. Grilled Chicken"
            />
          </Field>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Meal type" error={formErrors.meal_type}>
              <Select
                value={form.meal_type}
                error={formErrors.meal_type}
                onChange={(e) => setForm({ ...form, meal_type: e.target.value })}
              >
                {MEAL_TYPES.map((m) => (
                  <option key={m} value={m}>
                    {m[0].toUpperCase() + m.slice(1)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Date" error={formErrors.date}>
              <TextInput
                type="date"
                value={form.date}
                error={formErrors.date}
                onChange={(e) => setForm({ ...form, date: e.target.value })}
              />
            </Field>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Calories" error={formErrors.calories}>
              <TextInput
                type="number"
                min="0"
                value={form.calories}
                error={formErrors.calories}
                onChange={(e) => setForm({ ...form, calories: e.target.value })}
              />
            </Field>
            <Field label="Meal time (optional)">
              <TextInput
                type="time"
                value={form.meal_time}
                onChange={(e) => setForm({ ...form, meal_time: e.target.value })}
              />
            </Field>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <Field label="Protein (g)" error={formErrors.protein}>
              <TextInput
                type="number"
                min="0"
                step="0.1"
                value={form.protein}
                error={formErrors.protein}
                onChange={(e) => setForm({ ...form, protein: e.target.value })}
              />
            </Field>
            <Field label="Carbs (g)" error={formErrors.carbohydrates}>
              <TextInput
                type="number"
                min="0"
                step="0.1"
                value={form.carbohydrates}
                error={formErrors.carbohydrates}
                onChange={(e) =>
                  setForm({ ...form, carbohydrates: e.target.value })
                }
              />
            </Field>
            <Field label="Fats (g)" error={formErrors.fats}>
              <TextInput
                type="number"
                min="0"
                step="0.1"
                value={form.fats}
                error={formErrors.fats}
                onChange={(e) => setForm({ ...form, fats: e.target.value })}
              />
            </Field>
          </div>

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
        title="Delete meal"
        message={`Delete "${deleteTarget?.food_name}"? This cannot be undone.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
        loading={deleting}
      />
    </div>
  );
}
