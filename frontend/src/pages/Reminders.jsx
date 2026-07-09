import { useCallback, useEffect, useState } from "react";
import { reminderApi } from "../api/reminderApi";
import { useToast } from "../context/ToastContext";
import { getErrorMessage } from "../lib/errors";
import Modal from "../components/Modal";
import ConfirmDialog from "../components/ConfirmDialog";
import { Field, TextInput, Select, PrimaryButton, GhostButton } from "../components/ui";

const TYPES = ["workout", "water", "meal", "weight", "goal"];
const TYPE_ICON = { workout: "🏋", water: "💧", meal: "🍽", weight: "⚖", goal: "🎯" };

const SETTING_LABELS = {
  workout_enabled: "Workout reminders",
  water_enabled: "Water reminders",
  meal_enabled: "Meal reminders",
  weight_enabled: "Weight update reminders",
  goal_enabled: "Goal reminders",
  email_enabled: "Email notifications",
};

const emptyForm = { type: "water", time: "09:00", frequency: "daily", message: "", enabled: true };

function Toggle({ checked, onChange }) {
  return (
    <button
      onClick={onChange}
      className={`relative h-6 w-11 rounded-full transition ${
        checked ? "bg-brand-600" : "bg-slate-300 dark:bg-slate-600"
      }`}
    >
      <span
        className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition ${
          checked ? "left-[22px]" : "left-0.5"
        }`}
      />
    </button>
  );
}

export default function Reminders() {
  const toast = useToast();
  const [items, setItems] = useState([]);
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyForm);
  const [saving, setSaving] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [deleting, setDeleting] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [list, s] = await Promise.all([
        reminderApi.list(),
        reminderApi.getSettings(),
      ]);
      setItems(list);
      setSettings(s);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load reminders."));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  function openAdd() {
    setEditing(null);
    setForm(emptyForm);
    setModalOpen(true);
  }
  function openEdit(r) {
    setEditing(r);
    setForm({
      type: r.type,
      time: r.time,
      frequency: r.frequency,
      message: r.message || "",
      enabled: r.enabled,
    });
    setModalOpen(true);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSaving(true);
    try {
      const payload = { ...form, message: form.message || null };
      if (editing) {
        await reminderApi.update(editing.id, payload);
        toast.success("Reminder updated.");
      } else {
        await reminderApi.create(payload);
        toast.success("Reminder created.");
      }
      setModalOpen(false);
      load();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not save reminder."));
    } finally {
      setSaving(false);
    }
  }

  async function handleDelete() {
    setDeleting(true);
    try {
      await reminderApi.remove(deleteTarget.id);
      toast.success("Reminder deleted.");
      setDeleteTarget(null);
      load();
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete."));
    } finally {
      setDeleting(false);
    }
  }

  async function toggleReminder(r) {
    try {
      await reminderApi.update(r.id, { enabled: !r.enabled });
      setItems((prev) =>
        prev.map((x) => (x.id === r.id ? { ...x, enabled: !x.enabled } : x))
      );
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not update."));
    }
  }

  async function toggleSetting(key) {
    const next = { ...settings, [key]: !settings[key] };
    setSettings(next);
    try {
      await reminderApi.updateSettings({ [key]: next[key] });
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not update settings."));
      setSettings(settings);
    }
  }

  return (
    <div className="mx-auto max-w-4xl animate-fade-in">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-bold text-slate-800 dark:text-slate-100">
            Reminders
          </h2>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Stay on track with scheduled nudges.
          </p>
        </div>
        <PrimaryButton onClick={openAdd}>+ New Reminder</PrimaryButton>
      </div>

      {loading ? (
        <div className="space-y-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <div
              key={i}
              className="h-16 animate-pulse rounded-xl border border-slate-200 bg-slate-100 dark:border-slate-700 dark:bg-slate-800"
            />
          ))}
        </div>
      ) : error ? (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-600 dark:border-red-500/30 dark:bg-red-500/10 dark:text-red-400">
          {error}
        </div>
      ) : (
        <>
          <div className="mb-8 space-y-3">
            {items.length === 0 ? (
              <div className="rounded-xl border border-dashed border-slate-300 p-8 text-center text-sm text-slate-400 dark:border-slate-600">
                No reminders yet.
              </div>
            ) : (
              items.map((r) => (
                <div
                  key={r.id}
                  className="flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-800"
                >
                  <span className="text-2xl">{TYPE_ICON[r.type]}</span>
                  <div className="flex-1">
                    <p className="font-medium capitalize text-slate-800 dark:text-slate-100">
                      {r.type}{" "}
                      <span className="text-sm font-normal text-slate-400">
                        · {r.time} · {r.frequency}
                      </span>
                    </p>
                    {r.message && (
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        {r.message}
                      </p>
                    )}
                  </div>
                  <Toggle checked={r.enabled} onChange={() => toggleReminder(r)} />
                  <button
                    onClick={() => openEdit(r)}
                    className="text-sm text-brand-600 hover:underline"
                  >
                    Edit
                  </button>
                  <button
                    onClick={() => setDeleteTarget(r)}
                    className="text-sm text-red-600 hover:underline"
                  >
                    Delete
                  </button>
                </div>
              ))
            )}
          </div>

          {settings && (
            <div className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
              <h3 className="mb-4 font-semibold text-slate-800 dark:text-slate-100">
                Notification Settings
              </h3>
              <div className="space-y-3">
                {Object.keys(SETTING_LABELS).map((key) => (
                  <div key={key} className="flex items-center justify-between">
                    <span className="text-sm text-slate-600 dark:text-slate-300">
                      {SETTING_LABELS[key]}
                    </span>
                    <Toggle checked={settings[key]} onChange={() => toggleSetting(key)} />
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}

      <Modal
        open={modalOpen}
        title={editing ? "Edit Reminder" : "New Reminder"}
        onClose={() => setModalOpen(false)}
      >
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <Field label="Type">
              <Select
                value={form.type}
                onChange={(e) => setForm({ ...form, type: e.target.value })}
              >
                {TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t[0].toUpperCase() + t.slice(1)}
                  </option>
                ))}
              </Select>
            </Field>
            <Field label="Time">
              <TextInput
                type="time"
                value={form.time}
                onChange={(e) => setForm({ ...form, time: e.target.value })}
              />
            </Field>
          </div>
          <Field label="Frequency">
            <Select
              value={form.frequency}
              onChange={(e) => setForm({ ...form, frequency: e.target.value })}
            >
              <option value="daily">Daily</option>
              <option value="weekly">Weekly</option>
            </Select>
          </Field>
          <Field label="Message (optional)">
            <TextInput
              value={form.message}
              maxLength={255}
              onChange={(e) => setForm({ ...form, message: e.target.value })}
              placeholder="Time to drink water!"
            />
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
        title="Delete reminder"
        message="Delete this reminder?"
        onConfirm={handleDelete}
        onCancel={() => setDeleteTarget(null)}
        loading={deleting}
      />
    </div>
  );
}
