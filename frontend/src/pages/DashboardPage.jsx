import { useEffect, useState } from "react";
import { getSummary } from "../api/tickets";
import { STATUS_LABELS } from "../constants";
import "./AdminPages.css";

// The admin's numbers: totals, statuses and agents
export default function DashboardPage({ token, onOpenAgent }) {
  const [summary, setSummary] = useState(null); // null means still loading
  const [error, setError] = useState("");

  // Load the numbers when the page opens
  useEffect(() => {
    getSummary(token)
      .then(({ data }) => setSummary(data))
      .catch((err) => setError(err.message));
  }, [token]);

  if (error) return <p role="alert">{error}</p>;
  if (!summary) return <p>Loading numbers...</p>;

  // Label and number pairs for the first table
  const totals = [
    ["Total tickets", summary.total],
    ...Object.entries(STATUS_LABELS).map(([status, label]) => [label, summary.by_status[status]]),
    ["Solved by AI", summary.solved_by_ai],
  ];

  return (
    <>
      <section className="panel">
        <h2>Tickets</h2>
        <table>
          <tbody>
            {totals.map(([label, count]) => (
              <tr key={label}><th scope="row">{label}</th><td>{count}</td></tr>
            ))}
          </tbody>
        </table>
      </section>
      <section className="panel">
        <h2>Agents</h2>
        {summary.agents.length === 0 ? <p>No agents yet.</p> : (
          <table>
            <thead><tr><th>Agent</th><th>Open</th><th>Solved</th></tr></thead>
            <tbody>
              {summary.agents.map((agent) => (
                <tr key={agent.id}>
                  <td><button onClick={() => onOpenAgent(agent.id)}>{agent.first_name}</button></td>
                  <td>{agent.open}</td>
                  <td>{agent.solved}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>
    </>
  );
}
