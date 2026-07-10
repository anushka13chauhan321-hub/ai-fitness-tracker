import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { profileApi } from "../api/profileApi";
import { securityApi } from "../api/securityApi";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../lib/errors";
import { assetUrl } from "../lib/assetUrl";
import ConfirmDialog from "../components/ConfirmDialog";
import { Field, TextInput, Select, PrimaryButton, GhostButton } from "../components/ui";

const ACTIVITY = ["sedentary", "light", "moderate", "active", "very_active"];

export default function Profile() {
  const toast = useToast();
  const { logout } = useAuth();
  const navigate = useNavigate();
  const fileRef = useRef(null);

  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [form, setForm] = useState(null);
  const [savingProfile, setSavingProfile] = useState(false);

  const [pwd, setPwd] = useState({ current_password: "", new_password: "" });
  const [savingPwd, setSavingPwd] = useState(false);

  const [confirmDelete, setConfirmDelete] = useState(false);
  const [deleting, setDeleting] = useState(false);

  async function load() {
    setLoading(true);
    setLoadError(false);
    try {
      const p = await profileApi.get();
      setProfile(p);
      setForm({
        full_name: p.full_name || "",
        bio: p.bio || "",
        height_cm: p.height_cm ?? "",
        age: p.age ?? "",
        gender: p.gender || "",
        activity_level: p.activity_level || "",
      });
    } catch (err) {
      setLoadError(true);
      toast.error(getErrorMessage(err, "Failed to load profile."));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function saveProfile(e) {
    e.preventDefault();
    setSavingProfile(true);
    try {
      const payload = {
        full_name: form.full_name,
        bio: form.bio || null,
        height_cm: form.height_cm === "" ? null : Number(form.height_cm),
        age: form.age === "" ? null : Number(form.age),
        gender: form.gender || null,
        activity_level: form.activity_level || null,
      };
      const updated = await profileApi.update(payload);
      setProfile(updated);
      toast.success("Profile updated.");
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not update profile."));
    } finally {
      setSavingProfile(false);
    }
  }

  async function changePassword(e) {
    e.preventDefault();
    setSavingPwd(true);
    try {
      await profileApi.changePassword(pwd);
      toast.success("Password changed.");
      setPwd({ current_password: "", new_password: "" });
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not change password."));
    } finally {
      setSavingPwd(false);
    }
  }

  async function uploadPicture(e) {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const updated = await profileApi.uploadPicture(file);
      setProfile(updated);
      toast.success("Picture uploaded.");
    } catch (err) {
      toast.error(getErrorMessage(err, "Upload failed."));
    }
  }

  async function verifyEmail() {
    try {
      const { token } = await securityApi.requestVerification();
      await securityApi.verifyEmail(token);
      toast.success("Email verified.");
      load();
    } catch (err) {
      toast.error(getErrorMessage(err, "Verification failed."));
    }
  }

  async function handleDelete() {
    setDeleting(true);
    try {
      await profileApi.deleteAccount();
      toast.success("Account deleted.");
      logout();
      navigate("/login", { replace: true });
    } catch (err) {
      toast.error(getErrorMessage(err, "Could not delete account."));
      setDeleting(false);
    }
  }

  if (loadError && !form) {
    return (
      <div className="mx-auto max-w-3xl">
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center dark:border-slate-700 dark:bg-slate-800">
          <p className="text-4xl">⚠️</p>
          <h2 className="mt-3 text-xl font-bold text-slate-800 dark:text-slate-100">
            Couldn't load your profile
          </h2>
          <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
            Please try again.
          </p>
          <div className="mt-5">
            <PrimaryButton onClick={load}>Retry</PrimaryButton>
          </div>
        </div>
      </div>
    );
  }

  if (loading || !form) {
    return (
      <div className="mx-auto max-w-3xl">
        <div className="h-96 animate-pulse rounded-2xl border border-slate-200 bg-slate-100 dark:border-slate-700 dark:bg-slate-800" />
      </div>
    );
  }

  const initial = profile.full_name?.charAt(0)?.toUpperCase() || "?";

  return (
    <div className="mx-auto max-w-3xl space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center gap-4 rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800">
        <div className="flex h-16 w-16 items-center justify-center overflow-hidden rounded-full bg-brand-100 text-2xl font-bold text-brand-700 dark:bg-brand-500/20 dark:text-brand-200">
          {profile.profile_picture ? (
            <img
              src={assetUrl(profile.profile_picture)}
              alt={`${profile.full_name}'s avatar`}
              className="h-full w-full object-cover"
            />
          ) : (
            initial
          )}
        </div>
        <div className="flex-1">
          <p className="text-lg font-semibold text-slate-800 dark:text-slate-100">
            {profile.full_name}
          </p>
          <p className="text-sm text-slate-500 dark:text-slate-400">{profile.email}</p>
          <div className="mt-1 flex gap-2">
            {profile.is_admin && (
              <span className="rounded-full bg-violet-100 px-2 py-0.5 text-xs font-medium text-violet-700 dark:bg-violet-500/20 dark:text-violet-300">
                Admin
              </span>
            )}
            <span
              className={`rounded-full px-2 py-0.5 text-xs font-medium ${
                profile.is_verified
                  ? "bg-emerald-100 text-emerald-700 dark:bg-emerald-500/20 dark:text-emerald-300"
                  : "bg-amber-100 text-amber-700 dark:bg-amber-500/20 dark:text-amber-300"
              }`}
            >
              {profile.is_verified ? "Verified" : "Unverified"}
            </span>
          </div>
        </div>
        <div className="flex flex-col gap-2">
          <input
            ref={fileRef}
            type="file"
            accept="image/*"
            onChange={uploadPicture}
            className="hidden"
          />
          <GhostButton onClick={() => fileRef.current?.click()}>
            Upload photo
          </GhostButton>
          {!profile.is_verified && (
            <GhostButton onClick={verifyEmail}>Verify email</GhostButton>
          )}
        </div>
      </div>

      {/* Edit profile */}
      <form
        onSubmit={saveProfile}
        className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800"
      >
        <h3 className="mb-4 font-semibold text-slate-800 dark:text-slate-100">
          Edit Profile
        </h3>
        <div className="grid grid-cols-2 gap-4">
          <Field label="Full name">
            <TextInput
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            />
          </Field>
          <Field label="Height (cm)">
            <TextInput
              type="number"
              value={form.height_cm}
              onChange={(e) => setForm({ ...form, height_cm: e.target.value })}
            />
          </Field>
          <Field label="Age">
            <TextInput
              type="number"
              value={form.age}
              onChange={(e) => setForm({ ...form, age: e.target.value })}
            />
          </Field>
          <Field label="Gender">
            <Select
              value={form.gender}
              onChange={(e) => setForm({ ...form, gender: e.target.value })}
            >
              <option value="">—</option>
              <option value="male">Male</option>
              <option value="female">Female</option>
            </Select>
          </Field>
          <Field label="Activity level">
            <Select
              value={form.activity_level}
              onChange={(e) => setForm({ ...form, activity_level: e.target.value })}
            >
              <option value="">—</option>
              {ACTIVITY.map((a) => (
                <option key={a} value={a}>
                  {a.replace("_", " ")}
                </option>
              ))}
            </Select>
          </Field>
        </div>
        <div className="mt-4">
          <Field label="Bio">
            <TextInput
              value={form.bio}
              maxLength={1000}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
            />
          </Field>
        </div>
        <div className="mt-4 flex justify-end">
          <PrimaryButton type="submit" disabled={savingProfile}>
            {savingProfile ? "Saving…" : "Save changes"}
          </PrimaryButton>
        </div>
      </form>

      {/* Change password */}
      <form
        onSubmit={changePassword}
        className="rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-700 dark:bg-slate-800"
      >
        <h3 className="mb-4 font-semibold text-slate-800 dark:text-slate-100">
          Change Password
        </h3>
        <div className="grid grid-cols-2 gap-4">
          <Field label="Current password">
            <TextInput
              type="password"
              value={pwd.current_password}
              onChange={(e) => setPwd({ ...pwd, current_password: e.target.value })}
            />
          </Field>
          <Field label="New password (min 8 chars)">
            <TextInput
              type="password"
              value={pwd.new_password}
              onChange={(e) => setPwd({ ...pwd, new_password: e.target.value })}
            />
          </Field>
        </div>
        <div className="mt-4 flex justify-end">
          <PrimaryButton
            type="submit"
            disabled={savingPwd || pwd.new_password.length < 8}
          >
            {savingPwd ? "Updating…" : "Update password"}
          </PrimaryButton>
        </div>
      </form>

      {/* Danger zone */}
      <div className="rounded-2xl border border-red-200 bg-red-50 p-5 dark:border-red-500/30 dark:bg-red-500/10">
        <h3 className="mb-1 font-semibold text-red-700 dark:text-red-400">
          Danger Zone
        </h3>
        <p className="mb-3 text-sm text-red-600 dark:text-red-300">
          Deleting your account is permanent and removes all your data.
        </p>
        <button
          onClick={() => setConfirmDelete(true)}
          className="rounded-lg bg-red-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-red-700"
        >
          Delete account
        </button>
      </div>

      <ConfirmDialog
        open={confirmDelete}
        title="Delete account"
        message="This permanently deletes your account and all data. Continue?"
        onConfirm={handleDelete}
        onCancel={() => setConfirmDelete(false)}
        loading={deleting}
      />
    </div>
  );
}
