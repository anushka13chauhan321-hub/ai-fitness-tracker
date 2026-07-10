import { useCallback, useEffect, useMemo, useState } from "react";
import { waterApi } from "../api/waterApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import Modal from "../components/Modal";
import ConfirmDialog from "../components/ConfirmDialog";
import { Field, TextInput, PrimaryButton, GhostButton } from "../components/ui";

const emptyForm = {
  glasses: 0,
  quantity_ml: 0,
  date: new Date().toISOString().slice(0, 10),
};

export default function WaterTracker() {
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
      const data = await waterApi.list(params);
      setItems(data);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load water entries."));
    } finally {
      setLoading(false);
    }
  }, [dateFrom, dateTo]);

  useEffect(() => {
    const t = setTimeout(fetchItems, 300);
    return () => clearTimeout(t);
  }, [fetchItems]);

  // Client-side quick search across date value.
  const visible = useMemo(() => {
    if (!search.trim()) return items;
    const q = search.trim().toLowerCase();
    return items.filter(
      (w) =>
        w.date.toLowerCase().includes(q) ||
        String(w.glasses).includes(q) ||
        String(w.quantity_ml).includes(q)
    );
  }, [items, search]);

  const totalMl = useMemo(
    () => visible.reduce((sum, w) => sum + (w.quantity_ml || 0), 0),
    [visible]
  );

  function openAdd() {
    setEditing(null);
    setForm(emptyForm);
    setFormErrors({});
    setModalOpen(true);
  }

  function openEdit(item) {
    setEditing(item);
    setForm({
      glasses: item.glasses,
      quantity_ml: item.quantity_ml,
      date: item.date,
    });
    setFormErrors({});
    setModalOpen(true);
  }

  function validate() {
    const e = {};
    if (!form.date) e.date = "Date is required.";
    if (form.glasses === "" || Number(form.glasses) < 0)
      e.glasses = "Glasses must be 0 or more.";
    if (form.quantity_ml === "" || Number(form.quantity_ml) < 0)
      e.quantity_ml = "Quantity must be 0 or more.";
    setFormErrors(e);
    return Object.keys(e).length === 0;
  }

  async function handleSubmit(ev) {
    ev.preventDefault();
    if (!validate()) return;
    setSaving(true);
    const payload = {
      // Round to whole numbers — these are integer fields on the backend, so a
      // manually typed decimal (e.g. 2.5) would otherwise be rejected with 422.
      glasses: Math.round(Number(form.glasses)),
      quantity_ml: Math.round(Number(form.quantity_ml)),
      date: form.date,
    };
    try {
      if (editing) {
        await waterApi.update(editing.id, payload);
        toast.success("Water entry updated.");
      } else {
        await waterApi.create(payload);
        toast.success("Water entry added.");
      }
      setModalOpen(false);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not save water entry."));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    if (!deleteTarget) return;
    setDeleting(true);
    try {
      await waterApi.remove(deleteTarget.id);
      toast.success("Water entry deleted.");
      setDeleteTarget(null);
      fetchItems();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete entry."));
    } finally {
      setDeleting(false);
    }
  }

  function quickFill(glasses) {
    setForm((f) => ({ ...f, glasses, quantity_ml: glasses * 250 }));
  }

  return (
    <div className="mx-auto max-w-5xl">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">Water Tracker</h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            {visible.length} entries · {totalMl} ml total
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
            No water entries found.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="bg-slate-50 dark:bg-slate-900 text-xs uppercase tracking-wide text-slate-500 dark:text-slate-400">
                <tr>
                  <th className="px-4 py-3">Date</th>
                  <th className="px-4 py-3">Glasses</th>
                  <th className="px-4 py-3">Quantity</th>
                  <th className="px-4 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100 dark:divide-slate-700">
                {visible.map((w) => (
                  <tr key={w.id} className="hover:bg-slate-50 dark:hover:bg-slate-700/40">
                    <td className="px-4 py-3 font-medium text-slate-800 dark:text-slate-100">
                      {w.date}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      💧 {w.glasses}
                    </td>
                    <td className="px-4 py-3 text-slate-600 dark:text-slate-300">
                      {w.quantity_ml} ml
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
        title={editing ? "Edit Water Entry" : "Add Water Entry"}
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
            <Field label="Glasses" error={formErrors.glasses}>
              <TextInput
                type="number"
                min="0"
                value={form.glasses}
                error={formErrors.glasses}
                onChange={(e) => setForm({ ...form, glasses: e.target.value })}
              />
            </Field>
            <Field label="Quantity (ml)" error={formErrors.quantity_ml}>
              <TextInput
                type="number"
                min="0"
                value={form.quantity_ml}
                error={formErrors.quantity_ml}
                onChange={(e) =>
                  setForm({ ...form, quantity_ml: e.target.value })
                }
              />
            </Field>
          </div>

          <div className="flex flex-wrap gap-2">
            <span className="text-xs text-slate-400">Quick fill:</span>
            {[2, 4, 6, 8].map((g) => (
              <button
                key={g}
                type="button"
                onClick={() => quickFill(g)}
                className="rounded-full bg-brand-50 px-3 py-1 text-xs font-medium text-brand-700 hover:bg-brand-100"
              >
                {g} glasses
              </button>
            ))}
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
        title="Delete water entry"
        message={`Delete the entry for ${deleteTarget?.date}? This cannot be undone.`}
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
        loading={deleting}
      />
    </div>
  );
}
