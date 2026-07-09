import api from "./axios";

export const dashboardApi = {
  summary: (day) =>
    api.get("/dashboard/summary", { params: day ? { day } : {} }).then((r) => r.data),
};
