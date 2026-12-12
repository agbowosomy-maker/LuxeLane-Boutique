import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, RefreshCw } from "lucide-react";

import { adminService } from "../../services/adminService";
import AdminStatCard from "../../components/admin/AdminStatCard";

import "../../styles/admin-dashboard.css";

function formatNaira(value) {
  return new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));
}

function formatDate(value) {
  if (!value) return "—";

  return new Intl.DateTimeFormat("en-NG", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export default function AdminDashboardPage() {
  const [overview, setOverview] = useState(null);
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    setLoading(true);
    setError("");

    try {
      const [overviewData, orderData] = await Promise.all([
        adminService.getOverview(),
        adminService.getRecentOrders(),
      ]);

      setOverview(overviewData);
      setOrders(orderData.results ?? []);
    } catch {
      setError(
        "Unable to load the dashboard. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    let isMounted = true;

    async function fetchInitialDashboard() {
      try {
        const [overviewData, orderData] = await Promise.all([
          adminService.getOverview(),
          adminService.getRecentOrders(),
        ]);

        if (isMounted) {
          setOverview(overviewData);
          setOrders(orderData.results ?? []);
          setError("");
        }
      } catch {
        if (isMounted) {
          setError(
            "Unable to load the dashboard. Please try again."
          );
        }
      } finally {
        if (isMounted) {
          setLoading(false);
        }
      }
    }

    fetchInitialDashboard();

    return () => {
      isMounted = false;
    };
  }, []);

  if (loading && !overview) {
    return (
      <div className="admin-dashboard__loading">
        <RefreshCw size={22} className="admin-spinner" />
        <p>Loading store overview...</p>
      </div>
    );
  }

  if (error && !overview) {
    return (
      <div className="admin-dashboard__error">
        <h2>Dashboard unavailable</h2>
        <p>{error}</p>

        <button type="button" onClick={loadDashboard}>
          Try again
        </button>
      </div>
    );
  }

  return (
    <div className="admin-dashboard">
      <section className="admin-dashboard__heading">
        <div>
          <span>STORE OVERVIEW</span>
          <h1>Dashboard</h1>
          <p>
            Here's an overview of your LuxeLane store.
          </p>
        </div>

        <button
          type="button"
          className="admin-dashboard__refresh"
          onClick={loadDashboard}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </section>

      {error && (
        <div className="admin-dashboard__inline-error" role="alert">
          {error}
        </div>
      )}

      {overview && (
        <>
          <section className="admin-dashboard__stats">
            <AdminStatCard
              type="customers"
              label="Total customers"
              value={overview.total_customers.toLocaleString()}
              description="Registered customer accounts"
            />

            <AdminStatCard
              type="products"
              label="Total products"
              value={overview.total_products.toLocaleString()}
              description="Products in the catalogue"
            />

            <AdminStatCard
              type="orders"
              label="Total orders"
              value={overview.total_orders.toLocaleString()}
              description="All recorded orders"
            />

            <AdminStatCard
              type="pending"
              label="Pending orders"
              value={overview.pending_orders.toLocaleString()}
              description="Awaiting payment"
            />

            <AdminStatCard
              type="revenue"
              label="Paid order revenue"
              value={formatNaira(overview.total_revenue)}
              description="Gross paid order totals"
            />
          </section>

          <section className="admin-dashboard__orders">
            <div className="admin-dashboard__section-heading">
              <div>
                <span>STORE ACTIVITY</span>
                <h2>Recent orders</h2>
              </div>

              <Link to="/admin/orders">
                View all orders <ArrowRight size={15} />
              </Link>
            </div>

            {orders.length === 0 ? (
              <div className="admin-dashboard__empty">
                <h3>No orders yet</h3>
                <p>
                  New customer orders will appear here.
                </p>
              </div>
            ) : (
              <div className="admin-dashboard__table-wrap">
                <table className="admin-dashboard__table">
                  <thead>
                    <tr>
                      <th>Order reference</th>
                      <th>Customer</th>
                      <th>Date</th>
                      <th>Items</th>
                      <th>Total</th>
                      <th>Payment</th>
                      <th>Status</th>
                    </tr>
                  </thead>

                  <tbody>
                    {orders.map((order) => (
                      <tr key={order.reference}>
                        <td className="admin-order-reference">
                          {order.reference}
                        </td>

                        <td>{order.customer_name || order.email}</td>

                        <td>{formatDate(order.created_at)}</td>

                        <td>{order.item_count}</td>

                        <td>{formatNaira(order.total)}</td>

                        <td>
                          <span
                            className={`admin-status admin-status--${String(
                              order.payment_status
                            ).toLowerCase()}`}
                          >
                            {order.payment_status}
                          </span>
                        </td>

                        <td>
                          <span
                            className={`admin-status admin-status--${String(
                              order.status
                            ).toLowerCase()}`}
                          >
                            {order.status.replaceAll("_", " ")}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
