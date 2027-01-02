import { fireEvent, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { listDocuments } from "../api/documents";
import DocumentsPage from "./DocumentsPage";

vi.mock("../api/documents");

const items = [
  { filename: "guide.txt", ticket_id: null, ticket_title: null, uploaded_by: null },
  { filename: "log.txt", ticket_id: "t1", ticket_title: "VPN down", uploaded_by: "Asha" },
];

test("labels general files and links ticket files", async () => {
  listDocuments.mockResolvedValue({ data: { items, total: 2 } });
  const onOpenTicket = vi.fn();
  render(<DocumentsPage token="abc" onOpenTicket={onOpenTicket} />);
  expect(await screen.findByRole("row", { name: "guide.txt General Unknown" })).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "VPN down" }));
  expect(onOpenTicket).toHaveBeenCalledWith("t1");
});

test("says when there are none", async () => {
  listDocuments.mockResolvedValue({ data: { items: [], total: 0 } });
  render(<DocumentsPage token="abc" />);
  expect(await screen.findByText("No documents yet.")).toBeInTheDocument();
});

test("says when the list is cut short", async () => {
  listDocuments.mockResolvedValue({ data: { items, total: 120 } });
  render(<DocumentsPage token="abc" />);
  expect(await screen.findByText("Showing the first 2 of 120.")).toBeInTheDocument();
});

test("shows the backend error", async () => {
  listDocuments.mockRejectedValue(new Error("Cannot reach the server"));
  render(<DocumentsPage token="abc" />);
  expect(await screen.findByRole("alert")).toHaveTextContent("Cannot reach");
});
