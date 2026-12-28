import { useState } from "react";
import { login } from "../api/auth";
import "./LoginPage.css";

// The login screen; onLogin receives the token after success
export default function LoginPage({ onLogin }) {
  // What the user typed, the error to show, and whether we are waiting
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  // Runs when the form is submitted
  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    setError("");
    setBusy(true);
    try {
      const { data } = await login(email, password);
      onLogin(data.access_token);
    } catch (err) {
      setError(err.message); // your backend's message
    } finally {
      setBusy(false);
    }
  }

  return (
    <form className="login" onSubmit={handleSubmit}>
      <h1>TicketPilot</h1>

      <label>
        Email
        <input type="email" value={email} required
               onChange={(e) => setEmail(e.target.value)} />
      </label>

      <label>
        Password
        <input type="password" value={password} required
               onChange={(e) => setPassword(e.target.value)} />
      </label>

      {/* Shown only when there is an error */}
      {error && <p role="alert">{error}</p>}

      <button disabled={busy}>{busy ? "Checking..." : "Admit me"}</button>
    </form>
  );
}