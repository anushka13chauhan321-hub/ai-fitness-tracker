import api from "./axios";

export const metricsApi = {
  calculate: (data) =>
    api.post("/metrics/calculate", data).then((r) => r.data),
};
