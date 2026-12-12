import { Navigate, Outlet, useLocation } from "react-router-dom";

import { useAuth } from "../../hooks/useAuth";

export default function AdminProtectedRoute() {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return (
      <div className="admin-route-loading">
        Checking administrator access...
      </div>
    );
  }

  if (!user) {
    return (
      <Navigate
        to="/admin/login"
        replace
        state={{ from: location }}
      />
    );
  }

  // Adapt this check to the actual administrator role
  // established in your Phase 4 authentication system.
  const isAdmin =
    user.is_staff === true ||
    user.is_superuser === true ||
    user.role === "ADMIN";

  if (!isAdmin) {
    return <Navigate to="/admin/access-denied" replace />;
  }

  return <Outlet />;
}