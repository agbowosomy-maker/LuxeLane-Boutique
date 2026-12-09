import { Minus, Plus, Trash2, Bookmark } from "lucide-react";

import useCart from "../../hooks/useCart";
import { formatCurrency } from "../../utils/formatCurrency";

import "../../styles/cart-item.css";

export default function CartItem({ item, compact = false }) {
  const {
    updateQuantity,
    removeItem,
    saveForLater,
  } = useCart();

  const price = Number(
    item.variant?.price_override ?? item.product_price
  );

  const stock = Number(item.available_stock ?? 0);

  const image = item.product_image;

  return (
    <article className={`cart-item ${compact ? "cart-item--compact" : ""}`}>
      <div className="cart-item__image">
        {image ? (
          <img src={image} alt={item.product_name} />
        ) : (
          <div className="cart-item__placeholder">
            LuxeLane
          </div>
        )}
      </div>

      <div className="cart-item__details">
        <a
          href={`/product/${item.product_slug}`}
          className="cart-item__name"
        >
          {item.product_name}
        </a>

        {item.variant_label && (
          <p className="cart-item__variant">
            {item.variant_label}
          </p>
        )}

        <p className="cart-item__price">
          {formatCurrency(price)}
        </p>

        {!compact && (
          <div className="cart-item__actions">
            <div className="cart-item__quantity">
              <button
                type="button"
                aria-label="Decrease quantity"
                disabled={item.quantity <= 1}
                onClick={() =>
                  updateQuantity(item.id, item.quantity - 1)
                }
              >
                <Minus size={14} />
              </button>

              <span>{item.quantity}</span>

              <button
                type="button"
                aria-label="Increase quantity"
                disabled={item.quantity >= stock}
                onClick={() =>
                  updateQuantity(item.id, item.quantity + 1)
                }
              >
                <Plus size={14} />
              </button>
            </div>

            <button
              type="button"
              className="cart-item__text-action"
              onClick={() => saveForLater(item.id)}
            >
              <Bookmark size={14} />
              Save for later
            </button>

            <button
              type="button"
              className="cart-item__remove"
              aria-label={`Remove ${item.product_name}`}
              onClick={() => removeItem(item.id)}
            >
              <Trash2 size={16} />
            </button>
          </div>
        )}

        {compact && (
          <p className="cart-item__quantity-label">
            Qty: {item.quantity}
          </p>
        )}
      </div>

      <div className="cart-item__total">
        {formatCurrency(price * item.quantity)}
      </div>
    </article>
  );
}