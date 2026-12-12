
import { useEffect, useState } from "react";
import api from "../../services/api";

import "../../styles/admin-abandoned-carts.css";

export default function AdminAbandonedCartsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/cart/admin/recovery-analytics/")
      .then((response) => setData(response.data))
      .catch((err) => {
        setError(
          err.response?.data?.detail ||
          "Unable to load recovery analytics."
        );
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <p>Loading recovery analytics...</p>;

  if (error) return <p>{error}</p>;

  if (!data) return null;

  const summary = data.summary;

  const recoveryRate = summary.total
    ? ((summary.recovered / summary.total) * 100).toFixed(1)
    : "0.0";

  return (
    <main className="admin-abandoned-carts">
      <header>
        <span>LUXELANE / ADMINISTRATION</span>
        <h1>Abandoned Cart Recovery</h1>
        <p>Monitor saved bags and recovery activity.</p>
      </header>

      <section className="abandoned-stat-grid">
        <article>
          <span>Total abandoned carts</span>
          <strong>{summary.total || 0}</strong>
        </article>

        <article>
          <span>Recovered carts</span>
          <strong>{summary.recovered || 0}</strong>
        </article>

        <article>
          <span>Open carts</span>
          <strong>{summary.open || 0}</strong>
        </article>

        <article>
          <span>Recovery rate</span>
          <strong>{recoveryRate}%</strong>
        </article>
      </section>

      <section className="abandoned-table-section">
        <h2>Recent activity</h2>

        <div className="abandoned-table-wrap">
          <table>
            <thead>
              <tr>
                <th>Email</th>
                <th>Previous subtotal</th>
                <th>Status</th>
                <th>Abandoned</th>
                <th>First reminder</th>
                <th>Second reminder</th>
              </tr>
            </thead>

            <tbody>
              {data.recent.map((item) => (
                <tr key={item.id}>
                  <td>{item.email}</td>
                  <td>
                    ₦{Number(item.subtotal_snapshot).toLocaleString("en-NG")}
                  </td>
                  <td>{item.status}</td>
                  <td>
                    {new Date(item.abandoned_at).toLocaleDateString("en-GB")}
                  </td>
                  <td>
                    {item.first_reminder_at
                      ? new Date(item.first_reminder_at).toLocaleString("en-GB")
                      : "Not sent"}
                  </td>
                  <td>
                    {item.second_reminder_at
                      ? new Date(item.second_reminder_at).toLocaleString("en-GB")
                      : "Not sent"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </main>
  );
}
