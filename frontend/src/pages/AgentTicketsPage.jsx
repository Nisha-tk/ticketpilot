import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getSummary, listAgentTickets } from "../api/tickets";
import TicketCard from "../components/TicketCard";
import "./AdminPages.css";

// The tickets assigned to one agent; the agent's id comes from the address
export default function AgentTicketsPage({ token, onOpen }) {
  const { id } = useParams();
  const [page, setPage] = useState(null); // null means still loading
  const [name, setName] = useState("");
  const [error, setError] = useState("");

  // Load the tickets and the agent's name together
  useEffect(() => {
    Promise.all([listAgentTickets(token, id), getSummary(token)])
      .then(([tickets, summary]) => {
        setName(summary.data.agents.find((agent) => agent.id === id)?.first_name ?? "");
        setPage(tickets.data);
      })
      .catch((err) => setError(err.message));
  }, [token, id]);

  if (error) return <p role="alert">{error}</p>;
  if (!page) return <p>Loading tickets...</p>;

  return (
    <>
      <section className="panel">
        <h2>{name ? `Tickets assigned to ${name}` : "Assigned tickets"}</h2>
        {page.total === 0 && <p>No tickets assigned.</p>}
        {page.total > page.items.length && (
          <p>Showing the first {page.items.length} of {page.total}.</p>
        )}
      </section>
      {page.items.map((ticket) => (
        <TicketCard key={ticket.id} ticket={ticket} onOpen={onOpen} />
      ))}
    </>
  );
}
