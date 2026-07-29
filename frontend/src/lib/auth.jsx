import { createContext, useContext, useState, useEffect } from "react";
import { api } from "./api";

const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [loading, setLoading] = useState(true);

  // Initialize auth state
  useEffect(() => {
    const initAuth = async () => {
      const storedToken = localStorage.getItem("token");
      const storedUser = localStorage.getItem("user");
      
      if (storedToken && storedUser) {
        setToken(storedToken);
        setUser(JSON.parse(storedUser));
        
        // Optionally verify token by fetching /auth/me
        try {
          const userData = await api.get("/auth/me");
          setUser(userData);
          localStorage.setItem("user", JSON.stringify(userData));
        } catch (error) {
          // If the token is invalid, the api wrapper handles the 401 and clears localStorage
          console.error("Session expired or invalid");
          logout();
        }
      }
      setLoading(false);
    };

    initAuth();

    // Listen for auth expiration from api.js
    const handleAuthExpired = () => {
      setUser(null);
      setToken(null);
    };
    window.addEventListener("auth-expired", handleAuthExpired);
    
    return () => window.removeEventListener("auth-expired", handleAuthExpired);
  }, []);

  const login = async (email, password) => {
    try {
      const data = await api.post("/auth/login", { email, password });
      
      const { access_token, user: userData } = data;
      
      localStorage.setItem("token", access_token);
      localStorage.setItem("user", JSON.stringify(userData));
      
      setToken(access_token);
      setUser(userData);
      
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const register = async (userData) => {
    try {
      const data = await api.post("/auth/register", userData);
      
      const { access_token, user: newUserData } = data;
      
      localStorage.setItem("token", access_token);
      localStorage.setItem("user", JSON.stringify(newUserData));
      
      setToken(access_token);
      setUser(newUserData);
      
      return { success: true };
    } catch (error) {
      return { success: false, error: error.message };
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setToken(null);
    setUser(null);
  };

  const value = {
    user,
    token,
    isAuthenticated: !!token,
    loading,
    login,
    register,
    logout,
  };

  return (
    <AuthContext.Provider value={value}>
      {!loading && children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};
