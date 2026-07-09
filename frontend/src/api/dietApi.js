import api from "./axios";

export const dietApi = {
  list: (params) => api.get("/diets", { params }).then((r) => r.data),
  create: (data) => api.post("/diets", data).then((r) => r.data),
  update: (id, data) => api.put(`/diets/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/diets/${id}`),
};
