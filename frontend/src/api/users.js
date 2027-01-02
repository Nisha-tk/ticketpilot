import { PAGE_MAX } from "../constants";
import { request } from "./client";

// The organisation's people of one role, "agent" or "user" (admin only)
export const listUsers = (token, role) =>
  request(`/users?role=${role}&limit=${PAGE_MAX}`, { token });

// New person; person is { email, first_name, password, role }
export const createUser = (token, person) =>
  request("/users", { method: "POST", token, body: person });
