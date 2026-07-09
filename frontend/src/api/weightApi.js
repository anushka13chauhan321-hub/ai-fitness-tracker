import api from "./axios";

export const weightApi = {
  list: (params) => api.get("/weights", { params }).then((r) => r.data),
  create: (data) => api.post("/weights", data).then((r) => r.data),
  update: (id, data) => api.put(`/weights/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/weights/${id}`),
};
