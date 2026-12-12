
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import { getMyReturns } from "../services/returnService";

import "../styles/my-returns.css";

export default function MyReturnsPage() {
  const [returns, setReturns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getMyReturns()
      .then(setReturns)
      .catch((err) => {
        setError(
          err.response?.data?.detail ||
          "Unable to load your return requests."
        );
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return <main className="my-returns-state">Loading requests...</main>;
  }

  if (error) {
    return <main className="my-returns-state">{error}</main>;
  }

  return (
    <main className="my-returns-page">
      <div className="my-returns-container">
        <header>
          <span>CUSTOMER CARE</span>
          <h1>My Returns & Exchanges</h1>
          <p>Follow the progress of your customer service requests.</p>
        </header>

        {returns.length === 0 ? (
          <section className="returns-empty">
            <h2>No return requests yet</h2>
            <p>
              Your submitted return and exchange requests
              will appear here.
            </p>
            <Link to="/account/orders">View my orders</Link>
          </section>
        ) : (
          <div className="returns-list">
            {returns.map((item) => (
              <article className="return-history-card" key={item.reference}>
                <div>
                  <span>Request reference</span>
                  <strong>{item.reference}</strong>
                </div>

                <div>
                  <span>Request type</span>
                  <strong>{item.request_type}</strong>
                </div>

                <div>
                  <span>Status</span>
                  <strong>{item.status.replaceAll("_", " ")}</strong>
                </div>

                <div>
                  <span>Submitted</span>
                  <strong>
                    {new Date(item.created_at).toLocaleDateString("en-GB")}
                  </strong>
                </div>

                <Link to={`/account/returns/${item.reference}`}>
                  View request
                </Link>
              </article>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
