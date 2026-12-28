import { request } from "./client";

// Visible tickets
export const listTickets = (token) => request("/tickets", { token });

// One ticket
export const getTicket = (token, id) => request(`/tickets/${id}`, { token });

// AI suggestion
export const suggestFix = (token, id) =>
  request(`/tickets/${id}/suggest`, { method: "POST", token });

// "Not solved": send to support
export const escalateTicket = (token, id) =>
  request(`/tickets/${id}/escalate`, { method: "POST", token });