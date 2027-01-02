import { BrowserRouter, Navigate, Route, Routes, useNavigate } from "react-router-dom";
import Header from "./components/Header";
import AuthProvider from "./context/AuthProvider";
import { useAuth } from "./context/auth-context";
import AgentTicketsPage from "./pages/AgentTicketsPage";
import DashboardPage from "./pages/DashboardPage";
import DocumentsPage from "./pages/DocumentsPage";
import LoginPage from "./pages/LoginPage";
import NewTicketPage from "./pages/NewTicketPage";
import PeoplePage from "./pages/PeoplePage";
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
      <Header user={user} onLogout={signOut} onGo={navigate} />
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
            {/* Admin pages: for other roles these addresses lead back to the list */}
            {user.role === "admin" && (
              <>
                <Route path="/dashboard" element={
                  <DashboardPage token={token} onOpenAgent={(id) => navigate(`/agents/${id}`)} />} />
                <Route path="/agents/:id" element={
                  <AgentTicketsPage token={token} onOpen={(id) => navigate(`/tickets/${id}`)} />} />
                <Route path="/people" element={<PeoplePage token={token} />} />
                <Route path="/documents" element={
                  <DocumentsPage token={token} onOpenTicket={(id) => navigate(`/tickets/${id}`)} />} />
              </>
            )}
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