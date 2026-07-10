import api from "./axios";

export const reportsApi = {
  async download(period, format) {
    let res;
    try {
      res = await api.get(`/reports/${period}`, {
        params: { format },
        responseType: "blob",
      });
    } catch (err) {
      // Error responses also arrive as Blobs (because responseType is "blob"),
      // so getErrorMessage can't read `.detail`. Parse the blob back into JSON
      // and replace it, so the caller shows the real reason, not a generic one.
      const data = err?.response?.data;
      if (data instanceof Blob) {
        try {
          err.response.data = JSON.parse(await data.text());
        } catch {
          // not JSON — leave the original error as-is
        }
      }
      throw err;
    }
    const disposition = res.headers["content-disposition"] || "";
    const match = disposition.match(/filename="?([^"]+)"?/);
    const ext = format === "excel" ? "xlsx" : format;
    const filename = match ? match[1] : `fitness_report_${period}.${ext}`;
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  },
};
