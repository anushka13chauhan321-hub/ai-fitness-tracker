import api from "./axios";

export const waterApi = {
  list: (params) => api.get("/water", { params }).then((r) => r.data),
  create: (data) => api.post("/water", data).then((r) => r.data),
  update: (id, data) => api.put(`/water/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/water/${id}`),
};
