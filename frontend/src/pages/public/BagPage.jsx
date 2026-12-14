import { Link, useLocation } from "react-router-dom";
import { ShoppingBag, CheckCircle2 } from "lucide-react";

import useCart from "../../hooks/useCart";
import CartItem from "../../components/cart/CartItem";
import CartSummary from "../../components/cart/CartSummary";
import SavedItems from "../../components/cart/SavedItems";
import CouponForm from "../../components/promotions/CouponForm";
import GiftOptions from "../../components/promotions/GiftOptions";
import LoyaltyPanel from "../../components/promotions/LoyaltyPanel";
import CartRecoveryConsent from "../../components/CartRecoveryConsent";

import "../../styles/bag-page.css";

export default function BagPage() {
  const { cart, loading, error, syncCart } = useCart();
  const location = useLocation();

  if (loading) {
    return (
      <main className="bag-page">
        <p className="bag-page__loading">
          Loading your shopping bag...
        </p>
      </main>
    );
  }

  return (
    <main className="bag-page">
      <div className="bag-page__heading">
        <div>
          <span className="bag-page__eyebrow">YOUR SELECTION</span>
          <h1>Shopping bag</h1>
          <p>{cart.item_count} item(s) in your bag</p>
        </div>

        <Link to="/shop">Continue shopping</Link>
      </div>

      {location.state?.recovered && (
        <div className="bag-page__recovered" role="status">
          <CheckCircle2 size={19} />
          Your saved shopping bag has been restored.
        </div>
      )}

      {error && (
        <div className="bag-page__error" role="alert">
          {error}
          <button type="button" onClick={syncCart}>
            Try again
          </button>
        </div>
      )}

      {cart.items.length === 0 ? (
        <section className="bag-page__empty">
          <ShoppingBag size={42} strokeWidth={1.3} />
          <h2>Your bag is currently empty</h2>
          <p>
            Your next favourite find might be waiting in our collection.
          </p>
          <Link to="/shop">Discover the collection</Link>
        </section>
      ) : (
        <>
          <div className="bag-page__layout">
            <section className="bag-page__items">
              <div className="bag-page__items-heading">
                <h2>Your items</h2>
                <span>{cart.item_count} item(s)</span>
              </div>

              {cart.items.map((item) => (
                <CartItem key={item.id} item={item} />
              ))}
            </section>

            <CartSummary cart={cart} />
          </div>

          <div className="bag-page__promotions">
            <CouponForm />
            <LoyaltyPanel />
            <GiftOptions />
          </div>

          <SavedItems />

          <div className="bag-page__recovery">
            <CartRecoveryConsent />
          </div>
        </>
      )}
    </main>
  );
}