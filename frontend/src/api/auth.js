import { request } from "./client";

// Log in with email and password
export const login = (email, password) =>
  request("/auth/login", { method: "POST", body: { email, password } });

// Who is logged in
export const getMe = (token) => request("/auth/me", { token });

// Log out
export const logout = (token) => request("/auth/logout", { method: "POST", token });