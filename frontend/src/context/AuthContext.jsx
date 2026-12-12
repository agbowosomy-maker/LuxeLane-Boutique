import { useCallback, useEffect, useState } from "react";
import api from "../services/api";
import { AuthContext } from "../hooks/useAuth";

function extractUser(data) {
  if (!data) return null;
  if (data.user && typeof data.user === "object") return data.user;
  if (data.email || data.id || data.username) return data;
  return null;
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadCurrentUser = useCallback(async () => {
    setLoading(true);
    try {
      const response = await api.get("/auth/me/");
      setUser(extractUser(response.data));
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let isMounted = true;

    async function fetchInitialUser() {
      try {
        const response = await api.get("/auth/me/");
        if (isMounted) {
          setUser(extractUser(response.data));
        }
      } catch {
        if (isMounted) {
          setUser(null);
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    }

    fetchInitialUser();

    return () => {
      isMounted = false;
    };
  }, []);

  const login = useCallback(async (email, password) => {
    const response = await api.post("/auth/login/", { email, password });
    const loggedInUser = extractUser(response.data);

    if (loggedInUser) {
      setUser(loggedInUser);
      return loggedInUser;
    }

    await loadCurrentUser();
    return null;
  }, [loadCurrentUser]);

  const logout = useCallback(async () => {
    try {
      await api.post("/auth/logout/");
    } catch {
      // Ignore network/session errors on logout and clear local auth state
    } finally {
      setUser(null);
    }
  }, []);

  const value = {
    user,
    loading,
    isAuthenticated: Boolean(user),
    login,
    logout,
    refreshUser: loadCurrentUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}