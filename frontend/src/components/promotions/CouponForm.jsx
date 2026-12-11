import { useState } from "react";
import { Tag, X } from "lucide-react";

import useCart from "../../hooks/useCart";

import "../../styles/coupon-form.css";

export default function CouponForm() {
  const {
    cart,
    applyCoupon,
    removeCoupon,
  } = useCart();

  const [code, setCode] = useState("");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleApply = async (event) => {
    event.preventDefault();

    if (!code.trim()) {
      setMessage("Enter a coupon code first.");
      return;
    }

    setSubmitting(true);
    setMessage("");

    const result = await applyCoupon(code.trim());

    setMessage(
      result.success
        ? "Your coupon has been applied."
        : result.message
    );

    if (result.success) {
      setCode("");
    }

    setSubmitting(false);
  };

  const handleRemove = async () => {
    const result = await removeCoupon();

    setMessage(
      result.success
        ? "Coupon removed."
        : "Unable to remove coupon."
    );
  };

  return (
    <section className="coupon-form">
      <h3>
        <Tag size={17} />
        Have a promo code?
      </h3>

      {cart.coupon_code ? (
        <div className="coupon-form__applied">
          <div>
            <strong>{cart.coupon_code}</strong>
            <span>Coupon applied successfully</span>
          </div>

          <button
            type="button"
            onClick={handleRemove}
            aria-label="Remove coupon"
          >
            <X size={18} />
          </button>
        </div>
      ) : (
        <form onSubmit={handleApply}>
          <input
            type="text"
            value={code}
            onChange={(event) =>
              setCode(event.target.value.toUpperCase())
            }
            placeholder="Enter promo code"
            maxLength={40}
            aria-label="Coupon code"
          />

          <button type="submit" disabled={submitting}>
            {submitting ? "Applying..." : "Apply"}
          </button>
        </form>
      )}

      {message && (
        <p className="coupon-form__message" role="status">
          {message}
        </p>
      )}
    </section>
  );
}