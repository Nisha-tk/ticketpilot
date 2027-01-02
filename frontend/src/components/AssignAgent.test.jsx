import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { reassignTicket } from "../api/tickets";
import { listUsers } from "../api/users";
import AssignAgent from "./AssignAgent";

vi.mock("../api/tickets");
vi.mock("../api/users");

const person = (id, first_name) => ({ id, first_name, email: `${id}@acme.test` });
const agents = [person("a1", "Asha"), person("a2", "Ben"), person("a3", "Chitra")];
// Asha has the ticket and Ben raised it
const ticket = { id: "t1", assigned_to_id: "a1", created_by_id: "a2" };

// Picks Chitra and presses Assign
async function assignChitra(props) {
  render(<AssignAgent token="abc" ticket={ticket} {...props} />);
  fireEvent.change(await screen.findByLabelText("New agent"), { target: { value: "a3" } });
  fireEvent.click(screen.getByRole("button", { name: "Assign" }));
}

beforeEach(() => {
  vi.resetAllMocks();
  listUsers.mockResolvedValue({ data: agents });
});

test("shows who has it and leaves out them and the creator", async () => {
  render(<AssignAgent token="abc" ticket={ticket} />);
  expect(await screen.findByText("Asha")).toBeInTheDocument();
  expect(screen.getAllByRole("option").map((o) => o.textContent))
    .toEqual(["Choose an agent", "Chitra (a3@acme.test)"]);
  expect(screen.getByRole("button", { name: "Assign" })).toBeDisabled();
});

test("says Nobody when it is not assigned", async () => {
  render(<AssignAgent token="abc" ticket={{ ...ticket, assigned_to_id: null }} />);
  expect(await screen.findByText("Nobody")).toBeInTheDocument();
});

test("says when no agent is left", async () => {
  listUsers.mockResolvedValue({ data: agents.slice(0, 2) });
  render(<AssignAgent token="abc" ticket={ticket} />);
  expect(await screen.findByText("No other agent can take this ticket.")).toBeInTheDocument();
});

test("says when the list is cut at 100", async () => {
  listUsers.mockResolvedValue({ data: Array.from({ length: 100 }, (_, i) => person(`x${i}`, "X")) });
  render(<AssignAgent token="abc" ticket={ticket} />);
  expect(await screen.findByText("Only the first 100 agents are listed.")).toBeInTheDocument();
});

test("assigns the picked agent", async () => {
  reassignTicket.mockResolvedValue({});
  const onAssigned = vi.fn();
  await assignChitra({ onAssigned });
  await waitFor(() => expect(onAssigned).toHaveBeenCalled());
  expect(reassignTicket).toHaveBeenCalledWith("abc", "t1", "a3");
});

test("shows an error from the server", async () => {
  reassignTicket.mockRejectedValue(new Error("Cannot reach the server"));
  await assignChitra();
  expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach");
});

test("passes a finished ticket to the page", async () => {
  const error = Object.assign(new Error("Ticket is already finished"), { status: 409 });
  reassignTicket.mockRejectedValue(error);
  const onConflict = vi.fn();
  await assignChitra({ onConflict });
  await waitFor(() => expect(onConflict).toHaveBeenCalledWith("Ticket is already finished"));
});
