import api from "./axios";

export const analyticsApi = {
  weekly: (params) => api.get("/analytics/weekly", { params }).then((r) => r.data),
  monthly: (params) => api.get("/analytics/monthly", { params }).then((r) => r.data),
  workouts: (params) => api.get("/analytics/workouts", { params }).then((r) => r.data),
  diet: (params) => api.get("/analytics/diet", { params }).then((r) => r.data),
  water: (params) => api.get("/analytics/water", { params }).then((r) => r.data),
  weightProgress: (params) =>
    api.get("/analytics/weight-progress", { params }).then((r) => r.data),
};
