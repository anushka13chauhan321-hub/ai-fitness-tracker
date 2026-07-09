import { useCallback, useEffect, useMemo, useState } from "react";
import { weightApi } from "../api/weightApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import Modal from "../components/Modal";
import ConfirmDialog from "../components/ConfirmDialog";
import { Field, TextInput, PrimaryButton, GhostButton } from "../components/ui";

const emptyForm = {
  weight: "",
  body_fat_percentage: "",
  date: new Date().toISOString().slice(0, 10),
};

export default function WeightTracker() {
  const toast = useToast();

  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [search, setSearch] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");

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
      if (dateFrom) params.date_from = dateFrom;
      if (dateTo) params.date_to = dateTo;
      const data = await weightApi.list(params);
      setItems(data);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load weight entries."));
    } finally {
      setLoading(false);
    }
  }, [dateFrom, dateTo]);

  useEffect(() => {
    const t = setTimeout(fetchItems, 300);
    return () => clearTimeout(t);
  }, [fetchItems]);

  const visible = useMemo(() => {
    if (!search.trim()) return items;
    const q = search.trim().toLowerCase();
    return items.filter(
      (w) =>
        w.date.toLowerCase().includes(q) ||
        String(w.weight).includes(q) ||
        String(w.body_fat_percentage ?? "").includes(q)
    );
  }, [items, search]);

  const latest = items[0]; // list is ordered date desc

  function openAdd() {
    setEditing(null);
    setForm(emptyForm);
    setFormErrors({});
    setModalOpen(true);
  }

  function openEdit(item) {
    setEditing(item);
    setForm({
      weight: item.weight,
      body_fat_percentage:
        item.body_fat_percentage === null ? "" : item.body_fat_percentage,
      date: item.date,
    });
    setFormErrors({});
    setModalOpen(true);
  }

  function validate() {
    const e = {};
    if (!form.date) e.date = "Date is required.";
    if (form.weight === "" || Number(form.weight) <= 0)
      e.weight = "Weight must be greater than 0.";
    if (form.body_fat_percentage !== "") {
      const bf = Number(form.body_fat_percentage);
      if (bf < 0 || bf > 100)
        e.body_fat_percentage = "Body fat must be between 0 and 100.";
    }
    setFormErrors(e);
    return Object.keys(e).length === 0;
  }

  async function handleSubmit(ev) {
    ev.preventDefault();
    if (!validate()) return;
    setSaving(true);
    const payload = {
      weight: Number(form.weight),
      body_fat_percentage:
        form.body_fat_percentage === ""
          ? null
          : Number(form.body_fat_percentage),
      date: form.date,
    };
    try {
      if (editing) {
        await weightApi.update(editing.id, payload);
        toast.success("Weight entry updated.");
      } else {
        await weightApi.create(payload);
        toast.success("Weight entry added.");
      }
      setModalOpen(false);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not save weight entry."));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await weightApi.remove(deleteTarget.id);
      toast.success("Weight entry deleted.");
      setDeleteTarget(null);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete entry."));
    } finally {
      setDeleting(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Weight Tracker</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {items.length} entries
            {latest ? ` · latest ${latest.weight} kg` : ""}
          </p>
        </div>
        <PrimaryButton onClick={openAdd}>+ Add Entry</PrimaryButton>
      </div>

      <div className="mb-4 flex flex-wrap items-end gap-3">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search…"
          className="min-w-[160px] flex-1 rounded-lg border border-slate-300 dark:border-slate-600 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500"
        />
        <div>
          <label className="mb-1 block text-xs text-slate-500 dark:text-slate-400">From</label>
          <input
            type="date"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
            className="rounded-lg border border-slate-300 dark:border-slate-600 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500"
          />
        </div>
        <div>
          <label className="mb-1 block text-xs text-slate-500 dark:text-slate-400">To</label>
          <input
            type="date"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
            className="rounded-lg border border-slate-300 dark:border-slate-600 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500"
          />
        </div>
        {(dateFrom || dateTo) && (
          <GhostButton
            onClick={() => {
              setDateFrom("");
              setDateTo("");
            }}
          >
            Clear
          </GhostButton>
        )}
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800">
        {loading ? (
          <div className="p-10 text-center text-sm text-slate-400">
            Loading entries…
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
        ) : visible.length === 0 ? (
          <div className="p-10 text-center text-sm text-slate-400">
            No weight entries found.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 dark:bg-slate-900 text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3">Weight</th>
                  <th className="px-4 py-3">Body Fat</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
                {visible.map((w) => (
                  <tr key={w.id} className="hover:bg-slate-50 dark:hover:bg-slate-700/40">
                    <td className="px-4 py-3 font-medium text-slate-800 dark:text-slate-100">
                      {w.date}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">{w.weight} kg</td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {w.body_fat_percentage === null
                        ? "—"
                        : `${w.body_fat_percentage}%`}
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

      <Modal
        open={modalOpen}
        title={editing ? "Edit Weight Entry" : "Add Weight Entry"}
        onClose={() => setModalOpen(false)}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <Field label="Date" error={formErrors.date}>
            <TextInput
              type="date"
              value={form.date}
              error={formErrors.date}
              onChange={(e) => setForm({ ...form, date: e.target.value })}
            />
          </Field>

          <div className="grid grid-cols-2 gap-4">
            <Field label="Weight (kg)" error={formErrors.weight}>
              <TextInput
                type="number"
                min="0"
                step="0.1"
                value={form.weight}
                error={formErrors.weight}
                onChange={(e) => setForm({ ...form, weight: e.target.value })}
                placeholder="e.g. 72.5"
              />
            </Field>
            <Field
              label="Body fat % (optional)"
              error={formErrors.body_fat_percentage}
            >
              <TextInput
                type="number"
                min="0"
                max="100"
                step="0.1"
                value={form.body_fat_percentage}
                error={formErrors.body_fat_percentage}
                onChange={(e) =>
                  setForm({ ...form, body_fat_percentage: e.target.value })
                }
                placeholder="e.g. 18"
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
        title="Delete weight entry"
        message={`Delete the entry for ${deleteTarget?.date}? This cannot be undone.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
        loading={deleting}
      />
    </div>
  );
}
