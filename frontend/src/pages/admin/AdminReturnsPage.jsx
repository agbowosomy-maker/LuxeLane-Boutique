import { useCallback, useEffect, useState } from "react";

import {
  RefreshCw,
  PackageCheck,
  ClipboardList,
} from "lucide-react";

import adminOrderService from "../../services/adminOrderService";
import "../../styles/admin-returns.css";


const readableStatus = (value) =>
  (value || "UNKNOWN").replaceAll("_", " ");


async function fetchReturnsList() {
  const response = await adminOrderService.getReturns();
  return response.data.results || response.data;
}


export default function AdminReturnsPage() {
  const [returns, setReturns] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadReturns = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const rows = await fetchReturnsList();
      setReturns(rows);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load return requests."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    Promise.resolve()
      .then(() => {
        if (!active) return null;
        setLoading(true);
        setError("");
        return fetchReturnsList();
      })
      .then((rows) => {
        if (!active || !rows) return;
        setReturns(rows);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err.response?.data?.detail ||
          "Unable to load return requests."
        );
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const updateReturn = async (returnId, data) => {
    setError("");

    try {
      await adminOrderService.updateReturn(
        returnId,
        data
      );

      await loadReturns();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update this return request."
      );
    }
  };

  return (
    <div className="admin-returns">

      <div className="admin-returns-heading">
        <div>
          <span>AFTER-SALES MANAGEMENT</span>
          <h1>Returns</h1>
          <p>
            Review and manage customer return requests.
          </p>
        </div>

        <button
          onClick={loadReturns}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="admin-returns-error">
          {error}
        </div>
      )}

      <section className="admin-returns-panel">
        <div className="admin-returns-panel-heading">
          <h2>Return requests</h2>
          <span>{returns.length} loaded requests</span>
        </div>

        {loading ? (
          <div className="admin-returns-empty">
            Loading return requests...
          </div>
        ) : returns.length ? (
          <div className="admin-returns-list">
            {returns.map((item) => (
              <article
                className="admin-return-card"
                key={item.id}
              >
                <div className="admin-return-card-heading">
                  <div>
                    <span>RETURN REQUEST</span>
                    <h3>#{item.id}</h3>
                  </div>

                  <strong className="admin-return-status">
                    {readableStatus(item.status)}
                  </strong>
                </div>

                <div className="admin-return-information">
                  <div>
                    <small>Order reference</small>
                    <strong>
                      {item.order_reference ||
                        item.order?.reference ||
                        "—"}
                    </strong>
                  </div>

                  <div>
                    <small>Customer</small>
                    <strong>
                      {item.customer_email ||
                        item.order?.email ||
                        "—"}
                    </strong>
                  </div>

                  <div>
                    <small>Reason</small>
                    <strong>
                      {item.reason || "Not provided"}
                    </strong>
                  </div>
                </div>

                {item.customer_note && (
                  <p className="admin-return-note">
                    {item.customer_note}
                  </p>
                )}

                {item.evidence && (
                  <a
                    className="admin-return-evidence"
                    href={item.evidence}
                    target="_blank"
                    rel="noreferrer"
                  >
                    View customer evidence
                  </a>
                )}

                <div className="admin-return-actions">
                  {item.status === "REQUESTED" && (
                    <>
                      <button
                        onClick={() =>
                          updateReturn(item.id, {
                            status: "APPROVED",
                          })
                        }
                      >
                        Approve request
                      </button>

                      <button
                        className="admin-return-reject"
                        onClick={() =>
                          updateReturn(item.id, {
                            status: "REJECTED",
                          })
                        }
                      >
                        Reject request
                      </button>
                    </>
                  )}
                </div>
              </article>
            ))}
          </div>
        ) : (
          <div className="admin-returns-empty">
            <ClipboardList size={30} />
            <p>No return requests have been submitted.</p>
          </div>
        )}
      </section>

      <section className="admin-returns-note">
        <PackageCheck size={21} />
        <div>
          <strong>Inventory inspection reminder</strong>
          <p>
            Approving a return does not automatically add stock.
            Received items must be inspected and marked
            restockable before inventory is increased.
          </p>
        </div>
      </section>

    </div>
  );
}