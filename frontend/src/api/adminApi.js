import api from "./axios";

export const adminApi = {
  claim: () => api.post("/admin/claim").then((r) => r.data),
  stats: () => api.get("/admin/stats").then((r) => r.data),
  users: (params) => api.get("/admin/users", { params }).then((r) => r.data),
  deactivate: (id) =>
    api.patch(`/admin/users/${id}/deactivate`).then((r) => r.data),
  activate: (id) => api.patch(`/admin/users/${id}/activate`).then((r) => r.data),
  remove: (id) => api.delete(`/admin/users/${id}`),
  auditLogs: () => api.get("/admin/audit-logs").then((r) => r.data),
};
