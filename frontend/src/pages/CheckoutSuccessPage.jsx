
import { Link, useLocation, useParams } from "react-router-dom";
import { CheckCircle2 } from "lucide-react";

import "../styles/checkout-success.css";

export default function CheckoutSuccessPage() {
  const { reference } = useParams();
  const location = useLocation();

  const order = location.state?.order;

  return (
    <main className="checkout-success">
      <CheckCircle2 size={54} />

      <p className="checkout-success__eyebrow">
        ORDER CREATED
      </p>

      <h1>Your order is ready for payment.</h1>

      <p>
        Your order has been saved. Complete payment in the
        next step to confirm your purchase.
      </p>

      <div className="checkout-success__reference">
        <span>Order reference</span>
        <strong>{reference}</strong>
      </div>

      {order && (
        <div className="checkout-success__total">
          <span>Order total</span>
          <strong>
            ₦{Number(order.total).toLocaleString("en-NG")}
          </strong>
        </div>
      )}

      <Link to="/account/orders">
        View your orders
      </Link>

      <Link to="/shop">
        Continue shopping
      </Link>
    </main>
  );
}
