/**
 * Turn an Axios/FastAPI error into a human-readable string.
 * FastAPI validation errors come back as { detail: [{loc, msg}, ...] }.
 */
export function getErrorMessage(err, fallback = "Something went wrong.") {
  const detail = err?.response?.data?.detail;
  if (!detail) return err?.message || fallback;
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail
      .map((d) => {
        const field = Array.isArray(d.loc) ? d.loc[d.loc.length - 1] : "";
        return field ? `${field}: ${d.msg}` : d.msg;
      })
      .join(", ");
  }
  return fallback;
}
