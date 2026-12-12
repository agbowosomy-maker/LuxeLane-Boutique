import { useEffect, useState } from "react";

import {
  getAdminReturns,
  updateReturnRequest,
} from "../../services/returnService";

import "../../styles/admin-returns.css";

const STATUSES = [
  "SUBMITTED",
  "UNDER_REVIEW",
  "APPROVED",
  "REJECTED",
  "ITEM_RECEIVED",
  "COMPLETED",
  "CANCELLED",
];

export default function AdminReturnsPage() {
  const [returns, setReturns] = useState([]);
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState("");

  const refreshReturns = async () => {
    try {
      setLoading(true);
      const data = await getAdminReturns(filter);
      setReturns(data.results || data);
      setError("");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load return requests."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let isMounted = true;

    const fetchInitialReturns = async () => {
      try {
        const data = await getAdminReturns(filter);
        if (isMounted) {
          setReturns(data.results || data);
          setError("");
        }
      } catch (err) {
        if (isMounted) {
          setError(
            err.response?.data?.detail ||
            "Unable to load return requests."
          );
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    };

    fetchInitialReturns();

    return () => {
      isMounted = false;
    };
  }, [filter]);

  const handleFilterChange = (event) => {
    setLoading(true);
    setFilter(event.target.value);
  };

  const handleStatusChange = async (reference, newStatus) => {
    const note = window.prompt("Add an administrative note:");

    if (note === null) return;

    try {
      setSaving(reference);

      await updateReturnRequest(reference, {
        status: newStatus,
        admin_note: note,
      });

      await refreshReturns();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update this request."
      );
    } finally {
      setSaving("");
    }
  };

  return (
    <main className="admin-returns">
      <header>
        <span>LU X E L A N E / ADMINISTRATION</span>
        <h1>Returns & Exchanges</h1>
        <p>Review customer return and exchange requests.</p>
      </header>

      <div className="admin-return-toolbar">
        <label>
          Filter requests
          <select
            value={filter}
            onChange={handleFilterChange}
          >
            <option value="">All requests</option>
            {STATUSES.map((item) => (
              <option key={item} value={item}>
                {item.replaceAll("_", " ")}
              </option>
            ))}
          </select>
        </label>

        <button onClick={refreshReturns}>Refresh</button>
      </div>

      {error && <p className="admin-return-error">{error}</p>}

      {loading ? (
        <p>Loading requests...</p>
      ) : returns.length === 0 ? (
        <p>No requests found.</p>
      ) : (
        <div className="admin-return-list">
          {returns.map((item) => {
            const nextStatuses = {
              SUBMITTED: ["UNDER_REVIEW", "APPROVED", "REJECTED"],
              UNDER_REVIEW: ["APPROVED", "REJECTED"],
              APPROVED: ["ITEM_RECEIVED", "CANCELLED"],
              ITEM_RECEIVED: ["COMPLETED"],
            };

            return (
              <article key={item.reference}>
                <div>
                  <span>Request</span>
                  <strong>{item.reference}</strong>
                </div>

                <div>
                  <span>Order</span>
                  <strong>{item.order}</strong>
                </div>

                <div>
                  <span>Customer</span>
                  <strong>{item.customer_email}</strong>
                </div>

                <div>
                  <span>Type</span>
                  <strong>{item.request_type}</strong>
                </div>

                <div>
                  <span>Current status</span>
                  <strong>{item.status.replaceAll("_", " ")}</strong>
                </div>

                <div className="admin-return-actions">
                  {(nextStatuses[item.status] || []).map((next) => (
                    <button
                      key={next}
                      disabled={saving === item.reference}
                      onClick={() =>
                        handleStatusChange(item.reference, next)
                      }
                    >
                      {next.replaceAll("_", " ")}
                    </button>
                  ))}
                </div>
              </article>
            );
          })}
        </div>
      )}
    </main>
  );
}
