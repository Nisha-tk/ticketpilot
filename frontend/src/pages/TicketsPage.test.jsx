import { render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { listTickets } from "../api/tickets";
import TicketsPage from "./TicketsPage";

vi.mock("../api/tickets");

const ticket = { id: "1", external_id: "INC-1", title: "VPN down", description: "x", status: "open" };

test("shows the tickets", async () => {
  listTickets.mockResolvedValue({ data: { items: [ticket] } });
  render(<TicketsPage token="abc" />);
  expect(await screen.findByText("VPN down")).toBeInTheDocument();
});

test("says when there are none", async () => {
  listTickets.mockResolvedValue({ data: { items: [] } });
  render(<TicketsPage token="abc" />);
  expect(await screen.findByText("No tickets yet.")).toBeInTheDocument();
});

test("shows the backend error", async () => {
  listTickets.mockRejectedValue(new Error("You are not allowed to do this"));
  render(<TicketsPage token="abc" />);
  expect(await screen.findByRole("alert")).toHaveTextContent("not allowed");
});