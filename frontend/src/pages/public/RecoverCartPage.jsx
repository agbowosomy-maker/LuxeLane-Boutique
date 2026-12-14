import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { AlertCircle, ShoppingBag } from "lucide-react";
import { useAuth } from "../../hooks/useAuth";
import {
  getRecoveryDetails,
  restoreRecoveredCart,
} from "../../services/cartRecoveryService";

import "../../styles/recover-cart.css";

function formatPrice(value) {
  const amount = Number(value || 0);

  return new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 2,
  }).format(amount);
}

export default function RecoverCartPage() {
  const { token } = useParams();
  const navigate = useNavigate();
  const { isAuthenticated, loading: authLoading } = useAuth();

  const [details, setDetails] = useState(null);
  const [loading, setLoading] = useState(true);
  const [restoring, setRestoring] = useState(false);
  const [error, setError] = useState("");
  const [requiresLogin, setRequiresLogin] = useState(false);

  useEffect(() => {
    if (authLoading) return;

    let active = true;

    async function loadRecovery() {
      setLoading(true);
      setError("");
      setRequiresLogin(false);

      try {
        const data = await getRecoveryDetails(token);

        if (active) setDetails(data);
      } catch (err) {
        if (!active) return;

        const status = err.response?.status;

        if (status === 403 && err.response?.data?.authentication_required) {
          setRequiresLogin(true);
          setError(
            err.response.data.detail ||
              "Please sign in to the account associated with this bag."
          );
        } else if (status === 410) {
          setError("This saved-bag link has expired.");
        } else if (status === 404) {
          setError("This saved-bag link could not be found.");
        } else {
          setError(
            err.response?.data?.detail ||
              "We couldn't load your saved bag. Please try again."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadRecovery();

    return () => {
      active = false;
    };
  }, [token, authLoading, isAuthenticated]);

  async function handleRestore() {
    setRestoring(true);
    setError("");

    try {
      await restoreRecoveredCart(token);
      navigate("/bag", {
        replace: true,
        state: { recovered: true },
      });
    } catch (err) {
      const status = err.response?.status;

      if (status === 403) {
        setRequiresLogin(true);
        setError(
          err.response?.data?.detail ||
            "Sign in to the account associated with this bag."
        );
      } else if (status === 410) {
        setError("This saved-bag link has expired.");
      } else {
        setError(
          err.response?.data?.detail ||
            "We couldn't restore your bag. Please try again."
        );
      }
    } finally {
      setRestoring(false);
    }
  }

  if (loading || authLoading) {
    return (
      <main className="recover-cart-page">
        <p className="recover-cart-loading">Loading your saved bag...</p>
      </main>
    );
  }

  return (
    <main className="recover-cart-page">
      <section className="recover-cart-card">
        <div className="recover-cart-icon">
          {error ? (
            <AlertCircle size={30} />
          ) : (
            <ShoppingBag size={30} />
          )}
        </div>

        <span className="recover-cart-eyebrow">YOUR LUXELANE SELECTION</span>

        <h1>Recover your shopping bag</h1>

        {error ? (
          <>
            <p className="recover-cart-error" role="alert">
              {error}
            </p>

            {requiresLogin ? (
              <Link
                className="recover-cart-primary"
                to="/login"
                state={{ from: `/recover-cart/${token}` }}
              >
                Sign in to continue
              </Link>
            ) : (
              <Link className="recover-cart-primary" to="/shop">
                Explore the collection
              </Link>
            )}
          </>
        ) : details ? (
          <>
            <p className="recover-cart-description">
              Your saved selection is ready. Review the items below and
              restore them to your shopping bag.
            </p>

            <div className="recover-cart-items">
              {(details.items || []).map((item, index) => (
                <article
                  className="recover-cart-item"
                  key={item.id || item.product_id || index}
                >
                  <div>
                    <strong>
                      {item.product_name ||
                        item.name ||
                        item.product?.name ||
                        "Saved product"}
                    </strong>

                    <span>
                      Quantity: {item.quantity || 1}
                    </span>
                  </div>

                  <span>
                    {formatPrice(
                      item.line_total ??
                        item.total ??
                        item.price
                    )}
                  </span>
                </article>
              ))}
            </div>

            <div className="recover-cart-total">
              <span>Saved subtotal</span>
              <strong>{formatPrice(details.subtotal)}</strong>
            </div>

            <button
              type="button"
              className="recover-cart-primary"
              onClick={handleRestore}
              disabled={restoring}
            >
              {restoring ? "Restoring your bag..." : "Restore my bag"}
            </button>

            <p className="recover-cart-note">
              Product availability and final prices are confirmed when
              your bag is restored and you proceed to checkout.
            </p>
          </>
        ) : null}

        <Link className="recover-cart-secondary" to="/shop">
          Continue shopping
        </Link>
      </section>
    </main>
  );
}