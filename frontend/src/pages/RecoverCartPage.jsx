
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ShoppingBag, ArrowRight, Clock } from "lucide-react";

import {
  getRecoveryDetails,
  restoreRecoveredCart,
} from "../services/cartRecoveryService";

import { formatCurrency } from "../utils/formatCurrency";

import "../styles/recover-cart.css";

export default function RecoverCartPage() {
  const { token } = useParams();
  const navigate = useNavigate();

  const [recovery, setRecovery] = useState(null);
  const [loading, setLoading] = useState(true);
  const [restoring, setRestoring] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    getRecoveryDetails(token)
      .then((data) => {
        if (active) setRecovery(data);
      })
      .catch((err) => {
        if (active) {
          setError(
            err.response?.data?.detail ||
            "This recovery link is unavailable."
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [token]);

  const handleRestore = async () => {
    try {
      setRestoring(true);
      setError("");

      await restoreRecoveredCart(token);

      navigate("/bag");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "We could not restore your bag."
      );
    } finally {
      setRestoring(false);
    }
  };

  if (loading) {
    return (
      <main className="recover-state">
        Loading your saved bag...
      </main>
    );
  }

  if (error || !recovery) {
    return (
      <main className="recover-state">
        <h1>Saved bag unavailable</h1>
        <p>{error || "This recovery link is no longer valid."}</p>
        <Link to="/shop">Continue shopping</Link>
      </main>
    );
  }

  return (
    <main className="recover-page">
      <div className="recover-container">
        <div className="recover-icon">
          <ShoppingBag size={27} />
        </div>

        <span>LU X E L A N E / YOUR BAG</span>

        <h1>Your saved selection</h1>

        <p className="recover-intro">
          Here are the items from your saved bag.
          Review availability before returning to checkout.
        </p>

        <div className="recover-items">
          {recovery.items.map((item) => (
            <article key={`${item.product_id}-${item.variant_id || "none"}`}>
              <div>
                <strong>{item.product_name}</strong>
                {item.brand_name && <small>{item.brand_name}</small>}
                <small>Quantity: {item.quantity}</small>
              </div>

              <strong>{formatCurrency(item.line_total)}</strong>
            </article>
          ))}
        </div>

        <div className="recover-total">
          <span>Previous bag subtotal</span>
          <strong>{formatCurrency(recovery.subtotal)}</strong>
        </div>

        <div className="recover-notice">
          <Clock size={17} />
          <p>
            Prices and availability are checked again when
            your bag is restored.
          </p>
        </div>

        {error && <p className="recover-error">{error}</p>}

        <button
          onClick={handleRestore}
          disabled={restoring}
        >
          {restoring ? "Restoring..." : "Restore my bag"}
          <ArrowRight size={17} />
        </button>

        <Link className="recover-shop-link" to="/shop">
          Continue shopping instead
        </Link>
      </div>
    </main>
  );
}
