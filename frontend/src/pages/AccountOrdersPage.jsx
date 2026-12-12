import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Package, ArrowRight } from "lucide-react";

import orderService from "../services/orderService";
import Loader from "../components/common/Loader";
import StatusMessage from "../components/common/StatusMessage";

import "../styles/account-orders.css";

function AccountOrdersPage() {
    const [orders, setOrders] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        let active = true;

        async function loadOrders() {
            try {
                const data = await orderService.getMyOrders();

                if (active) {
                    setOrders(data.results || data);
                }
            } catch (err) {
                if (active) {
                    setError(
                        err.response?.data?.detail ||
                        "Unable to load your orders."
                    );
                }
            } finally {
                if (active) {
                    setLoading(false);
                }
            }
        }

        loadOrders();

        return () => {
            active = false;
        };
    }, []);

    if (loading) {
        return <Loader />;
    }

    if (error) {
        return <StatusMessage type="error" message={error} />;
    }

    return (
        <main className="account-orders">
            <div className="account-orders__heading">
                <p className="account-orders__eyebrow">
                    YOUR ACCOUNT
                </p>

                <h1>My Orders</h1>

                <p>
                    Keep track of your LuxeLane purchases.
                </p>
            </div>

            <nav className="account-orders__nav">
                <Link
                    to="/account/orders"
                    className="account-orders__nav-link account-orders__nav-link--active"
                    aria-current="page"
                >
                    My Orders
                </Link>

                <Link
                    to="/account/returns"
                    className="account-orders__nav-link"
                >
                    My Returns & Exchanges
                </Link>
            </nav>

            {orders.length === 0 ? (
                <div className="account-orders__empty">
                    <Package size={42} />

                    <h2>No orders yet</h2>

                    <p>
                        Your purchases will appear here
                        once you place an order.
                    </p>

                    <Link to="/shop">
                        Explore the collection
                    </Link>
                </div>
            ) : (
                <div className="account-orders__list">
                    {orders.map((order) => (
                        <article
                            className="account-orders__item"
                            key={order.reference}
                        >
                            <div>
                                <span>ORDER REFERENCE</span>
                                <strong>{order.reference}</strong>
                            </div>

                            <div>
                                <span>ITEMS</span>
                                <strong>{order.item_count}</strong>
                            </div>

                            <div>
                                <span>TOTAL</span>
                                <strong>
                                    ₦{Number(order.total).toLocaleString(
                                        "en-NG",
                                        {
                                            minimumFractionDigits: 2,
                                        }
                                    )}
                                </strong>
                            </div>

                            <div>
                                <span>STATUS</span>
                                <strong>
                                    {order.status.replaceAll("_", " ")}
                                </strong>
                            </div>

                            <Link
                                to={`/account/orders/${order.reference}`}
                                aria-label={`View order ${order.reference}`}
                            >
                                View order
                                <ArrowRight size={16} />
                            </Link>
                        </article>
                    ))}
                </div>
            )}
        </main>
    );
}

export default AccountOrdersPage;