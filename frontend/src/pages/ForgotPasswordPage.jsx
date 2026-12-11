
import { useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

import "../styles/password-reset.css";

function ForgotPasswordPage() {
    const [email, setEmail] = useState("");
    const [message, setMessage] = useState("");
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (event) => {
        event.preventDefault();

        setLoading(true);
        setMessage("");
        setError("");

        try {
            const response = await api.post(
                "/auth/password-reset/",
                { email }
            );

            setMessage(response.data.detail);
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                "Something went wrong. Please try again."
            );
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="password-reset-page">
            <section className="password-reset-card">
                <h1>Forgot your password?</h1>

                <p>
                    Enter the email address associated with
                    your LuxeLane account.
                </p>

                <form onSubmit={handleSubmit}>
                    <label htmlFor="reset-email">
                        Email address
                    </label>

                    <input
                        id="reset-email"
                        type="email"
                        value={email}
                        onChange={(event) =>
                            setEmail(event.target.value)
                        }
                        required
                    />

                    <button type="submit" disabled={loading}>
                        {loading
                            ? "Sending..."
                            : "Send reset instructions"}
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

                <Link to="/login">Back to login</Link>
            </section>
        </main>
    );
}

export default ForgotPasswordPage;
