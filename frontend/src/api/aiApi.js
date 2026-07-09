import api from "./axios";

export const aiApi = {
  workout: () => api.get("/ai/workout").then((r) => r.data),
  diet: () => api.get("/ai/diet").then((r) => r.data),
  tips: () => api.get("/ai/tips").then((r) => r.data),
  recommendations: () => api.get("/ai/recommendations").then((r) => r.data),
};
