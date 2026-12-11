
import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import api from "../services/api";

import "../styles/password-reset.css";

function ResetPasswordPage() {
    const [searchParams] = useSearchParams();

    const uid = searchParams.get("uid");
    const token = searchParams.get("token");

    const [password, setPassword] = useState("");
    const [confirmPassword, setConfirmPassword] = useState("");

    const [message, setMessage] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (event) => {
        event.preventDefault();

        setMessage("");
        setError("");

        if (!uid || !token) {
            setError("This password reset link is invalid.");
            return;
        }

        if (password !== confirmPassword) {
            setError("Your passwords do not match.");
            return;
        }

        setLoading(true);

        try {
            const response = await api.post(
                "/auth/password-reset/confirm/",
                {
                    uid,
                    token,
                    new_password: password,
                }
            );

            setMessage(response.data.detail);
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                "Unable to reset your password."
            );
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="password-reset-page">
            <section className="password-reset-card">
                <h1>Create a new password</h1>

                <p>
                    Choose a new password for your account.
                </p>

                <form onSubmit={handleSubmit}>
                    <label htmlFor="new-password">
                        New password
                    </label>

                    <input
                        id="new-password"
                        type="password"
                        minLength={12}
                        value={password}
                        onChange={(event) =>
                            setPassword(event.target.value)
                        }
                        required
                    />

                    <label htmlFor="confirm-password">
                        Confirm password
                    </label>

                    <input
                        id="confirm-password"
                        type="password"
                        minLength={12}
                        value={confirmPassword}
                        onChange={(event) =>
                            setConfirmPassword(event.target.value)
                        }
                        required
                    />

                    <button type="submit" disabled={loading}>
                        {loading ? "Updating..." : "Reset password"}
                    </button>
                </form>

                {message && (
                    <p className="password-reset-success">
                        {message}
                    </p>
                )}

                {error && (
                    <p className="password-reset-error">
                        {error}
                    </p>
                )}

                {message && <Link to="/login">Sign in</Link>}
            </section>
        </main>
    );
}

export default ResetPasswordPage;
