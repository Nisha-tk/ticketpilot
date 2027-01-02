import { useState } from "react";
import { resolveTicket } from "../api/tickets";
import "./ResolveForm.css";

// The "Fix" box; onConflict receives the message when someone else resolved it first
export default function ResolveForm({ token, ticketId, onResolved, onCancel, onConflict }) {
  // What the user typed, the error to show, and whether we are saving
  const [fix, setFix] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Runs when the form is submitted
  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    const resolution = fix.trim();

    // Only spaces counts as empty, so nothing is sent
    if (!resolution) {
      setError("Please write the fix.");
      return;
    }

    setError("");
    setBusy(true);
    try {
      await resolveTicket(token, ticketId, resolution);
      onResolved();
    } catch (err) {
      if (err.status === 409) {
        onConflict(err.message);
        return;
      }
      setError(err.message); // the typed text stays
      setBusy(false);
    }
  }

  return (
    <form className="resolve" onSubmit={handleSubmit}>
      <label>
        Fix
        <textarea value={fix} required rows={4} onChange={(e) => setFix(e.target.value)} />
      </label>
      <small>Ask AI may reuse this. Do not include passwords or personal details.</small>

      {/* Shown only when there is an error */}
      {error && <p role="alert">{error}</p>}

      <div>
        <button disabled={busy}>{busy ? "Saving..." : "Save"}</button>
        <button type="button" disabled={busy} onClick={onCancel}>Cancel</button>
      </div>
    </form>
  );
}
