import "./Header.css";

// Top bar: app name, who is logged in, and log out
export default function Header({ user, onLogout }) {
  return (
    <header className="header">
      <span className="brand">TicketPilot</span>
      <div className="header-user">
        <span>Welcome, {user.first_name}</span>
        <span className="role">{user.role}</span>
        <button onClick={onLogout}>Log out</button>
      </div>
    </header>
  );
}