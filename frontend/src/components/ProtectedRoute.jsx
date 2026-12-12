import { Navigate } from "react-router-dom";

export default function ProtectedRoute({ isAuthenticated, redirectTo = "/login", children }) {
  if (!isAuthenticated) {
    return <Navigate to={redirectTo} replace />;
  }

  return children;
}