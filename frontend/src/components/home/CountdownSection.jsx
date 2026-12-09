import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

function getTimeLeft(target) {
  const difference = target - Date.now();

  if (difference <= 0) return null;

  return {
    days: Math.floor(difference / (1000 * 60 * 60 * 24)),
    hours: Math.floor((difference / (1000 * 60 * 60)) % 24),
    minutes: Math.floor((difference / (1000 * 60)) % 60),
    seconds: Math.floor((difference / 1000) % 60),
  };
}

function CountdownSection() {
  const campaignDate = import.meta.env.VITE_CAMPAIGN_END_AT;
  const target = campaignDate ? new Date(campaignDate).getTime() : NaN;

  const [timeLeft, setTimeLeft] = useState(() =>
    Number.isFinite(target) ? getTimeLeft(target) : null
  );

  useEffect(() => {
    if (!Number.isFinite(target)) return;

    const update = () => setTimeLeft(getTimeLeft(target));
    update();

    const timer = window.setInterval(update, 1000);
    return () => window.clearInterval(timer);
  }, [target]);

  if (!Number.isFinite(target)) return null;

  return (
    <section className="countdown-section">
      <div className="countdown-section__content">
        <span className="eyebrow">A LITTLE SOMETHING SPECIAL</span>
        <h2>Good finds don't wait.</h2>
        <p>
          Explore the current LuxeLane campaign before it comes to an end.
        </p>

        {timeLeft ? (
          <div className="countdown-timer">
            {Object.entries(timeLeft).map(([unit, value]) => (
              <div className="countdown-timer__unit" key={unit}>
                <strong>{String(value).padStart(2, "0")}</strong>
                <span>{unit}</span>
              </div>
            ))}
          </div>
        ) : (
          <p className="countdown-section__ended">
            This campaign has ended. Discover the latest collection.
          </p>
        )}

        <Link to="/shop" className="button button--dark">
          Explore the edit
        </Link>
      </div>
    </section>
  );
}

export default CountdownSection;