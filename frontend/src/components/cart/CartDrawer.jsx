import { X, ShoppingBag } from "lucide-react";
import { Link } from "react-router-dom";

import useCart from "../../hooks/useCart";
import CartItem from "./CartItem";
import CartSummary from "./CartSummary";

import "../../styles/cart-drawer.css";

export default function CartDrawer() {
  const {
    cart,
    drawerOpen,
    closeDrawer,
    loading,
  } = useCart();

  if (!drawerOpen) return null;

  return (
    <div
      className="cart-drawer__overlay"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) {
          closeDrawer();
        }
      }}
    >
      <aside
        className="cart-drawer"
        role="dialog"
        aria-modal="true"
        aria-label="Your shopping bag"
      >
        <header className="cart-drawer__header">
          <div>
            <h2>Your bag</h2>
            <p>{cart.item_count} item(s)</p>
          </div>

          <button
            type="button"
            onClick={closeDrawer}
            aria-label="Close shopping bag"
          >
            <X size={21} />
          </button>
        </header>

        <div className="cart-drawer__body">
          {loading ? (
            <p>Loading your bag...</p>
          ) : cart.items.length === 0 ? (
            <div className="cart-drawer__empty">
              <ShoppingBag size={34} />
              <h3>Your bag is waiting</h3>
              <p>Discover something you'll love.</p>
              <Link to="/shop" onClick={closeDrawer}>
                Explore the collection
              </Link>
            </div>
          ) : (
            cart.items.map((item) => (
              <CartItem key={item.id} item={item} compact />
            ))
          )}
        </div>

        {cart.items.length > 0 && (
          <footer className="cart-drawer__footer">
            <CartSummary cart={cart} checkout />
            <Link
              to="/bag"
              className="cart-drawer__view-bag"
              onClick={closeDrawer}
            >
              View full bag
            </Link>
          </footer>
        )}
      </aside>
    </div>
  );
}