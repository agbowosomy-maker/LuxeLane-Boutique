import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import {
  CheckCircle2,
  Clock3,
  XCircle,
} from "lucide-react";

import api from "../services/api";
import "../styles/payment-callback.css";

export default function PaymentCallbackPage() {
  const [searchParams] = useSearchParams();

  const reference = searchParams.get("reference");

  const [state, setState] = useState("VERIFYING");

  const [message, setMessage] = useState(
    "Checking your payment directly with Paystack..."
  );

  useEffect(() => {
    let active = true;

    async function verifyPayment() {
      if (!reference) {
        setState("ERROR");
        setMessage("Payment reference was not provided.");
        return;
      }

      try {
        const response = await api.post(
          "/payments/verify/",
          { reference }
        );

        if (!active) return;

        if (
          response.data?.payment_status === "PAID"
        ) {
          setState("SUCCESS");

          setMessage(
            response.data.message ||
              "Your payment has been verified."
          );
        } else {
          setState("PENDING");

          setMessage(
            response.data?.message ||
              "Paystack has not confirmed this payment yet. Please check again."
          );
        }
      } catch (error) {
        if (!active) return;

        setState("PENDING");

        setMessage(
          error.response?.data?.detail ||
            "We could not confirm your payment yet. Please check again."
        );
      }
    }

    verifyPayment();

    return () => {
      active = false;
    };
  }, [reference]);

  return (
    <main className="payment-callback">
      {state === "VERIFYING" && (
        <Clock3 size={54} />
      )}

      {state === "SUCCESS" && (
        <CheckCircle2 size={54} />
      )}

      {state === "PENDING" && (
        <Clock3 size={54} />
      )}

      {state === "ERROR" && (
        <XCircle size={54} />
      )}

      <p className="payment-callback__eyebrow">
        PAYMENT STATUS
      </p>

      <h1>
        {state === "SUCCESS"
          ? "Payment confirmed"
          : state === "VERIFYING"
            ? "Verifying payment"
            : state === "PENDING"
              ? "Payment not confirmed yet"
              : "Unable to verify payment"}
      </h1>

      <p>{message}</p>

      {reference && (
        <div className="payment-callback__reference">
          <span>Payment reference</span>
          <strong>{reference}</strong>
        </div>
      )}

      {state === "SUCCESS" ? (
        <Link to="/track-order">
          Continue to order tracking
        </Link>
      ) : (
        <Link to="/shop">
          Return to LuxeLane
        </Link>
      )}
    </main>
  );
}