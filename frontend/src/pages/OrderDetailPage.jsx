import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import orderService from "../services/orderService";
import OrderStatusTracker from "../components/orders/OrderStatusTracker";
import Loader from "../components/common/Loader";
import StatusMessage from "../components/common/StatusMessage";

import "../styles/order-detail.css";

function OrderDetailPage() {
    const { reference } = useParams();

    const [order, setOrder] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        let active = true;

        async function loadOrder() {
            try {
                const data = await orderService.getOrder(reference);

                if (active) {
                    setOrder(data);
                }
            } catch (err) {
                if (active) {
                    setError(
                        err.response?.data?.detail ||
                        "Unable to load this order."
                    );
                }
            } finally {
                if (active) {
                    setLoading(false);
                }
            }
        }

        loadOrder();

        return () => {
            active = false;
        };
    }, [reference]);

    if (loading) return <Loader />;

    if (error) {
        return <StatusMessage type="error" message={error} />;
    }

    if (!order) return null;

    return (
        <main className="order-detail">
            <div className="order-detail__header">
                <Link to="/account/orders">
                    Back to my orders
                </Link>

                <h1>Order details</h1>

                <p>
                    Reference: <strong>{order.reference}</strong>
                </p>

                {order.payment_status === "PAID" && (
                    <Link
                        to={`/account/orders/${order.reference}/receipt`}
                        className="order-detail__receipt-link"
                    >
                        View receipt
                    </Link>
                )}

                {order.status === "DELIVERED" &&
                    order.payment_status === "PAID" && (
                        <Link
                            to={`/account/orders/${order.reference}/return`}
                            className="order-detail__return-link"
                        >
                            Request a return or exchange
                        </Link>
                    )}
            </div>

            <OrderStatusTracker order={order} />

            {order.tracking_number && (
                <section className="order-detail__tracking">
                    <h2>Delivery information</h2>

                    <p>
                        Courier: {order.courier_name || "Not specified"}
                    </p>

                    <p>
                        Tracking number: {order.tracking_number}
                    </p>

                    {order.estimated_delivery_date && (
                        <p>
                            Estimated delivery:{" "}
                            {order.estimated_delivery_date}
                        </p>
                    )}

                    {order.tracking_url && (
                        <a
                            href={order.tracking_url}
                            target="_blank"
                            rel="noopener noreferrer"
                        >
                            Track with courier
                        </a>
                    )}
                </section>
            )}

            <section className="order-detail__items">
                <h2>Items ordered</h2>

                {order.items.map((item, index) => (
                    <article key={`${item.sku}-${index}`}>
                        <div>
                            <strong>{item.product_name}</strong>

                            <p>
                                {item.variant_description}
                            </p>

                            <p>Quantity: {item.quantity}</p>
                        </div>

                        <strong>
                            ₦{Number(item.line_total).toLocaleString("en-NG")}
                        </strong>
                    </article>
                ))}
            </section>

            <section className="order-detail__summary">
                <h2>Order summary</h2>

                <p>
                    Subtotal: ₦{Number(order.subtotal).toLocaleString("en-NG")}
                </p>

                <p>
                    Delivery: ₦{Number(order.delivery_fee).toLocaleString("en-NG")}
                </p>

                <p>
                    Total: ₦{Number(order.total).toLocaleString("en-NG")}
                </p>

                <p>
                    Payment: {order.payment_status}
                </p>
            </section>

            <section className="order-detail__history">
                <h2>Order updates</h2>

                {order.status_history.length === 0 ? (
                    <p>No additional updates yet.</p>
                ) : (
                    order.status_history.map((event) => (
                        <article
                            key={`${event.new_status}-${event.created_at}`}
                        >
                            <strong>
                                {event.new_status.replaceAll("_", " ")}
                            </strong>

                            {event.note && <p>{event.note}</p>}

                            <time>
                                {new Date(event.created_at).toLocaleString()}
                            </time>
                        </article>
                    ))
                )}
            </section>
        </main>
    );
}

export default OrderDetailPage;