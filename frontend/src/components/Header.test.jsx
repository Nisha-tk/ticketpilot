import { fireEvent, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import Header from "./Header";

const user = { first_name: "Nisha", role: "admin" };

test("shows who is logged in", () => {
  render(<Header user={user} onLogout={() => {}} />);
  expect(screen.getByText("Welcome, Nisha")).toBeInTheDocument();
  expect(screen.getByText("admin")).toBeInTheDocument();
});

test("calls log out", () => {
  const onLogout = vi.fn();
  render(<Header user={user} onLogout={onLogout} />);
  fireEvent.click(screen.getByRole("button", { name: "Log out" }));
  expect(onLogout).toHaveBeenCalled();
});