import api from "./axios";

export const reportsApi = {
  async download(period, format) {
    const res = await api.get(`/reports/${period}`, {
      params: { format },
      responseType: "blob",
    });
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
