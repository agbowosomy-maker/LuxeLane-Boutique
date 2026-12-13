import { useEffect, useState } from "react";

import {
  enableAnalytics,
  disableAnalytics,
} from "../../services/analytics";

import "../../styles/analytics-consent.css";

const STORAGE_KEY = "luxelane-analytics-consent";

function AnalyticsConsent() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const savedChoice = localStorage.getItem(STORAGE_KEY);

    if (savedChoice === "accepted") {
      enableAnalytics();
    } else if (savedChoice === "rejected") {
      disableAnalytics();
    } else {
      // Fix: Defer the setState to avoid synchronous cascading render warnings
      setTimeout(() => setVisible(true), 0);
    }
  }, []);

  // Listen for the "reopen" event from the footer
  useEffect(() => {
    function reopenPreferences() {
      setVisible(true);
    }

    window.addEventListener(
      "luxelane:open-analytics-preferences",
      reopenPreferences
    );

    return () => {
      window.removeEventListener(
        "luxelane:open-analytics-preferences",
        reopenPreferences
      );
    };
  }, []);

  function acceptAnalytics() {
    localStorage.setItem(STORAGE_KEY, "accepted");
    enableAnalytics();
    setVisible(false);
  }

  function rejectAnalytics() {
    localStorage.setItem(STORAGE_KEY, "rejected");
    disableAnalytics();
    setVisible(false);
  }

  if (!visible) return null;

  return (
    <aside
      className="analytics-consent"
      aria-label="Analytics preferences"
    >
      <div className="analytics-consent__content">
        <div>
          <h2>Your privacy matters</h2>

          <p>
            LuxeLane uses essential technologies to operate
            the store. With your permission, we also use
            analytics to understand how visitors use our
            website and improve their shopping experience.
          </p>

          <p>
            You can accept or reject optional analytics.
            You can review our Privacy Policy for more
            information.
          </p>
        </div>

        <div className="analytics-consent__actions">
          <button
            type="button"
            className="analytics-consent__accept"
            onClick={acceptAnalytics}
          >
            Accept analytics
          </button>

          <button
            type="button"
            className="analytics-consent__reject"
            onClick={rejectAnalytics}
          >
            Reject optional analytics
          </button>
        </div>
      </div>
    </aside>
  );
}

export default AnalyticsConsent;