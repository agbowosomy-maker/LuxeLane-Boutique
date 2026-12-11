import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowLeft } from "lucide-react";

import api from "../services/api";
import useCart from "../hooks/useCart";

import CheckoutContact from "../components/checkout/CheckoutContact";
import DeliveryAddress from "../components/checkout/DeliveryAddress";
import DeliveryMethod from "../components/checkout/DeliveryMethod";
import CheckoutReview from "../components/checkout/CheckoutReview";

import "../styles/checkout-page.css";

const initialForm = {
  email: "",
  first_name: "",
  last_name: "",
  phone: "",
  state: "",
  city: "",
  street_address: "",
  landmark: "",
  delivery_method: "STANDARD",
  pickup_location: "",
  delivery_instructions: "",
  customer_note: "",
};

export default function CheckoutPage() {
  const navigate = useNavigate();
  const { cart } = useCart();

  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function handleChange(event) {
    const { name, value } = event.target;

    setForm((current) => ({
      ...current,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);

    try {
      const response = await api.post(
        "/orders/checkout/",
        form
      );

      const order = response.data.order;

      // UPDATED: Passing email alongside the order
      navigate(
        `/checkout/success/${order.reference}`,
        {
          state: {
            order,
            email: form.email,
          },
        }
      );
    } catch (err) {
      const data = err.response?.data;

      if (data && typeof data === "object") {
        const messages = Object.entries(data)
          .flatMap(([field, value]) => {
            const values = Array.isArray(value) ? value : [value];

            return values.map((message) => `${field}: ${message}`);
          });

        setError(
          messages.join(" ") ||
          "We could not create your order. Please check your details."
        );
      } else {
        setError(
          "We could not connect to the server. Please try again."
        );
      }
    } finally {
      setLoading(false);
    }
  }

  if (!cart?.items?.length) {
    return (
      <main className="checkout-empty">
        <h1>Your shopping bag is empty</h1>
        <p>Add something to your bag before checking out.</p>
        <button onClick={() => navigate("/shop")}>
          Explore the collection
        </button>
      </main>
    );
  }

  return (
    <main className="checkout-page">
      <div className="checkout-page__top">
        <button
          type="button"
          onClick={() => navigate("/bag")}
          className="checkout-back"
        >
          <ArrowLeft size={17} />
          Back to bag
        </button>

        <span>LUXELANE</span>
      </div>

      <header className="checkout-page__header">
        <p>YOUR ORDER</p>
        <h1>Checkout</h1>
        <span>Almost yours. Let's arrange delivery.</span>
      </header>

      {error && (
        <div className="checkout-error" role="alert">
          {error}
        </div>
      )}

      <form
        className="checkout-layout"
        onSubmit={handleSubmit}
      >
        <div className="checkout-form">
          <CheckoutContact
            form={form}
            onChange={handleChange}
          />

          {form.delivery_method !== "PICKUP" && (
            <DeliveryAddress
              form={form}
              onChange={handleChange}
            />
          )}

          <DeliveryMethod
            form={form}
            onChange={handleChange}
          />
        </div>

        <CheckoutReview
          cart={cart}
          deliveryMethod={form.delivery_method}
          loading={loading}
        />
      </form>
    </main>
  );
}