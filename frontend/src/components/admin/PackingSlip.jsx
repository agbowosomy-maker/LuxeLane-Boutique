import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import api from "../../services/api";
import "../../styles/packing-slip.css";

export default function PackingSlip() {
  const { reference } = useParams();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get(`/orders/admin/${reference}/`)
      .then((res) => {
        setOrder(res.data);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [reference]);

  if (loading) return <p>Loading...</p>;
  if (!order) return <p>Order not found.</p>;

  return (
    <div className="packing-slip-container">
      <div className="packing-slip-actions">
        <button onClick={() => window.print()}>Print Packing Slip</button>
      </div>

      <div className="packing-slip">
        {/* Header */}
        <div className="slip-header">
          <h1>LuxeLane Boutique</h1>
          <div>
            <p><strong>Order Ref:</strong> {order.reference}</p>
            <p><strong>Date:</strong> {new Date(order.created_at).toLocaleDateString()}</p>
          </div>
        </div>

        <hr />

        {/* Customer Info */}
        <div className="slip-details">
          <div>
            <h3>Deliver To:</h3>
            <p>{order.first_name} {order.last_name}</p>
            <p>{order.street_address}</p>
            <p>{order.city}, {order.state}</p>
            <p>{order.phone}</p>
          </div>
          <div>
            <h3>Packing Notes:</h3>
            <p>{order.customer_note || "None"}</p>
            <p><em>{order.fulfilment_note || ""}</em></p>
          </div>
        </div>

        <hr />

        {/* Items */}
        <h3>Items to Pack:</h3>
        <table>
          <thead>
            <tr>
              <th>Product</th>
              <th>Variant</th>
              <th>SKU</th>
              <th>Qty</th>
              <th className="check-col">Check</th>
            </tr>
          </thead>
          <tbody>
            {order.items.map((item) => (
              <tr key={item.id}>
                <td>{item.product_name}</td>
                <td>{item.variant_description}</td>
                <td>{item.sku}</td>
                <td className="qty-cell">{item.quantity}</td>
                <td className="check-cell">[ ]</td>
              </tr>
            ))}
          </tbody>
        </table>

        <hr />

        {/* Footer */}
        <div className="slip-footer">
          <p>Packed by: ______________________</p>
          <p>Date: ______________________</p>
        </div>
      </div>
    </div>
  );
}