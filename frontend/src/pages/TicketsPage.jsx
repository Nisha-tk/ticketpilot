import { useEffect, useState } from "react";
import { listTickets } from "../api/tickets";
import TicketCard from "../components/TicketCard";
import "./TicketsPage.css";

// The ticket list, with a button to add one and, for an admin, two tabs
export default function TicketsPage({ token, onOpen, onNew, showTabs }) {
  const [tickets, setTickets] = useState(null); // null means still loading
  const [error, setError] = useState("");

  const [mine, setMine] = useState(false); // which tab is open

  // Load the tickets when the page opens or the tab changes
  useEffect(() => {
    let old = false; // true once another tab was picked, so a late answer is ignored
    listTickets(token, mine)
      .then(({ data }) => old || setTickets(data.items))
      .catch((err) => old || setError(err.message));
    return () => { old = true; };
  }, [token, mine]);

  // Opens a tab and shows "Loading" until its tickets arrive
  function pick(value) {
    if (value === mine) return;
    setTickets(null);
    setError("");
    setMine(value);
  }

  // The part below the button: error, loading, empty or the cards
  function content() {
    if (error) return <p role="alert">{error}</p>;
    if (!tickets) return <p>Loading tickets...</p>;
    if (tickets.length === 0) return <p>{mine ? "You have not raised any tickets." : "No tickets yet."}</p>;

    // key helps React tell the cards apart
    return tickets.map((ticket) => (
      <TicketCard key={ticket.id} ticket={ticket} onOpen={onOpen} />
    ));
  }

  return (
    <>
      <div className="toolbar">
        {showTabs && (
          <div className="tabs">
            <button aria-pressed={!mine} onClick={() => pick(false)}>All tickets</button>
            <button aria-pressed={mine} onClick={() => pick(true)}>My tickets</button>
          </div>
        )}
        <button onClick={onNew}>New ticket</button>
      </div>
      {content()}
    </>
  );
}