import api from "./axios";

export const workoutApi = {
  list: (params) => api.get("/workouts", { params }).then((r) => r.data),
  create: (data) => api.post("/workouts", data).then((r) => r.data),
  update: (id, data) => api.put(`/workouts/${id}`, data).then((r) => r.data),
  remove: (id) => api.delete(`/workouts/${id}`),
};
