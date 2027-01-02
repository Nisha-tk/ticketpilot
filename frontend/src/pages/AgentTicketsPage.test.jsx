import { render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, expect, test, vi } from "vitest";
import { getSummary, listAgentTickets } from "../api/tickets";
import AgentTicketsPage from "./AgentTicketsPage";

vi.mock("../api/tickets");

const ticket = { id: "1", title: "VPN down", description: "x", status: "resolved", solved_by_ai: true };

// Opens the page at one agent's address
const open = () => render(
  <MemoryRouter initialEntries={["/agents/a1"]}>
    <Routes><Route path="/agents/:id" element={<AgentTicketsPage token="abc" />} /></Routes>
  </MemoryRouter>,
);

beforeEach(() => {
  getSummary.mockResolvedValue({ data: { agents: [{ id: "a1", first_name: "Asha" }] } });
});

test("shows the agent's tickets and marks AI fixes", async () => {
  listAgentTickets.mockResolvedValue({ data: { items: [ticket], total: 1 } });
  open();
  expect(await screen.findByText("Tickets assigned to Asha")).toBeInTheDocument();
  expect(screen.getByText("Solved by AI")).toBeInTheDocument();
  expect(listAgentTickets).toHaveBeenCalledWith("abc", "a1");
});

test("says when there are none", async () => {
  listAgentTickets.mockResolvedValue({ data: { items: [], total: 0 } });
  open();
  expect(await screen.findByText("No tickets assigned.")).toBeInTheDocument();
});

test("says when the list is cut short", async () => {
  listAgentTickets.mockResolvedValue({ data: { items: [ticket], total: 150 } });
  open();
  expect(await screen.findByText("Showing the first 1 of 150.")).toBeInTheDocument();
});

test("shows the backend error", async () => {
  listAgentTickets.mockRejectedValue(new Error("Cannot reach the server"));
  open();
  expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach");
});
