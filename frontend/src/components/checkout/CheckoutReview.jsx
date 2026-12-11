
import { formatCurrency } from "../../utils/formatCurrency";
import "../../styles/checkout-review.css";

export default function CheckoutReview({
  cart,
  deliveryMethod,
  loading,
}) {
  const items = cart?.items || [];

  const subtotal = Number(cart?.subtotal || 0);
  const couponDiscount = Number(cart?.coupon_discount || 0);
  const pointsDiscount = Number(cart?.points_discount || 0);
  const giftWrapFee = Number(cart?.gift_wrap_fee || 0);

  const deliveryFees = {
    STANDARD: 2500,
    EXPRESS: 5000,
    PICKUP: 0,
  };

  const deliveryFee = deliveryFees[deliveryMethod] ?? 0;

  const estimatedTotal =
    Number(cart?.estimated_total || 0) +
    deliveryFee;

  return (
    <aside className="checkout-review">
      <h2>Order summary</h2>

      <div className="checkout-review__items">
        {items
          .filter((item) => !item.saved_for_later)
          .map((item) => (
            <div
              className="checkout-review__item"
              key={item.id}
            >
              <div>
                <strong>
                  {item.product?.name || item.product_name}
                </strong>
                <small>Quantity: {item.quantity}</small>
              </div>

              <span>
                {formatCurrency(
                  Number(item.line_total || 0)
                )}
              </span>
            </div>
          ))}
      </div>

      <div className="checkout-review__line">
        <span>Subtotal</span>
        <span>{formatCurrency(subtotal)}</span>
      </div>

      {couponDiscount > 0 && (
        <div className="checkout-review__line">
          <span>Coupon discount</span>
          <span>
            -{formatCurrency(couponDiscount)}
          </span>
        </div>
      )}

      {pointsDiscount > 0 && (
        <div className="checkout-review__line">
          <span>Loyalty discount</span>
          <span>
            -{formatCurrency(pointsDiscount)}
          </span>
        </div>
      )}

      <div className="checkout-review__line">
        <span>Gift wrapping</span>
        <span>{formatCurrency(giftWrapFee)}</span>
      </div>

      <div className="checkout-review__line">
        <span>Delivery</span>
        <span>{formatCurrency(deliveryFee)}</span>
      </div>

      <div className="checkout-review__total">
        <strong>Estimated total</strong>
        <strong>{formatCurrency(estimatedTotal)}</strong>
      </div>

      <button
        type="submit"
        className="checkout-submit"
        disabled={loading || items.length === 0}
      >
        {loading ? "Creating your order..." : "Continue to payment"}
      </button>

      <p className="checkout-review__note">
        Your order will be created first. Payment will be
        completed securely in the next step.
      </p>
    </aside>
  );
}
