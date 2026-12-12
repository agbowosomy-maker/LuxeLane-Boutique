
import {
    Check,
    Package,
    Truck,
    ClipboardCheck,
    PackageCheck,
} from "lucide-react";

import "../../styles/order-status-tracker.css";

const stages = [
    {
        status: "PROCESSING",
        label: "Processing",
        description: "Your order is being prepared.",
        icon: Package,
    },
    {
        status: "CONFIRMED",
        label: "Confirmed",
        description: "Your order has been confirmed.",
        icon: ClipboardCheck,
    },
    {
        status: "SHIPPED",
        label: "Dispatched",
        description: "Your order is on its way.",
        icon: Truck,
    },
    {
        status: "DELIVERED",
        label: "Delivered",
        description: "Your order has arrived.",
        icon: PackageCheck,
    },
];

function OrderStatusTracker({ order }) {
    const currentIndex = stages.findIndex(
        (stage) => stage.status === order.status
    );

    const isCancelled = [
        "CANCELLED",
        "REFUNDED",
    ].includes(order.status);

    if (order.status === "PENDING_PAYMENT") {
        return (
            <section className="order-tracker">
                <h3>Awaiting payment</h3>
                <p>
                    Your order will enter processing after
                    payment has been verified.
                </p>
            </section>
        );
    }

    if (isCancelled) {
        return (
            <section className="order-tracker order-tracker--exception">
                <h3>
                    {order.status === "REFUNDED"
                        ? "Order refunded"
                        : "Order cancelled"}
                </h3>
                <p>
                    Please contact our support team if
                    you need assistance.
                </p>
            </section>
        );
    }

    return (
        <section className="order-tracker">
            <h3>Order progress</h3>

            <div className="order-tracker__steps">
                {stages.map((stage, index) => {
                    const Icon = stage.icon;

                    const completed =
                        currentIndex >= index;

                    const active =
                        currentIndex === index;

                    return (
                        <div
                            className={`order-tracker__step ${
                                completed ? "is-complete" : ""
                            } ${active ? "is-active" : ""}`}
                            key={stage.status}
                        >
                            <div className="order-tracker__icon">
                                {completed && !active ? (
                                    <Check size={18} />
                                ) : (
                                    <Icon size={18} />
                                )}
                            </div>

                            <div>
                                <strong>{stage.label}</strong>
                                <p>{stage.description}</p>
                            </div>
                        </div>
                    );
                })}
            </div>
        </section>
    );
}

export default OrderStatusTracker;
