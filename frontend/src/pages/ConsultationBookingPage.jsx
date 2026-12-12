import { useEffect, useState } from "react";
import { CalendarDays, Clock, CheckCircle2 } from "lucide-react";

import consultationService from "../services/consultationService";
import Button from "../components/common/Button";
import Loader from "../components/common/Loader";
import "../styles/consultation-booking.css";

const consultationTypes = [
  {
    value: "STYLING",
    title: "Personal Styling",
    description:
      "Get help discovering outfits, colours and pieces that complement your personal style.",
  },
  {
    value: "SHADE_MATCH",
    title: "Beauty Shade Match",
    description:
      "Get guidance choosing beauty shades and products that suit your preferences.",
  },
];

function ConsultationBookingPage() {
  const [type, setType] = useState("STYLING");
  const [slots, setSlots] = useState([]);
  const [selectedSlot, setSelectedSlot] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    notes: "",
  });

  useEffect(() => {
    let active = true;

    async function loadSlots() {
      setLoading(true);
      setError("");
      setSelectedSlot("");

      try {
        const data =
          await consultationService.getAvailableSlots(type);

        if (active) {
          setSlots(data.results || data);
        }
      } catch {
        if (active) {
          setError("Unable to load appointments. Please try again.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadSlots();

    return () => {
      active = false;
    };
  }, [type]);

  function handleChange(event) {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setSuccess("");

    if (!selectedSlot) {
      setError("Please select an appointment.");
      return;
    }

    setSubmitting(true);

    try {
      await consultationService.createBooking({
        ...form,
        slot: Number(selectedSlot),
      });

      setSuccess("Your consultation has been booked successfully.");
      setSelectedSlot("");
      setForm({
        full_name: "",
        email: "",
        phone: "",
        notes: "",
      });

      const refreshed =
        await consultationService.getAvailableSlots(type);

      setSlots(refreshed.results || refreshed);
    } catch (err) {
      setError(
        err.response?.data?.detail?.[0] ||
        err.response?.data?.detail ||
        "We could not complete your booking. Please try again."
      );
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="consultation-page">
      <section className="consultation-hero">
        <span className="consultation-eyebrow">
          THE LUXELANE EXPERIENCE
        </span>

        <h1>Let’s find your perfect style.</h1>

        <p>
          A little expert guidance can make all the difference.
          Book a one-to-one session with our consultation team.
        </p>
      </section>

      <section className="consultation-content">
        <div className="consultation-type-grid">
          {consultationTypes.map((item) => (
            <button
              key={item.value}
              type="button"
              className={`consultation-type-card ${
                type === item.value ? "active" : ""
              }`}
              onClick={() => setType(item.value)}
            >
              <span className="consultation-type-check">
                {type === item.value && <CheckCircle2 size={20} />}
              </span>

              <h2>{item.title}</h2>
              <p>{item.description}</p>
            </button>
          ))}
        </div>

        <form
          className="consultation-form"
          onSubmit={handleSubmit}
        >
          <div className="consultation-form-heading">
            <span>YOUR APPOINTMENT</span>
            <h2>Choose a time</h2>
          </div>

          {loading ? (
            <Loader />
          ) : error && slots.length === 0 ? (
            <p className="consultation-error">{error}</p>
          ) : slots.length === 0 ? (
            <p className="consultation-empty">
              There are currently no available appointments for
              this consultation type. Please check again later.
            </p>
          ) : (
            <div className="consultation-slot-grid">
              {slots.map((slot) => (
                <button
                  key={slot.id}
                  type="button"
                  disabled={slot.remaining_capacity <= 0}
                  className={`consultation-slot ${
                    String(selectedSlot) === String(slot.id)
                      ? "selected"
                      : ""
                  }`}
                  onClick={() => setSelectedSlot(String(slot.id))}
                >
                  <CalendarDays size={17} />

                  <span>
                    {new Date(slot.starts_at).toLocaleDateString(
                      "en-GB",
                      {
                        day: "numeric",
                        month: "short",
                        year: "numeric",
                      }
                    )}
                  </span>

                  <span className="consultation-slot-time">
                    <Clock size={14} />
                    {new Date(slot.starts_at).toLocaleTimeString(
                      "en-GB",
                      {
                        hour: "2-digit",
                        minute: "2-digit",
                      }
                    )}
                  </span>
                </button>
              ))}
            </div>
          )}

          <div className="consultation-form-fields">
            <label>
              Full name
              <input
                name="full_name"
                value={form.full_name}
                onChange={handleChange}
                required
                maxLength={150}
              />
            </label>

            <label>
              Email address
              <input
                type="email"
                name="email"
                value={form.email}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Phone number
              <input
                name="phone"
                value={form.phone}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Anything we should know?
              <textarea
                name="notes"
                value={form.notes}
                onChange={handleChange}
                rows={4}
                placeholder="Tell us what you would like help with..."
              />
            </label>
          </div>

          {error && (
            <p className="consultation-error">{error}</p>
          )}

          {success && (
            <p className="consultation-success">{success}</p>
          )}

          <Button
            type="submit"
            disabled={submitting || loading || !selectedSlot}
          >
            {submitting ? "Booking..." : "Confirm consultation"}
          </Button>
        </form>
      </section>
    </main>
  );
}

export default ConsultationBookingPage;