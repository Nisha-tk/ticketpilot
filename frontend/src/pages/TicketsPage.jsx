import { useEffect, useState } from "react";
import { listTickets } from "../api/tickets";
import TicketCard from "../components/TicketCard";

// Shows all visible tickets
export default function TicketsPage({ token,onOpen }) {
  const [tickets, setTickets] = useState(null); // null means still loading
  const [error, setError] = useState("");

  // Load the tickets when the page opens
  useEffect(() => {
    listTickets(token)
      .then(({ data }) => setTickets(data.items))
      .catch((err) => setError(err.message));
  }, [token]);

  if (error) return <p role="alert">{error}</p>;
  if (!tickets) return <p>Loading tickets...</p>;
  if (tickets.length === 0) return <p>No tickets yet.</p>;

  // key helps React tell the cards apart
  return tickets.map((ticket) => (
    <TicketCard key={ticket.id} ticket={ticket} onOpen={onOpen} />
  ));
}