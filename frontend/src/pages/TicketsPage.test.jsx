import { fireEvent, render, screen } from "@testing-library/react";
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

test("offers a new ticket even when the list is empty", async () => {
  listTickets.mockResolvedValue({ data: { items: [] } });
  const onNew = vi.fn();
  render(<TicketsPage token="abc" onNew={onNew} />);
  await screen.findByText("No tickets yet.");
  fireEvent.click(screen.getByRole("button", { name: "New ticket" }));
  expect(onNew).toHaveBeenCalled();
});

test("shows the backend error", async () => {
  listTickets.mockRejectedValue(new Error("You are not allowed to do this"));
  render(<TicketsPage token="abc" />);
  expect(await screen.findByRole("alert")).toHaveTextContent("not allowed");
});

test("an admin can switch to their own tickets", async () => {
  listTickets.mockImplementation(async (token, mine) => ({ data: { items: mine ? [] : [ticket] } }));
  render(<TicketsPage token="abc" showTabs />);
  await screen.findByText("VPN down");
  fireEvent.click(screen.getByRole("button", { name: "My tickets" }));
  expect(await screen.findByText("You have not raised any tickets.")).toBeInTheDocument();
  expect(listTickets).toHaveBeenLastCalledWith("abc", true);
  fireEvent.click(screen.getByRole("button", { name: "All tickets" }));
  expect(await screen.findByText("VPN down")).toBeInTheDocument();
});

test("shows no tabs unless asked", async () => {
  listTickets.mockResolvedValue({ data: { items: [] } });
  render(<TicketsPage token="abc" />);
  await screen.findByText("No tickets yet.");
  expect(screen.queryByRole("button", { name: "My tickets" })).not.toBeInTheDocument();
});
