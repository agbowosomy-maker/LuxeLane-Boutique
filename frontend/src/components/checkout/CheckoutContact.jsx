
import "../../styles/checkout-contact.css";

export default function CheckoutContact({ form, onChange }) {
  return (
    <section className="checkout-section">
      <div className="checkout-section__heading">
        <span>01</span>
        <div>
          <h2>Contact information</h2>
          <p>Where should we send your order updates?</p>
        </div>
      </div>

      <div className="checkout-form-grid">
        <label>
          First name
          <input
            name="first_name"
            value={form.first_name}
            onChange={onChange}
            autoComplete="given-name"
            required
          />
        </label>

        <label>
          Last name
          <input
            name="last_name"
            value={form.last_name}
            onChange={onChange}
            autoComplete="family-name"
            required
          />
        </label>

        <label>
          Email address
          <input
            type="email"
            name="email"
            value={form.email}
            onChange={onChange}
            autoComplete="email"
            required
          />
        </label>

        <label>
          Phone number
          <input
            type="tel"
            name="phone"
            value={form.phone}
            onChange={onChange}
            autoComplete="tel"
            placeholder="e.g. 08012345678"
            required
          />
        </label>
      </div>
    </section>
  );
}
