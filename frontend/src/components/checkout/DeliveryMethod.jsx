
import { pickupLocations } from "../../utils/nigerianStates";
import "../../styles/delivery-method.css";

const methods = [
  {
    value: "STANDARD",
    title: "Standard delivery",
    description: "Estimated 3–5 working days",
    price: "₦2,500",
  },
  {
    value: "EXPRESS",
    title: "Express delivery",
    description: "Estimated 1–2 working days",
    price: "₦5,000",
  },
  {
    value: "PICKUP",
    title: "Store pickup",
    description: "Collect your order from a pickup point",
    price: "Free",
  },
];

export default function DeliveryMethod({
  form,
  onChange,
}) {
  return (
    <section className="checkout-section">
      <div className="checkout-section__heading">
        <span>03</span>
        <div>
          <h2>Delivery method</h2>
          <p>Choose how you would like to receive your order.</p>
        </div>
      </div>

      <div className="delivery-method-list">
        {methods.map((method) => (
          <label
            className={`delivery-method ${
              form.delivery_method === method.value
                ? "delivery-method--selected"
                : ""
            }`}
            key={method.value}
          >
            <input
              type="radio"
              name="delivery_method"
              value={method.value}
              checked={form.delivery_method === method.value}
              onChange={onChange}
            />

            <span className="delivery-method__details">
              <strong>{method.title}</strong>
              <small>{method.description}</small>
            </span>

            <strong className="delivery-method__price">
              {method.price}
            </strong>
          </label>
        ))}
      </div>

      {form.delivery_method === "PICKUP" && (
        <label className="pickup-location-field">
          Select pickup location
          <select
            name="pickup_location"
            value={form.pickup_location}
            onChange={onChange}
            required
          >
            <option value="">Choose a pickup point</option>
            {pickupLocations.map((location) => (
              <option key={location} value={location}>
                {location}
              </option>
            ))}
          </select>
        </label>
      )}
    </section>
  );
}
