import { BrowserRouter, Navigate, Route, Routes, useNavigate } from "react-router-dom";
import Header from "./components/Header";
import AuthProvider from "./context/AuthProvider";
import { useAuth } from "./context/auth-context";
import LoginPage from "./pages/LoginPage";
import NewTicketPage from "./pages/NewTicketPage";
import TicketDetailPage from "./pages/TicketDetailPage";
import TicketsPage from "./pages/TicketsPage";

// Decides which screen to show
function Screen() {
  const { token, user, error, signIn, signOut } = useAuth();
  const navigate = useNavigate();

  if (!token) return <LoginPage onLogin={signIn} />;
  if (error) return <p role="alert">{error}</p>;
  if (!user) return <p>Loading...</p>;

  // The superadmin has no tickets
  const hasTickets = user.role !== "superadmin";

  return (
    <div className="page">
      <Header user={user} onLogout={signOut} />
      <main>
        {hasTickets && (
          <Routes>
            <Route path="/" element={
              <TicketsPage token={token} onOpen={(id) => navigate(`/tickets/${id}`)}
                           onNew={() => navigate("/tickets/new")}
                           showTabs={user.role === "admin"} />} />
            <Route path="/tickets/new" element={
              <NewTicketPage token={token} onCancel={() => navigate("/")}
                             onCreated={(id) => navigate(`/tickets/${id}`, { replace: true })} />} />
            <Route path="/tickets/:id" element={
              <TicketDetailPage token={token} user={user} />} />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        )}
      </main>
    </div>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Screen />
      </AuthProvider>
    </BrowserRouter>
  );
}