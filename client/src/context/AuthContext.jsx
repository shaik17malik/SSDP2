import { createContext, useCallback, useContext, useEffect, useState } from "react";
import api from "../services/api";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const cached = localStorage.getItem("ssp_user");
      return cached ? JSON.parse(cached) : null;
    } catch {
      return null;
    }
  });
  const [loading, setLoading] = useState(true);

  const refreshMe = useCallback(async () => {
    const token = localStorage.getItem("ssp_token");
    if (!token) {
      setUser(null);
      setLoading(false);
      return null;
    }
    try {
      const res = await api.get("/auth/me");
      const freshUser = res.data.data.user;
      localStorage.setItem("ssp_user", JSON.stringify(freshUser));
      setUser(freshUser);
      return freshUser;
    } catch {
      localStorage.removeItem("ssp_token");
      localStorage.removeItem("ssp_user");
      setUser(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refreshMe();
  }, [refreshMe]);

  const login = async (email, password) => {
    const res = await api.post("/auth/login", { email, password });
    const { access_token, user: loggedUser } = res.data.data;
    localStorage.setItem("ssp_token", access_token);
    localStorage.setItem("ssp_user", JSON.stringify(loggedUser));
    setUser(loggedUser);
    return loggedUser;
  };

  const register = async (payload, { autoLogin = false } = {}) => {
    const res = await api.post("/auth/register", payload);
    const { access_token, user: createdUser } = res.data.data;
    if (autoLogin) {
      localStorage.setItem("ssp_token", access_token);
      localStorage.setItem("ssp_user", JSON.stringify(createdUser));
      setUser(createdUser);
    }
    return createdUser;
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } catch {
      // Ignore logout network failures
    } finally {
      localStorage.removeItem("ssp_token");
      localStorage.removeItem("ssp_user");
      setUser(null);
    }
  };

  const updateUserLocal = (updatedUser) => {
    localStorage.setItem("ssp_user", JSON.stringify(updatedUser));
    setUser(updatedUser);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshMe, updateUserLocal }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return ctx;
}
