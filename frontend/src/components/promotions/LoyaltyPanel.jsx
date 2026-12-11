import { useEffect, useState } from "react";
import { Award, Sparkles } from "lucide-react";

import api from "../../services/api";
import useCart from "../../hooks/useCart";
import { formatCurrency } from "../../utils/formatCurrency";

import "../../styles/loyalty-panel.css";

export default function LoyaltyPanel() {
  const { cart, redeemPoints } = useCart();

  const [account, setAccount] = useState(null);
  const [draftPoints, setDraftPoints] = useState(null);
  const [message, setMessage] = useState("");
  const [saving, setSaving] = useState(false);

  const points = draftPoints ?? String(cart.points_to_redeem || 0);

  useEffect(() => {
    let active = true;

    api.get("/loyalty/")
      .then((response) => {
        if (active) {
          setAccount(response.data);
        }
      })
      .catch(() => {
        if (active) {
          setAccount(null);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  if (!account) {
    return (
      <section className="loyalty-panel">
        <Award size={22} />
        <h3>LuxeLane Rewards</h3>
        <p>
          Sign in to view your rewards balance and redeem points.
        </p>
      </section>
    );
  }

  const handleRedeem = async () => {
    const amount = Number(points);

    if (!Number.isInteger(amount) || amount < 0) {
      setMessage("Enter a valid whole number of points.");
      return;
    }

    setSaving(true);
    setMessage("");

    const result = await redeemPoints(amount);

    if (result.success) {
      setDraftPoints(null);
      setMessage("Your rewards selection has been updated.");
    } else {
      setMessage(result.message);
    }

    setSaving(false);
  };

  const clearPoints = async () => {
    setSaving(true);
    setMessage("");

    const result = await redeemPoints(0);

    if (result.success) {
      setDraftPoints(null);
      setMessage("Rewards removed from your bag.");
    } else {
      setMessage(result.message);
    }

    setSaving(false);
  };

  return (
    <section className="loyalty-panel">
      <div className="loyalty-panel__heading">
        <Award size={23} />
        <div>
          <span>LUXELANE REWARDS</span>
          <h3>Your rewards balance</h3>
        </div>
      </div>

      <div className="loyalty-panel__balance">
        <strong>{account.points_balance}</strong>
        <span>available points</span>
      </div>

      <p className="loyalty-panel__value">
        Your points are worth{" "}
        {formatCurrency(account.points_balance * 10)}
        {" "}in potential rewards.
      </p>

      <div className="loyalty-panel__input">
        <label htmlFor="redeem-points">
          Points to redeem
        </label>

        <input
          id="redeem-points"
          type="number"
          min="0"
          max={account.points_balance}
          step="1"
          value={points}
          onChange={(event) => setDraftPoints(event.target.value)}
        />
      </div>

      <div className="loyalty-panel__actions">
        <button
          type="button"
          onClick={handleRedeem}
          disabled={saving}
        >
          {saving ? "Updating..." : "Apply points"}
        </button>

        <button
          type="button"
          onClick={clearPoints}
          disabled={saving}
        >
          Remove
        </button>
      </div>

      {message && (
        <p role="status">{message}</p>
      )}

      <div className="loyalty-panel__note">
        <Sparkles size={15} />
        Earn 1 point for every ₦1,000 spent on eligible completed purchases.
      </div>
    </section>
  );
}
