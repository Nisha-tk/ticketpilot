import { fireEvent, render, screen, within } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { createUser, listUsers } from "../api/users";
import PeoplePage from "./PeoplePage";

vi.mock("../api/users");

const agent = { id: "a1", first_name: "Asha", email: "asha@acme.test" };
const person = { id: "u1", first_name: "Ravi", email: "ravi@acme.test" };

// Answers each role with its own list
function answer(agents, users) {
  listUsers.mockImplementation((token, role) =>
    Promise.resolve({ data: role === "agent" ? agents : users }));
}

beforeEach(() => vi.resetAllMocks());

test("shows agents and users in their own lists", async () => {
  answer([agent], [person]);
  render(<PeoplePage token="abc" />);
  const agents = await screen.findByRole("table", { name: "Agents" });
  const users = screen.getByRole("table", { name: "Users" });
  expect(within(agents).getByRole("row", { name: "Asha asha@acme.test" })).toBeInTheDocument();
  expect(within(users).getByRole("row", { name: "Ravi ravi@acme.test" })).toBeInTheDocument();
});

test("shows loading first", () => {
  listUsers.mockReturnValue(new Promise(() => {})); // never answers
  render(<PeoplePage token="abc" />);
  expect(screen.getByText("Loading people...")).toBeInTheDocument();
});

test("says when there is nobody", async () => {
  answer([], []);
  render(<PeoplePage token="abc" />);
  expect(await screen.findByText("No agents yet.")).toBeInTheDocument();
  expect(screen.getByText("No users yet.")).toBeInTheDocument();
});

test("says when a list is cut at 100", async () => {
  const many = Array.from({ length: 100 }, (_, i) => ({ ...person, id: `u${i}` }));
  answer([agent], many);
  render(<PeoplePage token="abc" />);
  expect(await screen.findByText("Only the first 100 are shown.")).toBeInTheDocument();
});

test("shows the backend error", async () => {
  listUsers.mockRejectedValue(new Error("Cannot reach the server"));
  render(<PeoplePage token="abc" />);
  expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach");
});

test("shows a new person after adding them", async () => {
  answer([], []);
  createUser.mockResolvedValue({});
  render(<PeoplePage token="abc" />);
  await screen.findByText("No agents yet.");
  answer([agent], []); // what the server holds after the save
  fireEvent.change(screen.getByLabelText("First name"), { target: { value: "Asha" } });
  fireEvent.change(screen.getByLabelText("Email"), { target: { value: agent.email } });
  fireEvent.change(screen.getByLabelText("Password"), { target: { value: "test-password-123" } });
  fireEvent.click(screen.getByRole("button", { name: "Add" }));
  expect(await screen.findByRole("row", { name: "Asha asha@acme.test" })).toBeInTheDocument();
});
