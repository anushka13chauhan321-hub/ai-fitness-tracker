import api from "./axios";

export const reminderApi = {
  list: () => api.get("/reminders").then((r) => r.data),
  create: (data) => api.post("/reminders", data).then((r) => r.data),
  update: (id, data) => api.put(`/reminders/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/reminders/${id}`),
  getSettings: () => api.get("/reminders/settings/me").then((r) => r.data),
  updateSettings: (data) =>
    api.put("/reminders/settings/me", data).then((r) => r.data),
};
