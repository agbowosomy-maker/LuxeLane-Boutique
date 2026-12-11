
import { nigerianStates } from "../../utils/nigerianStates";
import "../../styles/delivery-address.css";

export default function DeliveryAddress({
  form,
  onChange,
}) {
  return (
    <section className="checkout-section">
      <div className="checkout-section__heading">
        <span>02</span>
        <div>
          <h2>Delivery address</h2>
          <p>Where would you like your order delivered?</p>
        </div>
      </div>

      <div className="checkout-form-grid">
        <label>
          State
          <select
            name="state"
            value={form.state}
            onChange={onChange}
            required
          >
            <option value="">Select state</option>
            {nigerianStates.map((state) => (
              <option key={state} value={state}>
                {state}
              </option>
            ))}
          </select>
        </label>

        <label>
          City / Area
          <input
            name="city"
            value={form.city}
            onChange={onChange}
            placeholder="Enter your city or area"
            required
          />
        </label>

        <label className="checkout-form-grid__full">
          Street address
          <input
            name="street_address"
            value={form.street_address}
            onChange={onChange}
            autoComplete="street-address"
            placeholder="House number, street name"
            required
          />
        </label>

        <label className="checkout-form-grid__full">
          Nearby landmark
          <input
            name="landmark"
            value={form.landmark}
            onChange={onChange}
            placeholder="Optional"
          />
        </label>

        <label className="checkout-form-grid__full">
          Delivery instructions
          <textarea
            name="delivery_instructions"
            value={form.delivery_instructions}
            onChange={onChange}
            rows="3"
            placeholder="Any helpful directions for delivery?"
          />
        </label>
      </div>
    </section>
  );
}
