import { useState } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../../hooks/useAuth";

import "../../styles/admin-layout.css";

export default function AdminLoginPage() {
  const { user, loading, login } = useAuth();

  const navigate = useNavigate();
  const location = useLocation();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const from = location.state?.from?.pathname || "/admin";

  const isAdmin =
    user?.is_staff === true ||
    user?.is_superuser === true ||
    user?.role === "ADMIN";

  if (loading) {
    return <div className="admin-login-loading">Checking session...</div>;
  }

  if (user && isAdmin) {
    return <Navigate to="/admin" replace />;
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setSubmitting(true);
    setError("");

    try {
      await login(email, password);

      // Authentication must update the existing auth context.
      // The protected route will verify the actual administrator role.
      navigate(from, { replace: true });
    } catch {
      setError("Login failed. Check your details and try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="admin-login">
      <div className="admin-login__panel">
        <span className="admin-login__eyebrow">
          LUXELANE BOUTIQUE
        </span>

        <h1>Administration</h1>

        <p>
          Sign in using your authorised store administrator account.
        </p>

        {error && (
          <div className="admin-login__error" role="alert">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <label htmlFor="admin-email">Email address</label>

          <input
            id="admin-email"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            autoComplete="username"
            required
          />

          <label htmlFor="admin-password">Password</label>

          <input
            id="admin-password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            autoComplete="current-password"
            required
          />

          <button type="submit" disabled={submitting}>
            {submitting ? "Signing in..." : "Sign in to dashboard"}
          </button>
        </form>

        <span className="admin-login__security">
          Restricted access · Authorised administrators only
        </span>
      </div>
    </main>
  );
}