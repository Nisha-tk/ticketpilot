import { useState } from "react";
import { createUser } from "../api/users";
import { EMAIL_MAX_LENGTH, NAME_MAX_LENGTH, PASSWORD_MIN_LENGTH } from "../constants";
import "./AddPersonForm.css";

// An empty form
const EMPTY = { first_name: "", email: "", password: "", role: "user" };

// Form for a new agent or user; onAdded is called after a save
export default function AddPersonForm({ token, onAdded }) {
  // What the admin typed, the error to show, and whether we are saving
  const [person, setPerson] = useState(EMPTY);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Stores what was typed in the box with this name
  const change = (event) => setPerson({ ...person, [event.target.name]: event.target.value });

  // Runs when the form is submitted
  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    const first_name = person.first_name.trim();

    // Only spaces counts as empty, so nothing is sent
    if (!first_name) {
      setError("Please fill in the first name.");
      return;
    }

    setError("");
    setBusy(true);
    try {
      await createUser(token, { ...person, first_name });
      setPerson(EMPTY);
      onAdded();
    } catch (err) {
      setError(err.message); // the backend's message; the typed text stays
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="add-person" onSubmit={handleSubmit}>
      <h3>Add a person</h3>

      <label>
        First name
        <input name="first_name" value={person.first_name} onChange={change}
               required maxLength={NAME_MAX_LENGTH} />
      </label>

      <label>
        Email
        <input name="email" type="email" value={person.email} onChange={change}
               required maxLength={EMAIL_MAX_LENGTH} autoComplete="off" />
      </label>

      <label>
        Password
        {/* new-password stops the browser filling in the admin's own password */}
        <input name="password" type="password" value={person.password} onChange={change}
               required minLength={PASSWORD_MIN_LENGTH} autoComplete="new-password" />
      </label>

      <label>
        Role
        <select name="role" value={person.role} onChange={change}>
          <option value="user">User</option>
          <option value="agent">Agent</option>
        </select>
      </label>

      {/* Shown only when there is an error */}
      {error && <p role="alert">{error}</p>}

      <button disabled={busy}>{busy ? "Saving..." : "Add"}</button>
    </form>
  );
}
