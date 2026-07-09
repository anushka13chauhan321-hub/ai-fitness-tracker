// Builds a URL for a backend-served asset (e.g. uploaded avatars).
// Derives the API origin by stripping the "/api/vN" suffix from the base URL,
// so it works both in local dev (absolute) and behind nginx (same-origin).
const base =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";
const origin = base.replace(/\/api\/v\d+\/?$/, "");

export function assetUrl(path) {
  if (!path) return null;
  if (/^https?:\/\//.test(path)) return path;
  return `${origin}/${path.replace(/^\//, "")}`;
}
