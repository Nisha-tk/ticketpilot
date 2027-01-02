import { useEffect, useState } from "react";
import { reassignTicket } from "../api/tickets";
import { listUsers } from "../api/users";
import { PAGE_MAX } from "../constants";
import "./AssignAgent.css";

// Who has the ticket, and a picker to move it (admin only)
// onAssigned is called after a move, onConflict if the ticket was finished meanwhile
export default function AssignAgent({ token, ticket, onAssigned, onConflict }) {
  const [agents, setAgents] = useState(null); // null means still loading
  const [chosen, setChosen] = useState(""); // id of the picked agent
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Load the agents once
  useEffect(() => {
    listUsers(token, "agent")
      .then(({ data }) => setAgents(data))
      .catch((err) => setError(err.message));
  }, [token]);

  // Runs when the form is submitted
  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    setError("");
    setBusy(true);
    try {
      await reassignTicket(token, ticket.id, chosen);
      setChosen("");
      onAssigned();
    } catch (err) {
      // 409 means the ticket is finished: the page reloads it and says why
      if (err.status === 409) onConflict(err.message);
      else setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  if (!agents) return error ? <p role="alert">{error}</p> : <p>Loading agents...</p>;

  const current = agents.find((agent) => agent.id === ticket.assigned_to_id);
  // Not the one who has it already, and never the person who raised it
  const choices = agents.filter(
    (agent) => agent.id !== ticket.assigned_to_id && agent.id !== ticket.created_by_id);
  // An assignee outside the first 100 is still someone, not "Nobody"
  const name = current?.first_name ?? (ticket.assigned_to_id ? "Unknown" : "Nobody");

  return (
    <form className="assign" onSubmit={handleSubmit}>
      <p><strong>Assigned to:</strong> {name}</p>

      {agents.length === PAGE_MAX && <p>Only the first {PAGE_MAX} agents are listed.</p>}

      {choices.length === 0 ? <p>No other agent can take this ticket.</p> : (
        <>
          <label>
            New agent
            <select value={chosen} onChange={(e) => setChosen(e.target.value)} required>
              <option value="">Choose an agent</option>
              {/* The email tells apart agents with the same first name */}
              {choices.map((agent) => (
                <option key={agent.id} value={agent.id}>
                  {agent.first_name} ({agent.email})
                </option>
              ))}
            </select>
          </label>
          <button disabled={busy || !chosen}>{busy ? "Saving..." : "Assign"}</button>
        </>
      )}

      {error && <p role="alert">{error}</p>}
    </form>
  );
}
