import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { getMe, logout } from "./api/auth";
import { getSummary, listTickets } from "./api/tickets";
import { listUsers } from "./api/users";
import App from "./App";

vi.mock("./api/auth");
vi.mock("./api/tickets");
vi.mock("./api/users");

beforeEach(() => {
  localStorage.setItem("token", "abc");
  getMe.mockResolvedValue({ data: { first_name: "Nisha", role: "admin" } });
  logout.mockResolvedValue({});
  listTickets.mockResolvedValue({ data: { items: [] } });
});

test("remembers the user after a refresh", async () => {
  render(<App />);
  expect(await screen.findByText("Welcome, Nisha")).toBeInTheDocument();
});

test.each(["admin", "agent", "user"])("%s can open the new ticket form", async (role) => {
  window.history.pushState({}, "", "/");
  getMe.mockResolvedValue({ data: { first_name: "Nisha", role } });
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "New ticket" }));
  expect(screen.getByRole("heading", { name: "New ticket" })).toBeInTheDocument();
});

test("logs out", async () => {
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "Log out" }));
  expect(await screen.findByRole("button", { name: "Admit me" })).toBeInTheDocument();
  expect(localStorage.getItem("token")).toBeNull();
});

test("an admin can open the dashboard", async () => {
  window.history.pushState({}, "", "/");
  getSummary.mockResolvedValue({ data: { total: 0, solved_by_ai: 0, by_status: {}, agents: [] } });
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "Dashboard" }));
  expect(await screen.findByText("No agents yet.")).toBeInTheDocument();
});

test.each(["agent", "user"])("%s gets no admin links or pages", async (role) => {
  window.history.pushState({}, "", "/dashboard");
  getMe.mockResolvedValue({ data: { first_name: "Nisha", role } });
  getSummary.mockClear();
  render(<App />);
  expect(await screen.findByRole("button", { name: "New ticket" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "Dashboard" })).not.toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "People" })).not.toBeInTheDocument();
  expect(getSummary).not.toHaveBeenCalled();
});

test("an admin can open the people page", async () => {
  window.history.pushState({}, "", "/");
  listUsers.mockResolvedValue({ data: [] });
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "People" }));
  expect(await screen.findByText("No agents yet.")).toBeInTheDocument();
});

test.each(["agent", "user"])("%s gets no people page from its address", async (role) => {
  window.history.pushState({}, "", "/people");
  getMe.mockResolvedValue({ data: { first_name: "Nisha", role } });
  listUsers.mockClear();
  render(<App />);
  expect(await screen.findByRole("button", { name: "New ticket" })).toBeInTheDocument();
  expect(listUsers).not.toHaveBeenCalled();
});
