import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { resolveTicket } from "../api/tickets";
import ResolveForm from "./ResolveForm";

// Replace the real API calls with fakes
vi.mock("../api/tickets");

// Forget the calls made by earlier tests
beforeEach(() => vi.resetAllMocks());

// Shows the form, types a fix and returns the fake callbacks
function fill(text) {
  const calls = { onResolved: vi.fn(), onCancel: vi.fn(), onConflict: vi.fn() };
  render(<ResolveForm token="abc" ticketId="1" {...calls} />);
  fireEvent.change(screen.getByLabelText("Fix"), { target: { value: text } });
  return calls;
}

// Presses a button by its name
const press = (name) => fireEvent.click(screen.getByRole("button", { name }));

test("sends the trimmed fix once", async () => {
  resolveTicket.mockResolvedValue({});
  const { onResolved } = fill("  Restarted the VPN  ");
  press("Save");
  press("Saving...");
  await waitFor(() => expect(onResolved).toHaveBeenCalled());
  expect(resolveTicket).toHaveBeenCalledTimes(1);
  expect(resolveTicket).toHaveBeenCalledWith("abc", "1", "Restarted the VPN");
});

test.each(["", "   "])("sends nothing for %j", (text) => {
  fill(text);
  press("Save");
  expect(resolveTicket).not.toHaveBeenCalled();
});

test("cancel sends nothing", () => {
  const { onCancel } = fill("Restarted the VPN");
  press("Cancel");
  expect(onCancel).toHaveBeenCalled();
  expect(resolveTicket).not.toHaveBeenCalled();
});

test("shows an error and keeps the text", async () => {
  resolveTicket.mockRejectedValue(new Error("Cannot reach the server"));
  fill("Restarted the VPN");
  press("Save");
  expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach the server");
  expect(screen.getByLabelText("Fix")).toHaveValue("Restarted the VPN");
  expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
});

test("reports a ticket someone else already resolved", async () => {
  const conflict = Object.assign(new Error("Ticket is already finished"), { status: 409 });
  resolveTicket.mockRejectedValue(conflict);
  const { onConflict, onResolved } = fill("Restarted the VPN");
  press("Save");
  await waitFor(() => expect(onConflict).toHaveBeenCalledWith("Ticket is already finished"));
  expect(onResolved).not.toHaveBeenCalled();
});
