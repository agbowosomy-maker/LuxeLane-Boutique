import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";

export default function ProtectedRoute({
  redirectTo = "/login",
  children,
}) {
  const { user, loading } = useAuth();
  const location = useLocation();

  // Wait until the authentication check is complete.
  if (loading) {
    return (
      <div
        className="route-loading"
        role="status"
        aria-live="polite"
      >
        Checking your account...
      </div>
    );
  }

  // Redirect unauthenticated customers.
  if (!user) {
    return (
      <Navigate
        to={redirectTo}
        replace
        state={{ from: location }}
      />
    );
  }

  return children;
}