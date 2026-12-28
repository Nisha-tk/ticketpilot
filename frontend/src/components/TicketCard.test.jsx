import { fireEvent, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import TicketCard from "./TicketCard";

const ticket = { id: "abc", external_id: "INC-1", title: "VPN down", description: "x", status: "in_progress" };

// Shows the important details
test("shows title, number and status", () => {
  render(<TicketCard ticket={ticket} onOpen={() => {}} />);
  expect(screen.getByText("VPN down")).toBeInTheDocument();
  expect(screen.getByText("N° INC-1")).toBeInTheDocument();
  expect(screen.getByText("In progress")).toBeInTheDocument();
});

// Clicking the title opens the ticket
test("opens the ticket on click", () => {
  const onOpen = vi.fn();
  render(<TicketCard ticket={ticket} onOpen={onOpen} />);
  fireEvent.click(screen.getByRole("button", { name: "VPN down" }));
  expect(onOpen).toHaveBeenCalledWith("abc");
});