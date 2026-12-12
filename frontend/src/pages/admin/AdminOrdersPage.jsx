import { useCallback, useEffect, useState } from "react";
import { Search, RefreshCw, Eye } from "lucide-react";
import { Link } from "react-router-dom";

import adminOrderService from "../../services/adminOrderService";
import "../../styles/admin-orders.css";


const formatNaira = (value) =>
  new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));


const formatDate = (value) => {
  if (!value) return "—";

  return new Intl.DateTimeFormat("en-NG", {
    dateStyle: "medium",
  }).format(new Date(value));
};


const readableStatus = (value) =>
  (value || "UNKNOWN").replaceAll("_", " ");


export default function AdminOrdersPage() {
  const [orders, setOrders] = useState([]);
  const [search, setSearch] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [paymentFilter, setPaymentFilter] = useState("");

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadOrders = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await adminOrderService.getOrders({
        search: search || undefined,
        status: statusFilter || undefined,
        payment_status: paymentFilter || undefined,
        ordering: "-created_at",
      });

      setOrders(
        response.data.results || response.data
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load orders."
      );
    } finally {
      setLoading(false);
    }
  }, [search, statusFilter, paymentFilter]);

  useEffect(() => {
    const timer = setTimeout(loadOrders, 300);
    return () => clearTimeout(timer);
  }, [loadOrders]);

  return (
    <div className="admin-orders">

      <div className="admin-orders-heading">
        <div>
          <span>STORE OPERATIONS</span>
          <h1>Orders</h1>
          <p>
            Review customer orders and manage fulfilment.
          </p>
        </div>

        <button
          className="admin-orders-refresh"
          onClick={loadOrders}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      <div className="admin-orders-filters">
        <div className="admin-orders-search">
          <Search size={17} />

          <input
            placeholder="Search reference, customer or email..."
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
          />
        </div>

        <select
          value={statusFilter}
          onChange={(event) =>
            setStatusFilter(event.target.value)
          }
          aria-label="Filter by order status"
        >
          <option value="">All order statuses</option>
          <option value="PENDING_PAYMENT">Pending payment</option>
          <option value="PROCESSING">Processing</option>
          <option value="CONFIRMED">Confirmed</option>
          <option value="SHIPPED">Shipped</option>
          <option value="DELIVERED">Delivered</option>
          <option value="CANCELLED">Cancelled</option>
          <option value="REFUNDED">Refunded</option>
        </select>

        <select
          value={paymentFilter}
          onChange={(event) =>
            setPaymentFilter(event.target.value)
          }
          aria-label="Filter by payment status"
        >
          <option value="">All payment statuses</option>
          <option value="PENDING">Pending</option>
          <option value="PAID">Paid</option>
          <option value="FAILED">Failed</option>
          <option value="REFUNDED">Refunded</option>
        </select>
      </div>

      {error && (
        <div className="admin-orders-error">
          {error}
        </div>
      )}

      <section className="admin-orders-panel">
        <div className="admin-orders-panel-heading">
          <h2>Order records</h2>
          <span>{orders.length} loaded orders</span>
        </div>

        {loading ? (
          <div className="admin-orders-empty">
            Loading orders...
          </div>
        ) : orders.length ? (
          <div className="admin-orders-table-scroll">
            <table className="admin-orders-table">
              <thead>
                <tr>
                  <th>Order</th>
                  <th>Customer</th>
                  <th>Date</th>
                  <th>Total</th>
                  <th>Payment</th>
                  <th>Fulfilment</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {orders.map((order) => (
                  <tr key={order.reference}>
                    <td>
                      <strong>
                        {order.reference}
                      </strong>
                    </td>

                    <td>
                      <div className="admin-orders-customer">
                        <strong>
                          {order.customer_name ||
                            `${order.first_name || ""} ${order.last_name || ""}`.trim() ||
                            "Guest customer"}
                        </strong>
                        <small>{order.email}</small>
                      </div>
                    </td>

                    <td>{formatDate(order.created_at)}</td>

                    <td>{formatNaira(order.total)}</td>

                    <td>
                      <span
                        className={`admin-order-badge payment-${(
                          order.payment_status || ""
                        ).toLowerCase()}`}
                      >
                        {readableStatus(order.payment_status)}
                      </span>
                    </td>

                    <td>
                      <span
                        className={`admin-order-badge status-${(
                          order.status || ""
                        ).toLowerCase()}`}
                      >
                        {readableStatus(order.status)}
                      </span>
                    </td>

                    <td>
                      <Link
                        className="admin-orders-view"
                        to={`/admin/orders/${encodeURIComponent(order.reference)}`}
                      >
                        <Eye size={15} />
                        View
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="admin-orders-empty">
            No matching orders were found.
          </div>
        )}
      </section>
    </div>
  );
}