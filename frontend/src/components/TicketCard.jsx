import { STATUS_LABELS } from "../constants";
import "./TicketCard.css";

// One ticket drawn as a paper stub
export default function TicketCard({ ticket, onOpen }) {
  // Number shown on the stub
  const number = ticket.external_id ?? ticket.id.slice(0, 6);

  return (
    <article className="ticket">
      <div className="ticket-paper">
        <div className="ticket-body">
          <h2>
            <button onClick={() => onOpen(ticket.id)}>{ticket.title}</button>
          </h2>
          <p>{ticket.description}</p>
          <span key={ticket.status} className={`stamp stamp-${ticket.status}`}>
            {STATUS_LABELS[ticket.status]}
          </span>
          {ticket.solved_by_ai && <span className="by-ai">Solved by AI</span>}
        </div>
        <div className="ticket-stub">N° {number}</div>
      </div>
    </article>
  );
}