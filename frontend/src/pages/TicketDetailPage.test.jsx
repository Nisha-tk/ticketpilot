import { fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { beforeEach, expect, test, vi } from "vitest";
import {
  confirmFix, escalateTicket, getTicket, reassignTicket, resolveTicket, suggestFix,
} from "../api/tickets";
import { listUsers } from "../api/users";
import TicketDetailPage from "./TicketDetailPage";

vi.mock("../api/tickets");
vi.mock("../api/users");

const ticket = { id: "1", title: "VPN down", description: "x", status: "open" };

// Opens the page at /tickets/1 as the given person
function open(user = { id: "u1", role: "user" }) {
  render(
    <MemoryRouter initialEntries={["/tickets/1"]}>
      <Routes>
        <Route path="/tickets/:id" element={<TicketDetailPage token="abc" user={user} />} />
      </Routes>
    </MemoryRouter>,
  );
}

beforeEach(() => {
  vi.resetAllMocks();
  getTicket.mockResolvedValue({ data: ticket });
  listUsers.mockResolvedValue({ data: [{ id: "g1", first_name: "Asha", email: "asha@acme.test" }] });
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

const admin = { id: "a1", role: "admin" };
const agent = { id: "g1", role: "agent" };
const user = { id: "u1", role: "user" };

// Who gets the Resolve button, by person, status and assigned agent
test.each([
  ["admin, open", admin, "open", null, false],
  ["admin, escalated", admin, "escalated", null, false],
  ["admin, in progress", admin, "in_progress", "g1", false],
  ["assigned agent", agent, "in_progress", "g1", true],
  ["agent on a ticket not assigned to them", agent, "open", null, false],
  ["user", user, "in_progress", "g1", false],
  ["assigned agent, resolved", agent, "resolved", "g1", false],
  ["assigned agent, closed", agent, "closed", "g1", false],
])("Resolve button: %s", async (_, person, status, assignee, shown) => {
  getTicket.mockResolvedValue({ data: { ...ticket, status, assigned_to_id: assignee } });
  open(person);
  await screen.findByText("VPN down");
  expect(screen.queryByRole("button", { name: "Resolve" }) !== null).toBe(shown);
});

// Opens the fix box, types and saves
async function saveFix() {
  fireEvent.click(await screen.findByRole("button", { name: "Resolve" }));
  fireEvent.change(screen.getByLabelText("Fix"), { target: { value: "Restarted the VPN" } });
  fireEvent.click(screen.getByRole("button", { name: "Save" }));
}

const mine = { ...ticket, status: "in_progress", assigned_to_id: "g1" };
const done = { ...ticket, status: "resolved", resolution: "Restarted the VPN" };

test("shows the fix and removes the actions after saving", async () => {
  getTicket.mockResolvedValueOnce({ data: mine }).mockResolvedValue({ data: done });
  resolveTicket.mockResolvedValue({});
  open(agent);
  await saveFix();
  // Wait for the new status first: the typed text is also on screen until the box closes
  expect(await screen.findByText("Resolved")).toBeInTheDocument();
  expect(screen.getByText("Restarted the VPN")).toBeInTheDocument();
  expect(screen.queryByRole("button")).not.toBeInTheDocument();
});

test("reloads and explains when someone else resolved it first", async () => {
  getTicket.mockResolvedValueOnce({ data: mine }).mockResolvedValue({ data: done });
  resolveTicket.mockRejectedValue(
    Object.assign(new Error("Ticket is already finished"), { status: 409 }));
  open(agent);
  await saveFix();
  expect(await screen.findByRole("alert")).toHaveTextContent("already finished");
  expect(screen.getByText("Resolved")).toBeInTheDocument();
});

// Asks the AI; canConfirm is what the server answers
async function ask(canConfirm = true) {
  suggestFix.mockResolvedValue({
    data: { suggestion: "Restart the VPN", can_confirm: canConfirm },
  });
  open();
  fireEvent.click(await screen.findByRole("button", { name: "Ask AI" }));
  await screen.findByText("Restart the VPN");
}

const solvedButton = () => screen.queryByRole("button", { name: "This solved it" });
const confirmed = { ...ticket, status: "resolved", resolution: "Restart the VPN" };

test("offers no confirmation when the server does not allow it", async () => {
  await ask(false);
  expect(solvedButton()).not.toBeInTheDocument();
});

test("confirms the answer and shows it as the fix", async () => {
  confirmFix.mockResolvedValue({});
  await ask();
  getTicket.mockResolvedValue({ data: confirmed });
  fireEvent.click(solvedButton());
  expect(await screen.findByText("Resolved")).toBeInTheDocument();
  expect(confirmFix).toHaveBeenCalledWith("abc", "1");
  // Shown once, as the fix, and no buttons are left
  expect(screen.getAllByText("Restart the VPN")).toHaveLength(1);
  expect(screen.queryByRole("button")).not.toBeInTheDocument();
});

test("disables the button while saving", async () => {
  confirmFix.mockReturnValue(new Promise(() => {})); // never finishes
  await ask();
  fireEvent.click(solvedButton());
  expect(solvedButton()).toBeDisabled();
});

test("reloads and explains when the ticket was already finished", async () => {
  confirmFix.mockRejectedValue(
    Object.assign(new Error("Ticket is already finished"), { status: 409 }));
  await ask();
  getTicket.mockResolvedValue({ data: confirmed });
  fireEvent.click(solvedButton());
  expect(await screen.findByRole("alert")).toHaveTextContent("already finished");
  expect(screen.getByText("Resolved")).toBeInTheDocument();
  expect(solvedButton()).not.toBeInTheDocument();
});

test("shows another error and keeps the button", async () => {
  confirmFix.mockRejectedValue(new Error("Server is down"));
  await ask();
  fireEvent.click(solvedButton());
  expect(await screen.findByRole("alert")).toHaveTextContent("Server is down");
  expect(solvedButton()).toBeEnabled();
});

// Who gets the agent picker, by person and status
test.each([
  ["admin, open", admin, "open", true],
  ["admin, escalated", admin, "escalated", true],
  ["admin, in progress", admin, "in_progress", true],
  ["admin, resolved", admin, "resolved", false],
  ["admin, closed", admin, "closed", false],
  ["agent", agent, "in_progress", false],
  ["user", user, "open", false],
])("Agent picker: %s", async (_, person, status, shown) => {
  getTicket.mockResolvedValue({ data: { ...ticket, status } });
  open(person);
  await screen.findByText("VPN down");
  expect(screen.queryByText("Assigned to:") !== null).toBe(shown);
  expect(listUsers.mock.calls.length > 0).toBe(shown);
});

// Picks Asha and presses Assign
async function assignAsha() {
  open(admin);
  fireEvent.change(await screen.findByLabelText("New agent"), { target: { value: "g1" } });
  fireEvent.click(screen.getByRole("button", { name: "Assign" }));
}

test("shows the new agent and status after assigning", async () => {
  getTicket.mockResolvedValueOnce({ data: ticket }).mockResolvedValue({ data: mine });
  reassignTicket.mockResolvedValue({});
  await assignAsha();
  expect(await screen.findByText("In progress")).toBeInTheDocument();
  expect(screen.getByText("Asha")).toBeInTheDocument();
  expect(reassignTicket).toHaveBeenCalledWith("abc", "1", "g1");
});

test("reloads and explains when it was finished before assigning", async () => {
  getTicket.mockResolvedValueOnce({ data: ticket }).mockResolvedValue({ data: done });
  reassignTicket.mockRejectedValue(
    Object.assign(new Error("Ticket is already finished"), { status: 409 }));
  await assignAsha();
  expect(await screen.findByRole("alert")).toHaveTextContent("already finished");
  expect(screen.getByText("Resolved")).toBeInTheDocument();
  expect(screen.queryByLabelText("New agent")).not.toBeInTheDocument();
});
