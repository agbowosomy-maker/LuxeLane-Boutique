
import { useEffect, useState } from "react";
import { useParams, useSearchParams } from "react-router-dom";
import { Printer, ArrowLeft, CheckCircle } from "lucide-react";

import { getOrderReceipt } from "../services/receiptService";
import { formatCurrency } from "../utils/formatCurrency";

import "../styles/order-receipt.css";

export default function OrderReceiptPage() {
  const { reference } = useParams();
  const [searchParams] = useSearchParams();

  const [receipt, setReceipt] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const email = searchParams.get("email") || "";

  useEffect(() => {
    let active = true;

    const loadReceipt = async () => {
      try {
        setLoading(true);

        const data = await getOrderReceipt(reference, email);

        if (active) {
          setReceipt(data);
          setError("");
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
            "Unable to load this receipt."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    loadReceipt();

    return () => {
      active = false;
    };
  }, [reference, email]);

  if (loading) {
    return <main className="receipt-state">Loading receipt...</main>;
  }

  if (error || !receipt) {
    return (
      <main className="receipt-state">
        <h2>Receipt unavailable</h2>
        <p>{error || "We could not find this receipt."}</p>
      </main>
    );
  }

  const handlePrint = () => window.print();

  return (
    <main className="receipt-page">
      <div className="receipt-actions no-print">
        <button onClick={() => window.history.back()}>
          <ArrowLeft size={17} />
          Back
        </button>

        <button onClick={handlePrint}>
          <Printer size={17} />
          Print receipt
        </button>
      </div>

      <article className="receipt-document">
        <header className="receipt-header">
          <div>
            <p className="receipt-brand">LuxeLane</p>
            <span>BOUTIQUE</span>
          </div>

          <div className="receipt-heading">
            <h1>Order Receipt</h1>
            <p>Order #{receipt.reference}</p>
          </div>
        </header>

        <div className="receipt-success">
          <CheckCircle size={20} />
          <div>
            <strong>Payment confirmed</strong>
            <p>Thank you for shopping with LuxeLane.</p>
          </div>
        </div>

        <section className="receipt-details">
          <div>
            <span>Customer</span>
            <strong>
              {receipt.first_name} {receipt.last_name}
            </strong>
            <p>{receipt.email}</p>
            <p>{receipt.phone}</p>
          </div>

          <div>
            <span>Order information</span>
            <strong>{receipt.reference}</strong>
            <p>
              {new Date(receipt.created_at).toLocaleDateString("en-GB")}
            </p>
            <p>{receipt.payment_status}</p>
          </div>
        </section>

        <section className="receipt-delivery">
          <h3>Delivery address</h3>
          <p>
            {receipt.street_address}, {receipt.city}, {receipt.state}
          </p>
          <p>Delivery method: {receipt.delivery_method}</p>
        </section>

        <section className="receipt-items">
          <h3>Order summary</h3>

          <div className="receipt-table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Item</th>
                  <th>Qty</th>
                  <th>Unit price</th>
                  <th>Total</th>
                </tr>
              </thead>

              <tbody>
                {receipt.items.map((item, index) => (
                  <tr key={`${item.sku || item.product_name}-${index}`}>
                    <td>
                      <strong>{item.product_name}</strong>
                      {item.brand_name && <small>{item.brand_name}</small>}
                      {item.variant_description && (
                        <small>{item.variant_description}</small>
                      )}
                    </td>

                    <td>{item.quantity}</td>
                    <td>{formatCurrency(item.unit_price_at_purchase)}</td>
                    <td>{formatCurrency(item.line_total)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        <section className="receipt-totals">
          <div>
            <span>Subtotal</span>
            <strong>{formatCurrency(receipt.subtotal)}</strong>
          </div>

          {Number(receipt.coupon_discount) > 0 && (
            <div>
              <span>Promotion discount</span>
              <strong>
                -{formatCurrency(receipt.coupon_discount)}
              </strong>
            </div>
          )}

          {Number(receipt.points_discount) > 0 && (
            <div>
              <span>Loyalty discount</span>
              <strong>
                -{formatCurrency(receipt.points_discount)}
              </strong>
            </div>
          )}

          {Number(receipt.gift_wrap_fee) > 0 && (
            <div>
              <span>Gift wrapping</span>
              <strong>{formatCurrency(receipt.gift_wrap_fee)}</strong>
            </div>
          )}

          <div>
            <span>Delivery</span>
            <strong>{formatCurrency(receipt.delivery_fee)}</strong>
          </div>

          <div className="receipt-grand-total">
            <span>Total paid</span>
            <strong>{formatCurrency(receipt.total)}</strong>
          </div>
        </section>

        <footer className="receipt-footer">
          <h3>Thank you for choosing LuxeLane.</h3>
          <p>
            We appreciate your order. For assistance, please
            contact our customer service team.
          </p>
          <span>LuxeLane Boutique · Official Order Receipt</span>
        </footer>
      </article>
    </main>
  );
}
