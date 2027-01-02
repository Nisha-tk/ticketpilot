import { request } from "./client";

// Visible tickets; mine keeps only the ones the caller raised
export const listTickets = (token, mine = false) =>
  request(mine ? "/tickets?mine=true" : "/tickets", { token });

// One ticket
export const getTicket = (token, id) => request(`/tickets/${id}`, { token });

// New ticket; ticket is { title, description }
export const createTicket = (token, ticket) =>
  request("/tickets", { method: "POST", token, body: ticket });

// Record the fix and finish the ticket
export const resolveTicket = (token, id, resolution) =>
  request(`/tickets/${id}/resolve`, { method: "PATCH", token, body: { resolution } });

// AI suggestion
export const suggestFix = (token, id) =>
  request(`/tickets/${id}/suggest`, { method: "POST", token });

// "This solved it": the server uses the answer it saved, so nothing is sent
export const confirmFix = (token, id) =>
  request(`/tickets/${id}/confirm-fix`, { method: "POST", token });

// "Not solved": send to support
export const escalateTicket = (token, id) =>
  request(`/tickets/${id}/escalate`, { method: "POST", token });