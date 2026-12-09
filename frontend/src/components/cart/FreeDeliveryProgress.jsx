import "../../styles/free-delivery-progress.css";

import { formatCurrency } from "../../utils/formatCurrency";

export default function FreeDeliveryProgress({ cart }) {
  const threshold = Number(cart.free_delivery_threshold || 0);
  const remaining = Number(
    cart.remaining_for_free_delivery || 0
  );
  const progress = Number(cart.free_delivery_progress || 0);

  const qualified = remaining <= 0;

  return (
    <section className="free-delivery">
      <p className="free-delivery__message">
        {qualified
          ? "You've unlocked free delivery!"
          : `You're ${formatCurrency(remaining)} away from free delivery.`}
      </p>

      <div
        className="free-delivery__track"
        role="progressbar"
        aria-valuenow={progress}
        aria-valuemin="0"
        aria-valuemax="100"
        aria-label="Free delivery progress"
      >
        <div
          className="free-delivery__fill"
          style={{ width: `${progress}%` }}
        />
      </div>

      <span className="free-delivery__note">
        Free delivery on qualifying orders over{" "}
        {formatCurrency(threshold)}.
      </span>
    </section>
  );
}