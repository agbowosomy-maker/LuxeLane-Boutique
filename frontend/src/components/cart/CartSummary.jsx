import { useNavigate } from "react-router-dom";
import { formatCurrency } from "../../utils/formatCurrency";

import FreeDeliveryProgress from "./FreeDeliveryProgress";

import "../../styles/cart-summary.css";

export default function CartSummary({ cart, checkout = false }) {
  const navigate = useNavigate();

  return (
    <aside className="cart-summary">
      <h2>Order summary</h2>

      <FreeDeliveryProgress cart={cart} />

      <div className="cart-summary__row">
        <span>Subtotal ({cart.item_count} items)</span>
        <strong>{formatCurrency(Number(cart.subtotal))}</strong>
      </div>

      <div className="cart-summary__row">
        <span>Delivery</span>
        <span>Calculated at checkout</span>
      </div>

      <div className="cart-summary__divider" />

      <div className="cart-summary__row cart-summary__total">
        <span>Estimated total</span>
        <strong>{formatCurrency(Number(cart.subtotal))}</strong>
      </div>

      <button
        type="button"
        className="cart-summary__checkout"
        onClick={() => navigate("/checkout")}
        disabled={checkout || cart.item_count === 0}
      >
        Proceed to checkout
      </button>

      <p className="cart-summary__notice">
        Delivery fees, promotions and final totals are confirmed
        during checkout.
      </p>
    </aside>
  );
}