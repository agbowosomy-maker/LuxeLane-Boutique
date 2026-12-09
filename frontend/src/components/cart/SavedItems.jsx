import { Bookmark } from "lucide-react";

import CartItem from "./CartItem";
import useCart from "../../hooks/useCart";

import "../../styles/saved-items.css";

export default function SavedItems() {
  const { cart, moveToBag, removeItem } = useCart();

  if (!cart.saved_items?.length) {
    return null;
  }

  return (
    <section className="saved-items">
      <h2>
        <Bookmark size={18} />
        Saved for later ({cart.saved_items.length})
      </h2>

      <div className="saved-items__list">
        {cart.saved_items.map((item) => (
          <div key={item.id} className="saved-items__item">
            <CartItem item={item} compact />

            <div className="saved-items__actions">
              <button
                type="button"
                onClick={() => moveToBag(item.id)}
              >
                Move to bag
              </button>

              <button
                type="button"
                onClick={() => removeItem(item.id)}
              >
                Remove
              </button>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}