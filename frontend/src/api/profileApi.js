import api from "./axios";

export const profileApi = {
  get: () => api.get("/profile").then((r) => r.data),
  update: (data) => api.put("/profile", data).then((r) => r.data),
  changePassword: (data) =>
    api.post("/profile/change-password", data).then((r) => r.data),
  uploadPicture: (file) => {
    const form = new FormData();
    form.append("file", file);
    return api
      .post("/profile/picture", form, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data);
  },
  deleteAccount: () => api.delete("/profile"),
};
