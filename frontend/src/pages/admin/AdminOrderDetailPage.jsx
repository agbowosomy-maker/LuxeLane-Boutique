import { useCallback, useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import {
  ArrowLeft,
  Printer,
  Truck,
  RefreshCw,
  CreditCard,
} from "lucide-react";

import adminOrderService from "../../services/adminOrderService";
import "../../styles/admin-order-detail.css";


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
    timeStyle: "short",
  }).format(new Date(value));
};


async function fetchOrderDetail(reference) {
  const [orderResponse, refundResponse] =
    await Promise.all([
      adminOrderService.getOrder(reference),
      adminOrderService.getRefundHistory(reference),
    ]);

  const data = orderResponse.data;

  return {
    order: data,
    tracking: {
      courier_name: data.courier_name || "",
      tracking_number: data.tracking_number || "",
      tracking_url: data.tracking_url || "",
      estimated_delivery_date:
        data.estimated_delivery_date || "",
      fulfilment_note: data.fulfilment_note || "",
      status: data.status || "",
    },
    refunds:
      refundResponse.data.results ||
      refundResponse.data,
  };
}


export default function AdminOrderDetailPage() {
  const { reference } = useParams();

  const [order, setOrder] = useState(null);
  const [refunds, setRefunds] = useState([]);

  const [tracking, setTracking] = useState({
    courier_name: "",
    tracking_number: "",
    tracking_url: "",
    estimated_delivery_date: "",
    fulfilment_note: "",
    status: "",
  });

  const [refund, setRefund] = useState({
    amount: "",
    reason: "",
  });

  const [loading, setLoading] = useState(true);
  const [savingTracking, setSavingTracking] = useState(false);
  const [submittingRefund, setSubmittingRefund] = useState(false);

  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const applyOrderResult = useCallback((result) => {
    setOrder(result.order);
    setTracking(result.tracking);
    setRefunds(result.refunds);
  }, []);

  const loadOrder = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await fetchOrderDetail(reference);
      applyOrderResult(result);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load this order."
      );
    } finally {
      setLoading(false);
    }
  }, [applyOrderResult, reference]);

  useEffect(() => {
    let active = true;

    Promise.resolve()
      .then(() => {
        if (!active) return null;
        setLoading(true);
        setError("");
        return fetchOrderDetail(reference);
      })
      .then((result) => {
        if (!active || !result) return;
        applyOrderResult(result);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err.response?.data?.detail ||
          "Unable to load this order."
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
  }, [applyOrderResult, reference]);

  const saveTracking = async (event) => {
    event.preventDefault();

    setSavingTracking(true);
    setError("");
    setMessage("");

    try {
      await adminOrderService.updateTracking(
        reference,
        tracking
      );

      setMessage("Order fulfilment details updated.");
      await loadOrder();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update fulfilment details."
      );
    } finally {
      setSavingTracking(false);
    }
  };

  const submitRefund = async (event) => {
    event.preventDefault();

    setSubmittingRefund(true);
    setError("");
    setMessage("");

    try {
      const response = await adminOrderService.refundOrder(
        reference,
        {
          amount: refund.amount,
          reason: refund.reason,
        }
      );

      setMessage(
        response.data.message ||
        "Refund submitted for processing."
      );

      setRefund({
        amount: "",
        reason: "",
      });

      await loadOrder();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to submit refund."
      );
    } finally {
      setSubmittingRefund(false);
    }
  };

  if (loading) {
    return (
      <div className="admin-order-detail-loading">
        Loading order...
      </div>
    );
  }

  if (!order) {
    return (
      <div className="admin-order-detail">
        <p>{error || "Order not found."}</p>
        <Link to="/admin/orders">
          Return to orders
        </Link>
      </div>
    );
  }

  const items = order.items || [];

  return (
    <div className="admin-order-detail">

      <Link
        to="/admin/orders"
        className="admin-order-back"
      >
        <ArrowLeft size={16} />
        Back to orders
      </Link>

      <div className="admin-order-detail-heading">
        <div>
          <span>ORDER MANAGEMENT</span>
          <h1>Order details</h1>
          <p>{order.reference}</p>
        </div>

        <button
          className="admin-order-print"
          onClick={() => window.print()}
        >
          <Printer size={17} />
          Print packing slip
        </button>
      </div>

      {error && (
        <div className="admin-order-alert error">
          {error}
        </div>
      )}

      {message && (
        <div className="admin-order-alert success">
          {message}
        </div>
      )}

      <section className="admin-order-summary">
        <div>
          <span>Order total</span>
          <strong>{formatNaira(order.total)}</strong>
        </div>

        <div>
          <span>Payment</span>
          <strong>{order.payment_status}</strong>
        </div>

        <div>
          <span>Fulfilment</span>
          <strong>{order.status}</strong>
        </div>

        <div>
          <span>Placed</span>
          <strong>{formatDate(order.created_at)}</strong>
        </div>
      </section>

      <section className="admin-order-panel packing-slip">
        <div className="admin-order-panel-heading">
          <h2>Items to pack</h2>
          <span>{items.length} line items</span>
        </div>

        <div className="admin-order-items">
          {items.map((item) => (
            <div
              className="admin-order-item"
              key={item.id}
            >
              <div>
                <strong>{item.product_name}</strong>
                <small>
                  {item.variant_description || item.sku || ""}
                </small>
                <small>Quantity: {item.quantity}</small>
              </div>

              <strong>
                {formatNaira(item.line_total)}
              </strong>
            </div>
          ))}
        </div>

        <div className="admin-order-total">
          <span>Order total</span>
          <strong>{formatNaira(order.total)}</strong>
        </div>
      </section>

      <section className="admin-order-panel">
        <div className="admin-order-panel-heading">
          <h2>Customer and delivery details</h2>
        </div>

        <div className="admin-order-information-grid">
          <div>
            <span>Customer</span>
            <strong>
              {order.first_name} {order.last_name}
            </strong>
          </div>

          <div>
            <span>Email</span>
            <strong>{order.email}</strong>
          </div>

          <div>
            <span>Phone</span>
            <strong>{order.phone}</strong>
          </div>

          <div>
            <span>Delivery method</span>
            <strong>{order.delivery_method}</strong>
          </div>

          <div className="admin-order-address">
            <span>Delivery address</span>
            <strong>
              {[
                order.street_address,
                order.landmark,
                order.city,
                order.state,
              ].filter(Boolean).join(", ")}
            </strong>
          </div>
        </div>

        {order.delivery_instructions && (
          <div className="admin-order-instructions">
            <strong>Delivery instructions</strong>
            <p>{order.delivery_instructions}</p>
          </div>
        )}
      </section>

      <section className="admin-order-panel no-print">
        <div className="admin-order-panel-heading">
          <h2>Fulfilment and tracking</h2>
          <Truck size={20} />
        </div>

        <form
          className="admin-order-form"
          onSubmit={saveTracking}
        >
          <label>
            Courier name
            <input
              value={tracking.courier_name}
              onChange={(event) =>
                setTracking({
                  ...tracking,
                  courier_name: event.target.value,
                })
              }
            />
          </label>

          <label>
            Tracking number
            <input
              value={tracking.tracking_number}
              onChange={(event) =>
                setTracking({
                  ...tracking,
                  tracking_number: event.target.value,
                })
              }
            />
          </label>

          <label>
            Tracking URL
            <input
              type="url"
              value={tracking.tracking_url}
              onChange={(event) =>
                setTracking({
                  ...tracking,
                  tracking_url: event.target.value,
                })
              }
            />
          </label>

          <label>
            Estimated delivery date
            <input
              type="date"
              value={tracking.estimated_delivery_date || ""}
              onChange={(event) =>
                setTracking({
                  ...tracking,
                  estimated_delivery_date: event.target.value,
                })
              }
            />
          </label>

          <label>
            Fulfilment note
            <textarea
              rows={3}
              value={tracking.fulfilment_note}
              onChange={(event) =>
                setTracking({
                  ...tracking,
                  fulfilment_note: event.target.value,
                })
              }
            />
          </label>

          <label>
            Order status
            <select
              value={tracking.status}
              onChange={(event) =>
                setTracking({
                  ...tracking,
                  status: event.target.value,
                })
              }
            >
              <option value="PROCESSING">Processing</option>
              <option value="CONFIRMED">Confirmed</option>
              <option value="SHIPPED">Shipped</option>
              <option value="DELIVERED">Delivered</option>
            </select>
          </label>

          <button
            className="admin-order-primary"
            type="submit"
            disabled={savingTracking}
          >
            <RefreshCw size={16} />
            {savingTracking ? "Saving..." : "Save fulfilment"}
          </button>
        </form>
      </section>

      <section className="admin-order-panel no-print">
        <div className="admin-order-panel-heading">
          <h2>Issue a refund</h2>
          <CreditCard size={20} />
        </div>

        <p className="admin-order-muted">
          Refunds are submitted to Paystack and remain
          pending until confirmation is received.
        </p>

        <form
          className="admin-order-form"
          onSubmit={submitRefund}
        >
          <label>
            Refund amount (₦)
            <input
              type="number"
              min="0.01"
              step="0.01"
              max={order.total}
              value={refund.amount}
              onChange={(event) =>
                setRefund({
                  ...refund,
                  amount: event.target.value,
                })
              }
              required
            />
          </label>

          <label>
            Reason for refund
            <textarea
              rows={3}
              maxLength={255}
              value={refund.reason}
              onChange={(event) =>
                setRefund({
                  ...refund,
                  reason: event.target.value,
                })
              }
              required
            />
          </label>

          <button
            className="admin-order-primary"
            type="submit"
            disabled={
              submittingRefund ||
              order.payment_status !== "PAID"
            }
          >
            {submittingRefund
              ? "Submitting..."
              : "Submit Paystack refund"}
          </button>
        </form>

        <div className="admin-refund-history">
          <h3>Refund history</h3>

          {refunds.length ? (
            refunds.map((item) => (
              <div
                className="admin-refund-row"
                key={item.id}
              >
                <div>
                  <strong>{formatNaira(item.amount)}</strong>
                  <small>{item.reason}</small>
                  <small>{formatDate(item.created_at)}</small>
                </div>

                <span>{item.status}</span>
              </div>
            ))
          ) : (
            <p>No refunds have been recorded.</p>
          )}
        </div>
      </section>

    </div>
  );
}