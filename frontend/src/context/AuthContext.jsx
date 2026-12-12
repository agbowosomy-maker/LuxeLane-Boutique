
import { useCallback, useEffect, useState } from "react";
import api from "../services/api";
import { AuthContext } from "../hooks/useAuth";

const ACCESS_TOKEN_KEY =
  import.meta.env.VITE_ACCESS_TOKEN_KEY || "accessToken";

const REFRESH_TOKEN_KEY =
  import.meta.env.VITE_REFRESH_TOKEN_KEY || "refreshToken";

function extractUser(data) {
  if (!data) return null;

  if (data.user && typeof data.user === "object") {
    return data.user;
  }

  if (data.email || data.id || data.username) {
    return data;
  }

  return null;
}

function saveTokens(data) {
  if (!data.access || !data.refresh) {
    throw new Error("The login response did not contain both JWT tokens.");
  }

  localStorage.setItem(ACCESS_TOKEN_KEY, data.access);
  localStorage.setItem(REFRESH_TOKEN_KEY, data.refresh);
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadCurrentUser = useCallback(async () => {
    try {
      const response = await api.get("/auth/me/");
      const currentUser = extractUser(response.data);

      setUser(currentUser);
      return currentUser;
    } catch {
      setUser(null);
      return null;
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
    const response = await api.post("/auth/login/", {
      email: email.trim().toLowerCase(),
      password,
    });

    saveTokens(response.data);

    const loggedInUser = extractUser(response.data);

    if (!loggedInUser) {
      localStorage.removeItem(ACCESS_TOKEN_KEY);
      localStorage.removeItem(REFRESH_TOKEN_KEY);
      throw new Error("Login succeeded but no user information was returned.");
    }

    setUser(loggedInUser);

    return loggedInUser;
  }, []);

  const logout = useCallback(async () => {
    const refreshToken = localStorage.getItem(REFRESH_TOKEN_KEY);

    try {
      if (refreshToken) {
        await api.post("/auth/logout/", {
          refresh: refreshToken,
        });
      }
    } catch {
      // Continue clearing local authentication state.
    } finally {
      localStorage.removeItem(ACCESS_TOKEN_KEY);
      localStorage.removeItem(REFRESH_TOKEN_KEY);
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

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}
