import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Upload, CheckCircle, ArrowLeft } from "lucide-react";

import orderService from "../services/orderService";
import { submitReturnRequest } from "../services/returnService";

import "../styles/return-request.css";

export default function ReturnRequestPage() {
  const { reference } = useParams();
  const navigate = useNavigate();

  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [requestType, setRequestType] = useState("RETURN");
  const [preference, setPreference] = useState("REFUND");
  const [reason, setReason] = useState("");
  const [description, setDescription] = useState("");
  const [selectedItems, setSelectedItems] = useState({});
  const [evidence, setEvidence] = useState([]);

  useEffect(() => {
    let active = true;

    const loadOrder = async () => {
      try {
        const data = await orderService.getOrder(reference);

        if (active) setOrder(data);
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
            "Unable to load this order."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    loadOrder();

    return () => {
      active = false;
    };
  }, [reference]);

  const toggleItem = (itemId, checked, maxQuantity) => {
    setSelectedItems((previous) => {
      const next = { ...previous };

      if (checked) {
        // Default to the maximum available quantity (or 1 if undefined)
        next[itemId] = maxQuantity || 1;
      } else {
        delete next[itemId];
      }

      return next;
    });
  };

  const updateQuantity = (itemId, value, maxQuantity) => {
    const quantity = Math.max(
      1,
      Math.min(Number(value), maxQuantity)
    );

    setSelectedItems((previous) => ({
      ...previous,
      [itemId]: quantity,
    }));
  };

  const handleEvidence = (event) => {
    const files = Array.from(event.target.files || []);

    if (files.length > 5) {
      setError("You can select a maximum of five images.");
      return;
    }

    const validFiles = files.filter((file) => {
      return (
        ["image/jpeg", "image/png", "image/webp"].includes(file.type) &&
        file.size <= 5 * 1024 * 1024
      );
    });

    if (validFiles.length !== files.length) {
      setError("Use JPG, PNG or WebP images, up to 5 MB each.");
      return;
    }

    setError("");
    setEvidence(validFiles);
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError("");
    setSuccess("");

    const selected = Object.entries(selectedItems);

    if (!selected.length) {
      setError("Select at least one item.");
      return;
    }

    if (!reason) {
      setError("Please select a reason.");
      return;
    }

    try {
      setSubmitting(true);

      const formData = new FormData();

      formData.append("order_reference", order.reference);
      formData.append("request_type", requestType);
      formData.append("customer_preference", preference);
      formData.append("reason", reason);
      formData.append("description", description);

      formData.append(
        "items",
        JSON.stringify(
          selected.map(([orderItem, quantity]) => ({
            order_item: Number(orderItem),
            quantity,
          }))
        )
      );

      evidence.forEach((file) => {
        formData.append("evidence", file);
      });

      const result = await submitReturnRequest(formData);

      setSuccess(
        `Your request was submitted. Reference: ${result.reference}`
      );

      setSelectedItems({});
      setEvidence([]);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        JSON.stringify(err.response?.data) ||
        "Unable to submit your request."
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <main className="return-state">Loading order...</main>;
  }

  if (!order) {
    return (
      <main className="return-state">
        <h2>Order unavailable</h2>
        <p>{error || "This order could not be found."}</p>
      </main>
    );
  }

  if (order.status !== "DELIVERED" || order.payment_status !== "PAID") {
    return (
      <main className="return-state">
        <h2>Return unavailable</h2>
        <p>
          Return requests are available for eligible delivered,
          paid orders.
        </p>
      </main>
    );
  }

  return (
    <main className="return-page">
      <div className="return-container">
        <button
          className="return-back"
          onClick={() => navigate(-1)}
        >
          <ArrowLeft size={17} />
          Back to order
        </button>

        <header className="return-heading">
          <span>LU X E L A N E  /  CUSTOMER CARE</span>
          <h1>Returns & Exchanges</h1>
          <p>
            Tell us what you would like help with.
            Our team will review your request.
          </p>
        </header>

        {success && (
          <div className="return-success">
            <CheckCircle size={20} />
            <p>{success}</p>
          </div>
        )}

        {error && <p className="return-error">{error}</p>}

        <form onSubmit={handleSubmit}>
          <section className="return-section">
            <h2>1. Select your request type</h2>

            <div className="return-choice-grid">
              <label>
                <input
                  type="radio"
                  name="requestType"
                  value="RETURN"
                  checked={requestType === "RETURN"}
                  onChange={(event) => {
                    setRequestType(event.target.value);
                    setPreference("REFUND");
                  }}
                />
                <span>
                  <strong>Return</strong>
                  <small>Request a return for an eligible item.</small>
                </span>
              </label>

              <label>
                <input
                  type="radio"
                  name="requestType"
                  value="EXCHANGE"
                  checked={requestType === "EXCHANGE"}
                  onChange={(event) => {
                    setRequestType(event.target.value);
                    setPreference("EXCHANGE");
                  }}
                />
                <span>
                  <strong>Exchange</strong>
                  <small>Request an exchange for an eligible item.</small>
                </span>
              </label>
            </div>
          </section>

          <section className="return-section">
            <h2>2. Select the items</h2>

            <div className="return-items">
              {order.items.map((item) => (
                <div className="return-item" key={item.id}>
                  <label className="return-item-select">
                    <input
                      type="checkbox"
                      checked={Boolean(selectedItems[item.id])}
                      onChange={(event) =>
                        toggleItem(
                          item.id,
                          event.target.checked,
                          item.quantity
                        )
                      }
                    />

                    <span>
                      <strong>{item.product_name}</strong>
                      <small>
                        {item.variant_description || item.brand_name}
                      </small>
                      <small>Purchased quantity: {item.quantity}</small>
                    </span>
                  </label>

                  {selectedItems[item.id] && (
                    <div className="return-quantity">
                      <label htmlFor={`quantity-${item.id}`}>
                        Quantity
                      </label>

                      <input
                        id={`quantity-${item.id}`}
                        type="number"
                        min="1"
                        max={item.quantity}
                        value={selectedItems[item.id]}
                        onChange={(event) =>
                          updateQuantity(
                            item.id,
                            event.target.value,
                            item.quantity
                          )
                        }
                      />
                    </div>
                  )}
                </div>
              ))}
            </div>
          </section>

          <section className="return-section">
            <h2>3. Why are you requesting this?</h2>

            <label className="return-field">
              <span>Reason</span>
              <select
                value={reason}
                onChange={(event) => setReason(event.target.value)}
                required
              >
                <option value="">Choose a reason</option>
                <option value="DAMAGED">Item arrived damaged</option>
                <option value="WRONG_ITEM">Wrong item received</option>
                <option value="INCORRECT_SIZE">Incorrect size</option>
                <option value="INCORRECT_COLOUR">Incorrect colour</option>
                <option value="NOT_AS_DESCRIBED">Not as described</option>
                <option value="OTHER">Other</option>
              </select>
            </label>

            <label className="return-field">
              <span>Additional information</span>
              <textarea
                rows="5"
                value={description}
                onChange={(event) => setDescription(event.target.value)}
                placeholder="Tell us a little more about the issue..."
              />
            </label>

            <label className="return-field">
              <span>Preferred resolution</span>
              <select
                value={preference}
                onChange={(event) => setPreference(event.target.value)}
              >
                <option value="REFUND">Refund</option>
                <option value="EXCHANGE">Exchange</option>
              </select>
            </label>
          </section>

          <section className="return-section">
            <h2>4. Supporting images</h2>
            <p className="return-muted">
              Upload up to five JPG, PNG or WebP images,
              with a maximum size of 5 MB each.
            </p>

            <label className="return-upload">
              <Upload size={22} />
              <span>Choose supporting images</span>
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                multiple
                onChange={handleEvidence}
              />
            </label>

            {evidence.length > 0 && (
              <p className="return-muted">
                {evidence.length} image(s) selected.
              </p>
            )}
          </section>

          <button
            type="submit"
            className="return-submit"
            disabled={submitting}
          >
            {submitting ? "Submitting..." : "Submit request"}
          </button>
        </form>
      </div>
    </main>
  );
}