import api from "./axios";

export const overviewApi = {
  overview: (day) =>
    api
      .get("/dashboard/overview", { params: day ? { day } : {} })
      .then((r) => r.data),
};
