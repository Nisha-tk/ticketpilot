import { createContext, useContext } from "react";

// A shared box holding the login information
export const AuthContext = createContext(null);

// Any screen can call this to read the box
export const useAuth = () => useContext(AuthContext);