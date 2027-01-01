import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { createTicket } from "../api/tickets";
import NewTicketPage from "./NewTicketPage";

// Replace the real API calls with fakes
vi.mock("../api/tickets");

// Forget the calls made by earlier tests
beforeEach(() => vi.resetAllMocks());

// Shows the page and types into both boxes
function fill(title, description, props = {}) {
  render(<NewTicketPage token="abc" onCreated={() => {}} onCancel={() => {}} {...props} />);
  fireEvent.change(screen.getByLabelText("Title"), { target: { value: title } });
  fireEvent.change(screen.getByLabelText("Description"), { target: { value: description } });
}

// Presses Submit
const submit = () => fireEvent.click(screen.getByRole("button", { name: "Submit" }));

test("sends the trimmed text and passes on the new id", async () => {
  createTicket.mockResolvedValue({ data: { id: "42" } });
  const onCreated = vi.fn();
  fill("  VPN down ", " No connection since morning  ", { onCreated });
  submit();
  await waitFor(() => expect(onCreated).toHaveBeenCalledWith("42"));
  expect(createTicket).toHaveBeenCalledWith("abc", {
    title: "VPN down", description: "No connection since morning",
  });
});

test("sends one ticket for a double click", () => {
  createTicket.mockReturnValue(new Promise(() => {})); // never finishes
  fill("VPN down", "No connection");
  submit();
  fireEvent.click(screen.getByRole("button", { name: "Saving..." }));
  expect(createTicket).toHaveBeenCalledTimes(1);
  expect(screen.getByRole("button", { name: "Cancel" })).toBeDisabled();
});

test.each([
  ["   ", "No connection"],
  ["VPN down", "   "],
  ["", ""],
])("sends nothing for title %j and description %j", (title, description) => {
  fill(title, description);
  submit();
  expect(createTicket).not.toHaveBeenCalled();
});

test("shows the backend error and keeps the text", async () => {
  createTicket.mockRejectedValue(new Error("Cannot reach the server"));
  fill("VPN down", "No connection");
  submit();
  expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach the server");
  expect(screen.getByLabelText("Title")).toHaveValue("VPN down");
  expect(screen.getByLabelText("Description")).toHaveValue("No connection");
  expect(screen.getByRole("button", { name: "Submit" })).toBeEnabled();
});

test("cancel leaves without saving", () => {
  const onCancel = vi.fn();
  fill("VPN down", "No connection", { onCancel });
  fireEvent.click(screen.getByRole("button", { name: "Cancel" }));
  expect(onCancel).toHaveBeenCalled();
  expect(createTicket).not.toHaveBeenCalled();
});
