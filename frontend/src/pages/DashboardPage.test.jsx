import { fireEvent, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { getSummary } from "../api/tickets";
import DashboardPage from "./DashboardPage";

vi.mock("../api/tickets");

const summary = {
  total: 9, solved_by_ai: 4,
  by_status: { open: 1, escalated: 0, in_progress: 2, resolved: 5, closed: 1 },
  agents: [{ id: "a1", first_name: "Asha", open: 2, solved: 3 }],
};

test("shows the numbers and opens an agent", async () => {
  getSummary.mockResolvedValue({ data: summary });
  const onOpenAgent = vi.fn();
  render(<DashboardPage token="abc" onOpenAgent={onOpenAgent} />);
  expect(await screen.findByRole("row", { name: "Total tickets 9" })).toBeInTheDocument();
  expect(screen.getByRole("row", { name: "Escalated 0" })).toBeInTheDocument();
  expect(screen.getByRole("row", { name: "Solved by AI 4" })).toBeInTheDocument();
  expect(screen.getByRole("row", { name: "Asha 2 3" })).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Asha" }));
  expect(onOpenAgent).toHaveBeenCalledWith("a1");
});

test("says when there are no agents", async () => {
  getSummary.mockResolvedValue({ data: { ...summary, agents: [] } });
  render(<DashboardPage token="abc" />);
  expect(await screen.findByText("No agents yet.")).toBeInTheDocument();
});

test("shows the backend error", async () => {
  getSummary.mockRejectedValue(new Error("You are not allowed to do this"));
  render(<DashboardPage token="abc" />);
  expect(await screen.findByRole("alert")).toHaveTextContent("not allowed");
});
