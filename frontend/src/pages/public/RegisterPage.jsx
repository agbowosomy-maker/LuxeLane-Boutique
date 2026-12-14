import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../../services/api";
import "../../styles/register-page.css";

const initialForm = {
  first_name: "",
  last_name: "",
  email: "",
  phone_number: "",
  password: "",
  password_confirm: "",
};

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));

    setErrors((current) => ({
      ...current,
      [name]: undefined,
      detail: undefined,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setErrors({});

    if (form.password !== form.password_confirm) {
      setErrors({
        password_confirm: ["Your passwords do not match."],
      });
      return;
    }

    setLoading(true);

    try {
      await api.post("/auth/register/", {
        ...form,
        email: form.email.trim().toLowerCase(),
      });

      navigate("/login", {
        replace: true,
        state: {
          registrationSuccess: true,
          email: form.email.trim().toLowerCase(),
        },
      });
    } catch (error) {
      const data = error.response?.data;

      if (data && typeof data === "object") {
        setErrors(data);
      } else {
        setErrors({
          detail: "We couldn't create your account. Please try again.",
        });
      }
    } finally {
      setLoading(false);
    }
  }

  function fieldError(name) {
    const value = errors[name];

    if (Array.isArray(value)) return value[0];
    return value || "";
  }

  return (
    <main className="register-page">
      <section className="register-card">
        <span className="register-eyebrow">WELCOME TO LUXELANE</span>

        <h1>Create your account</h1>

        <p className="register-intro">
          Join LuxeLane to enjoy a more personal shopping experience,
          manage your orders and keep your favourite finds together.
        </p>

        {errors.detail && (
          <div className="register-error" role="alert">
            {fieldError("detail")}
          </div>
        )}

        {errors.non_field_errors && (
          <div className="register-error" role="alert">
            {fieldError("non_field_errors")}
          </div>
        )}

        <form onSubmit={handleSubmit} className="register-form">
          <div className="register-form-grid">
            <div className="register-field">
              <label htmlFor="first_name">First name</label>
              <input
                id="first_name"
                name="first_name"
                value={form.first_name}
                onChange={handleChange}
                autoComplete="given-name"
                required
              />
              {fieldError("first_name") && (
                <small>{fieldError("first_name")}</small>
              )}
            </div>

            <div className="register-field">
              <label htmlFor="last_name">Last name</label>
              <input
                id="last_name"
                name="last_name"
                value={form.last_name}
                onChange={handleChange}
                autoComplete="family-name"
                required
              />
              {fieldError("last_name") && (
                <small>{fieldError("last_name")}</small>
              )}
            </div>
          </div>

          <div className="register-field">
            <label htmlFor="register-email">Email address</label>
            <input
              id="register-email"
              type="email"
              name="email"
              value={form.email}
              onChange={handleChange}
              autoComplete="email"
              required
            />
            {fieldError("email") && <small>{fieldError("email")}</small>}
          </div>

          <div className="register-field">
            <label htmlFor="phone_number">Phone number</label>
            <input
              id="phone_number"
              type="tel"
              name="phone_number"
              value={form.phone_number}
              onChange={handleChange}
              autoComplete="tel"
              required
            />
            {fieldError("phone_number") && (
              <small>{fieldError("phone_number")}</small>
            )}
          </div>

          <div className="register-field">
            <label htmlFor="register-password">Password</label>
            <input
              id="register-password"
              type="password"
              name="password"
              value={form.password}
              onChange={handleChange}
              autoComplete="new-password"
              minLength={8}
              required
            />
            {fieldError("password") && (
              <small>{fieldError("password")}</small>
            )}
          </div>

          <div className="register-field">
            <label htmlFor="password_confirm">Confirm password</label>
            <input
              id="password_confirm"
              type="password"
              name="password_confirm"
              value={form.password_confirm}
              onChange={handleChange}
              autoComplete="new-password"
              required
            />
            {fieldError("password_confirm") && (
              <small>{fieldError("password_confirm")}</small>
            )}
          </div>

          <button type="submit" disabled={loading}>
            {loading ? "Creating your account..." : "Create account"}
          </button>
        </form>

        <p className="register-login">
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </section>
    </main>
  );
}