
import { useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { CheckCircle2 } from "lucide-react";

import api from "../services/api";
import "../styles/checkout-success.css";

export default function CheckoutSuccessPage() {
  const { reference } = useParams();
  const location = useLocation();

  const order = location.state?.order;
  const customerEmail = location.state?.email || "";

  const [email, setEmail] = useState(customerEmail);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handlePayment() {
    setLoading(true);
    setError("");

    try {
      const response = await api.post(
        "/payments/initialise/",
        {
          order_reference: reference,
          ...(!customerEmail ? { email } : {}),
        }
      );

      const checkoutUrl = response.data.authorization_url;

      if (!checkoutUrl) {
        throw new Error("Paystack did not return a checkout URL.");
      }

      window.location.assign(checkoutUrl);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        err.message ||
        "Unable to start payment. Please try again."
      );
      setLoading(false);
    }
  }

  return (
    <main className="checkout-success">
      <CheckCircle2 size={54} />

      <p className="checkout-success__eyebrow">
        ORDER CREATED
      </p>

      <h1>Your order is ready for payment.</h1>

      <p>
        Your order has been saved. Complete payment securely
        through Paystack to confirm your purchase.
      </p>

      <div className="checkout-success__reference">
        <span>Order reference</span>
        <strong>{reference}</strong>
      </div>

      {order && (
        <div className="checkout-success__total">
          <span>Order total</span>
          <strong>
            ₦{Number(order.total).toLocaleString("en-NG")}
          </strong>
        </div>
      )}

      {!customerEmail && (
        <label className="payment-email-field">
          Order email address
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="Enter the email used at checkout"
            required
          />
        </label>
      )}

      {error && (
        <p className="payment-error" role="alert">
          {error}
        </p>
      )}

      <button
        type="button"
        onClick={handlePayment}
        disabled={loading || (!customerEmail && !email.trim())}
      >
        {loading ? "Connecting to Paystack..." : "Pay securely"}
      </button>

      <Link to="/shop">Continue shopping</Link>
    </main>
  );
}
