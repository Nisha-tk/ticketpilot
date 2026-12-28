import { fireEvent, render, screen } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { getMe, logout } from "./api/auth";
import { listTickets } from "./api/tickets";
import App from "./App";

vi.mock("./api/auth");
vi.mock("./api/tickets");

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

test("logs out", async () => {
  render(<App />);
  fireEvent.click(await screen.findByRole("button", { name: "Log out" }));
  expect(await screen.findByRole("button", { name: "Admit me" })).toBeInTheDocument();
  expect(localStorage.getItem("token")).toBeNull();
});