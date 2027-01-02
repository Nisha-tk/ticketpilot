import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { confirmFix, escalateTicket, getTicket, suggestFix } from "../api/tickets";
import AssignAgent from "../components/AssignAgent";
import ResolveForm from "../components/ResolveForm";
import { STATUS_LABELS } from "../constants";
import "../components/TicketCard.css";
import "./TicketDetailPage.css";

// One ticket with its actions; user is the logged-in person
export default function TicketDetailPage({ token, user }) {
  const { id } = useParams();
  const [resolving, setResolving] = useState(false); // is the fix box open?
  const [ticket, setTicket] = useState(null);
  const [suggestion, setSuggestion] = useState("");
  const [canConfirm, setCanConfirm] = useState(false); // may they press "This solved it"?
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
      setCanConfirm(data.can_confirm);
    });

  const notSolved = () => run(() => escalateTicket(token, id));

  // "This solved it": finish the ticket with the answer the server saved
  async function solved() {
    let refused = "";
    await run(async () => {
      try {
        await confirmFix(token, id);
        setSuggestion(""); // the same text now shows as the fix
      } catch (err) {
        // 409 means the ticket changed: let run() reload it, then say why
        if (err.status !== 409) throw err;
        refused = err.message;
      }
      setCanConfirm(false);
    });
    if (refused) setError(refused);
  }

  // After saving: close the box and reload, so the page shows the fix
  function resolved() {
    setResolving(false);
    run(async () => {});
  }

  // Someone else finished it first: reload, then say why
  async function conflict(message) {
    setResolving(false);
    await run(async () => {});
    setError(message);
  }

  if (!ticket) return error ? <p role="alert">{error}</p> : <p>Loading...</p>;

  const active = !["resolved", "closed"].includes(ticket.status);
  // An agent only sees an open ticket if they raised it, so no role check is needed
  const canEscalate = ticket.status === "open";
  // Only the agent the ticket is assigned to; the backend checks this again
  const canResolve = active && user.role === "agent" && ticket.assigned_to_id === user.id;

  return (
    <section className="detail">
      <Link to="/">← All tickets</Link>
      <h1>{ticket.title}</h1>
      <span key={ticket.status} className={`stamp stamp-${ticket.status}`}>
        {STATUS_LABELS[ticket.status]}
      </span>
      <p>{ticket.description}</p>
      {ticket.resolution && <p><strong>Fix:</strong> {ticket.resolution}</p>}

      {/* Only the admin moves tickets; the backend checks this again */}
      {active && user.role === "admin" && (
        <AssignAgent token={token} ticket={ticket} onConflict={conflict}
                     onAssigned={() => run(async () => {})} />
      )}

      {active && <button onClick={askAI} disabled={busy}>Ask AI</button>}
      {canEscalate && <button onClick={notSolved} disabled={busy}>Not solved</button>}

      {canResolve && !resolving && (
        <button onClick={() => setResolving(true)} disabled={busy}>Resolve</button>
      )}
      {canResolve && resolving && (
        <ResolveForm token={token} ticketId={id} onResolved={resolved}
                     onCancel={() => setResolving(false)} onConflict={conflict} />
      )}

      {busy && <p>Working...</p>}
      {error && <p role="alert">{error}</p>}
      {suggestion && <p className="suggestion">{suggestion}</p>}
      {canConfirm && active && (
        <button onClick={solved} disabled={busy}>This solved it</button>
      )}
    </section>
  );
}