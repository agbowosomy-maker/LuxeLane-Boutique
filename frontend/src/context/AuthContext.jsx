
import {
  useCallback,
  useEffect,
  useState,
} from "react";

import api, {
  saveTokens,
  getRefreshToken,
  clearTokens,
} from "../services/api";

import { AuthContext } from "../hooks/useAuth";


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


function notifyAuthChanged() {
  window.dispatchEvent(
    new Event("auth:session-changed")
  );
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


  useEffect(() => {
    function handleSessionExpired() {
      setUser(null);
      clearTokens();
      notifyAuthChanged();
    }

    window.addEventListener(
      "auth:session-expired",
      handleSessionExpired
    );

    return () => {
      window.removeEventListener(
        "auth:session-expired",
        handleSessionExpired
      );
    };
  }, []);


  const login = useCallback(async (email, password) => {
    const response = await api.post("/auth/login/", {
      email: email.trim().toLowerCase(),
      password,
    });

    saveTokens(
      response.data.access,
      response.data.refresh
    );

    const loggedInUser = extractUser(response.data);

    if (!loggedInUser) {
      clearTokens();

      throw new Error(
        "Login succeeded but no user information was returned."
      );
    }

    setUser(loggedInUser);
    notifyAuthChanged();

    return loggedInUser;
  }, []);


  const logout = useCallback(async () => {
    const refreshToken = getRefreshToken();

    try {
      if (refreshToken) {
        await api.post("/auth/logout/", {
          refresh: refreshToken,
        });
      }

    } catch {
      // Local logout must still complete if the API is unavailable.

    } finally {
      clearTokens();
      setUser(null);
      notifyAuthChanged();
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
