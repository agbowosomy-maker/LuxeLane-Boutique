
import { useState } from "react";
import { Mail } from "lucide-react";

import { updateRecoveryConsent } from "../services/cartRecoveryService";

import "../styles/cart-recovery-consent.css";

export default function CartRecoveryConsent() {
  const [email, setEmail] = useState("");
  const [consent, setConsent] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (event) => {
    event.preventDefault();

    setSaving(true);
    setMessage("");
    setError("");

    try {
      const result = await updateRecoveryConsent({
        email,
        consent,
      });

      setMessage(result.message);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update your preferences."
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <section className="recovery-consent">
      <div className="recovery-consent-heading">
        <Mail size={19} />
        <div>
          <h3>Bag reminders</h3>
          <p>
            Choose whether LuxeLane may email you a reminder
            if you leave items in your bag.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit}>
        <label>
          Email address
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="you@example.com"
            required
          />
        </label>

        <label className="recovery-consent-checkbox">
          <input
            type="checkbox"
            checked={consent}
            onChange={(event) => setConsent(event.target.checked)}
          />
          <span>
            I agree to receive abandoned-bag reminder emails.
            I understand I can disable them at any time.
          </span>
        </label>

        <button type="submit" disabled={saving}>
          {saving ? "Saving..." : "Save preferences"}
        </button>
      </form>

      {message && <p className="recovery-consent-success">{message}</p>}
      {error && <p className="recovery-consent-error">{error}</p>}
    </section>
  );
}
