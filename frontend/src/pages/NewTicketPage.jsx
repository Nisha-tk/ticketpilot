import { useState } from "react";
import { createTicket } from "../api/tickets";
import { TITLE_MAX_LENGTH } from "../constants";
import "./NewTicketPage.css";

// The form for a new ticket; onCreated receives the new ticket's id
export default function NewTicketPage({ token, onCreated, onCancel }) {
  // What the user typed, the error to show, and whether we are saving
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Runs when the form is submitted
  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    const ticket = { title: title.trim(), description: description.trim() };

    // Only spaces counts as empty, so nothing is sent
    if (!ticket.title || !ticket.description) {
      setError("Please fill in the title and the description.");
      return;
    }

    setError("");
    setBusy(true);
    try {
      const { data } = await createTicket(token, ticket);
      onCreated(data.id);
    } catch (err) {
      setError(err.message); // the backend's message; the typed text stays
      setBusy(false);
    }
  }

  return (
    <form className="new-ticket" onSubmit={handleSubmit}>
      <h1>New ticket</h1>

      <label>
        Title
        <input value={title} required maxLength={TITLE_MAX_LENGTH}
               onChange={(e) => setTitle(e.target.value)} />
      </label>

      <label>
        Description
        <textarea value={description} required rows={6}
                  onChange={(e) => setDescription(e.target.value)} />
      </label>

      {/* Shown only when there is an error */}
      {error && <p role="alert">{error}</p>}

      <div>
        <button disabled={busy}>{busy ? "Saving..." : "Submit"}</button>
        <button type="button" disabled={busy} onClick={onCancel}>Cancel</button>
      </div>
    </form>
  );
}
