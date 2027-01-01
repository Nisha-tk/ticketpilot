import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, expect, test, vi } from "vitest";
import { escalateTicket, getTicket, suggestFix } from "../api/tickets";
import TicketDetailPage from "./TicketDetailPage";

vi.mock("../api/tickets");

const ticket = { id: "1", title: "VPN down", description: "x", status: "open" };

// Opens the page at /tickets/1
function open() {
  render(
    <MemoryRouter initialEntries={["/tickets/1"]}>
      <Routes>
        <Route path="/tickets/:id" element={<TicketDetailPage token="abc" />} />
      </Routes>
    </MemoryRouter>,
  );
}

beforeEach(() => {
  vi.resetAllMocks();
  getTicket.mockResolvedValue({ data: ticket });
});

test("shows the AI suggestion", async () => {
  suggestFix.mockResolvedValue({ data: { suggestion: "Restart the VPN" } });
  open();
  fireEvent.click(await screen.findByRole("button", { name: "Ask AI" }));
  expect(await screen.findByText("Restart the VPN")).toBeInTheDocument();
});

test("sends an unsolved ticket to support", async () => {
  escalateTicket.mockResolvedValue({});
  open();
  fireEvent.click(await screen.findByRole("button", { name: "Not solved" }));
  expect(escalateTicket).toHaveBeenCalledWith("abc", "1");
});

test("offers no escalation once an agent has the ticket", async () => {
  getTicket.mockResolvedValue({ data: { ...ticket, status: "in_progress" } });
  open();
  await screen.findByText("VPN down");
  expect(screen.queryByRole("button", { name: "Not solved" })).not.toBeInTheDocument();
});
