import "./Header.css";

// Top bar: app name, who is logged in, and log out
export default function Header({ user, onLogout, onGo }) {
  return (
    <header className="header">
      <span className="brand">TicketPilot</span>
      {user.role === "admin" && (
        <nav className="header-nav">
          <button onClick={() => onGo("/")}>Tickets</button>
          <button onClick={() => onGo("/dashboard")}>Dashboard</button>
          <button onClick={() => onGo("/documents")}>Documents</button>
          <button onClick={() => onGo("/people")}>People</button>
        </nav>
      )}
      <div className="header-user">
        <span>Welcome, {user.first_name}</span>
        <span className="role">{user.role}</span>
        <button onClick={onLogout}>Log out</button>
      </div>
    </header>
  );
}