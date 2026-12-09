import { useState } from "react";
import api from "../../services/api";
import "../../styles/back-in-stock.css";

function BackInStockForm({ productId, variantId }) {
  const [email, setEmail] = useState("");
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();

    setLoading(true);
    setMessage("");
    setError("");

    try {
      const response = await api.post("/catalog/back-in-stock/", {
        product: productId,
        variant: variantId || null,
        email,
      });

      setMessage(
        response.data.message ||
          "Your request has been registered."
      );

      setEmail("");
    } catch (err) {
      const responseData = err.response?.data;

      const errorMessage =
        responseData?.email?.[0] ||
        responseData?.variant?.[0] ||
        responseData?.product?.[0] ||
        responseData?.detail ||
        responseData?.message ||
        "We couldn't register your request. Please try again.";

      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className="back-in-stock" onSubmit={handleSubmit}>
      <div>
        <span className="eyebrow">DON'T MISS IT</span>
        <h3>Want to know when it's back?</h3>
        <p>
          Leave your email address to register a back-in-stock request.
        </p>
      </div>

      <input
        type="email"
        required
        value={email}
        onChange={(event) => setEmail(event.target.value)}
        placeholder="Your email address"
        aria-label="Email address"
      />

      <button type="submit" disabled={loading}>
        {loading ? "Submitting..." : "Notify me"}
      </button>

      {message && (
        <p className="back-in-stock__success" role="status">
          {message}
        </p>
      )}

      {error && (
        <p className="back-in-stock__error" role="alert">
          {error}
        </p>
      )}
    </form>
  );
}

export default BackInStockForm;