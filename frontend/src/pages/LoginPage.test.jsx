import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { login } from "../api/auth";
import LoginPage from "./LoginPage";

// Replace the real API calls with fakes
vi.mock("../api/auth");

// Types into the form and presses the button
function submit() {
  fireEvent.change(screen.getByLabelText("Email"), { target: { value: "a@b.com" } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: "secret123" } });
  fireEvent.click(screen.getByRole("button"));
}

test("passes the token on success", async () => {
  login.mockResolvedValue({ data: { access_token: "abc" } });
  const onLogin = vi.fn();
  render(<LoginPage onLogin={onLogin} />);
  submit();
  await waitFor(() => expect(onLogin).toHaveBeenCalledWith("abc"));
});

test("shows the error message", async () => {
  login.mockRejectedValue(new Error("Wrong email or password"));
  render(<LoginPage onLogin={() => {}} />);
  submit();
  expect(await screen.findByRole("alert")).toHaveTextContent("Wrong email or password");
});