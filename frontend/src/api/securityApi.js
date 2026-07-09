import api from "./axios";

export const securityApi = {
  requestVerification: () =>
    api.post("/auth/request-verification").then((r) => r.data),
  verifyEmail: (token) =>
    api.post("/auth/verify-email", { token }).then((r) => r.data),
  forgotPassword: (email) =>
    api.post("/auth/forgot-password", { email }).then((r) => r.data),
  resetPassword: (token, new_password) =>
    api.post("/auth/reset-password", { token, new_password }).then((r) => r.data),
};
