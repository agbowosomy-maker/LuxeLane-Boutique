import { useState } from "react";
import orderService from "../services/orderService";
import OrderStatusTracker from "../components/orders/OrderStatusTracker";

import "../styles/guest-order-lookup.css";

function GuestOrderLookupPage() {
    const [reference, setReference] = useState("");
    const [email, setEmail] = useState("");

    const [order, setOrder] = useState(null);
    const [error, setError] = useState("");
    const [loading, setLoading] = useState(false);

    const handleSubmit = async (event) => {
        event.preventDefault();

        setLoading(true);
        setError("");
        setOrder(null);

        try {
            const response = await orderService.lookupGuestOrder(
                reference.trim(),
                email.trim()
            );

            // FIXED: Extract the actual order data from the response
            setOrder(response.order);
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                "We could not find an order matching those details."
            );
        } finally {
            setLoading(false);
        }
    };

    return (
        <main className="guest-order-lookup">
            <section className="guest-order-lookup__form">
                <p>ORDER SUPPORT</p>

                <h1>Track your order</h1>

                <p>
                    Enter your order reference and the email
                    address used during checkout.
                </p>

                <form onSubmit={handleSubmit}>
                    <label htmlFor="order-reference">
                        Order reference
                    </label>

                    <input
                        id="order-reference"
                        value={reference}
                        onChange={(event) =>
                            setReference(event.target.value)
                        }
                        required
                    />

                    <label htmlFor="order-email">
                        Email address
                    </label>

                    <input
                        id="order-email"
                        type="email"
                        value={email}
                        onChange={(event) =>
                            setEmail(event.target.value)
                        }
                        required
                    />

                    <button disabled={loading} type="submit">
                        {loading ? "Checking..." : "Find my order"}
                    </button>
                </form>

                {error && (
                    <p className="guest-order-lookup__error">
                        {error}
                    </p>
                )}
            </section>

            {order && (
                <section className="guest-order-lookup__result">
                    <h2>Order found</h2>

                    <p>
                        Reference: <strong>{order.reference}</strong>
                    </p>

                    <OrderStatusTracker order={order} />

                    <h3>Items</h3>

                    {order.items.map((item, index) => (
                        <article key={`${item.sku}-${index}`}>
                            <span>{item.product_name}</span>
                            <span>× {item.quantity}</span>
                        </article>
                    ))}

                    {order.tracking_number && (
                        <div>
                            <h3>Delivery details</h3>

                            <p>
                                {order.courier_name}
                            </p>

                            <p>
                                {order.tracking_number}
                            </p>

                            {order.tracking_url && (
                                <a
                                    href={order.tracking_url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                >
                                    Track with courier
                                </a>
                            )}
                        </div>
                    )}
                </section>
            )}
        </main>
    );
}

export default GuestOrderLookupPage;