import { useState } from "react";
import { Gift } from "lucide-react";

import useCart from "../../hooks/useCart";
import { formatCurrency } from "../../utils/formatCurrency";

import "../../styles/gift-options.css";

export default function GiftOptions() {
  const { cart, updateGiftOptions } = useCart();

  // Track user edits only (null = use current value from cart)
  const [draftEnabled, setDraftEnabled] = useState(null);
  const [draftMessage, setDraftMessage] = useState(null);

  const [feedback, setFeedback] = useState("");
  const [saving, setSaving] = useState(false);

  const enabled = draftEnabled ?? Boolean(cart.gift_wrap);
  const message = draftMessage ?? (cart.gift_message || "");

  const saveOptions = async () => {
    setSaving(true);
    setFeedback("");

    const result = await updateGiftOptions(
      enabled,
      enabled ? message : ""
    );

    if (result.success) {
      // Clear local drafts so the component reads fresh values from cart
      setDraftEnabled(null);
      setDraftMessage(null);
      setFeedback("Gift options saved.");
    } else {
      setFeedback(result.message);
    }

    setSaving(false);
  };

  return (
    <section className="gift-options">
      <h3>
        <Gift size={18} />
        Make it a gift
      </h3>

      <label className="gift-options__toggle">
        <input
          type="checkbox"
          checked={enabled}
          onChange={(event) =>
            setDraftEnabled(event.target.checked)
          }
        />

        <span>
          Add gift wrapping
          <strong>
            {formatCurrency(2000)}
          </strong>
        </span>
      </label>

      {enabled && (
        <div className="gift-options__message">
          <label htmlFor="gift-message">
            Add a gift message
          </label>

          <textarea
            id="gift-message"
            value={message}
            onChange={(event) =>
              setDraftMessage(event.target.value.slice(0, 300))
            }
            placeholder="Write a little message..."
            rows={4}
            maxLength={300}
          />

          <span>{message.length}/300 characters</span>
        </div>
      )}

      <button
        type="button"
        className="gift-options__save"
        onClick={saveOptions}
        disabled={saving}
      >
        {saving ? "Saving..." : "Save gift options"}
      </button>

      {feedback && (
        <p role="status">{feedback}</p>
      )}
    </section>
  );
}
