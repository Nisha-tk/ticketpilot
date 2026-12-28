import { useEffect, useState } from "react";
import { getMe, logout } from "../api/auth";
import { AuthContext } from "./auth-context";

// Fills the box and shares it with everything inside
export default function AuthProvider({ children }) {
  // Start with the token saved earlier, if any
  const [token, setToken] = useState(() => localStorage.getItem("token"));
  const [user, setUser] = useState(null);
  const [error, setError] = useState("");

  // Save the token after login
  function signIn(newToken) {
    localStorage.setItem("token", newToken);
    setError("");
    setToken(newToken);
  }

  // Forget everything on this browser
  function clear() {
    localStorage.removeItem("token");
    setToken(null);
    setUser(null);
  }

  // Tell the backend to block the token, then forget it
  async function signOut() {
    try {
      await logout(token);
    } finally {
      clear();
    }
  }

  // Whenever the token changes, ask the backend who we are
  useEffect(() => {
    if (!token) return;
    getMe(token)
      .then(({ data }) => setUser(data))
      .catch((err) => {
        if (err.status === 401 || err.status === 403) clear(); // token no longer valid
        else setError(err.message);
      });
  }, [token]);

  return (
    <AuthContext.Provider value={{ token, user, error, signIn, signOut }}>
      {children}
    </AuthContext.Provider>
  );
}