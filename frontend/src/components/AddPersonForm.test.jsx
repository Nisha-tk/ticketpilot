import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { createUser } from "../api/users";
import AddPersonForm from "./AddPersonForm";

vi.mock("../api/users");

const box = (name) => screen.getByLabelText(name);

// Types a value into the box with this label
const type = (name, value) => fireEvent.change(box(name), { target: { value } });

// Fills in a new agent and presses Add
function fillAndSend() {
  type("First name", " Asha ");
  type("Email", "asha@acme.test");
  type("Password", "test-password-123");
  type("Role", "agent");
  fireEvent.click(screen.getByRole("button", { name: "Add" }));
}

beforeEach(() => vi.resetAllMocks());

test("sends the person, then clears the form and reports it", async () => {
  createUser.mockResolvedValue({});
  const onAdded = vi.fn();
  render(<AddPersonForm token="abc" onAdded={onAdded} />);
  fillAndSend();
  await waitFor(() => expect(onAdded).toHaveBeenCalled());
  expect(createUser).toHaveBeenCalledWith("abc", {
    first_name: "Asha", email: "asha@acme.test", password: "test-password-123", role: "agent",
  });
  expect(box("Email")).toHaveValue("");
  expect(box("Password")).toHaveValue("");
});

test("turns the button off while saving", () => {
  createUser.mockReturnValue(new Promise(() => {})); // never answers
  render(<AddPersonForm token="abc" />);
  fillAndSend();
  expect(screen.getByRole("button", { name: "Saving..." })).toBeDisabled();
});

test("shows the error and keeps what was typed", async () => {
  createUser.mockRejectedValue(new Error("A user with this email already exists"));
  const onAdded = vi.fn();
  render(<AddPersonForm token="abc" onAdded={onAdded} />);
  fillAndSend();
  expect(await screen.findByRole("alert")).toHaveTextContent("already exists");
  expect(box("Email")).toHaveValue("asha@acme.test");
  expect(screen.getByRole("button", { name: "Add" })).toBeEnabled();
  expect(onAdded).not.toHaveBeenCalled();
});

test("does not send a name of only spaces", () => {
  render(<AddPersonForm token="abc" />);
  type("First name", "   ");
  type("Email", "asha@acme.test");
  type("Password", "test-password-123");
  fireEvent.click(screen.getByRole("button", { name: "Add" }));
  expect(screen.getByRole("alert")).toHaveTextContent("first name");
  expect(createUser).not.toHaveBeenCalled();
});

test("asks the browser for at least 8 characters of password", () => {
  render(<AddPersonForm token="abc" />);
  expect(box("Password")).toHaveAttribute("minlength", "8");
});
