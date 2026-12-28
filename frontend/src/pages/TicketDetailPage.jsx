import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { escalateTicket, getTicket, suggestFix } from "../api/tickets";
import { STATUS_LABELS } from "../constants";
import "../components/TicketCard.css";
import "./TicketDetailPage.css";

// One ticket with its actions
export default function TicketDetailPage({ token, role }) {
  const { id } = useParams();
  const [ticket, setTicket] = useState(null);
  const [suggestion, setSuggestion] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Load the ticket when the page opens
  useEffect(() => {
    getTicket(token, id)
      .then(({ data }) => setTicket(data))
      .catch((err) => setError(err.message));
  }, [token, id]);

  // Runs an action, then reloads the ticket to show its new status
  async function run(action) {
    setBusy(true);
    setError("");
    try {
      await action();
      const { data } = await getTicket(token, id);
      setTicket(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  const askAI = () =>
    run(async () => {
      const { data } = await suggestFix(token, id);
      setSuggestion(data.suggestion);
    });

  const notSolved = () => run(() => escalateTicket(token, id));

  if (!ticket) return error ? <p role="alert">{error}</p> : <p>Loading...</p>;

  const active = !["resolved", "closed"].includes(ticket.status);
  const canEscalate = ticket.status === "open" && role !== "agent";

  return (
    <section className="detail">
      <Link to="/">← All tickets</Link>
      <h1>{ticket.title}</h1>
      <span key={ticket.status} className={`stamp stamp-${ticket.status}`}>
        {STATUS_LABELS[ticket.status]}
      </span>
      <p>{ticket.description}</p>
      {ticket.resolution && <p><strong>Fix:</strong> {ticket.resolution}</p>}

      {active && <button onClick={askAI} disabled={busy}>Ask AI</button>}
      {canEscalate && <button onClick={notSolved} disabled={busy}>Not solved</button>}

      {busy && <p>Working...</p>}
      {error && <p role="alert">{error}</p>}
      {suggestion && <p className="suggestion">{suggestion}</p>}
    </section>
  );
}