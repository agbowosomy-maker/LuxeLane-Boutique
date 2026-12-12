import { useCallback, useEffect, useState } from "react";
import consultationService from "../services/consultationService";
import "../styles/my-consultations.css";

async function fetchMyBookings() {
  const data = await consultationService.getMyBookings();
  return data.results || data;
}

function MyConsultationsPage() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadBookings = useCallback(async () => {
    try {
      const rows = await fetchMyBookings();
      setBookings(rows);
    } catch {
      setError("Unable to load your consultations.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    Promise.resolve()
      .then(() => {
        if (!active) return null;
        return fetchMyBookings();
      })
      .then((rows) => {
        if (!active || !rows) return;
        setBookings(rows);
      })
      .catch(() => {
        if (!active) return;
        setError("Unable to load your consultations.");
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  async function handleCancel(id) {
    const confirmed = window.confirm(
      "Are you sure you want to cancel this consultation?"
    );

    if (!confirmed) return;

    try {
      await consultationService.cancelBooking(
        id,
        "Cancelled by customer"
      );

      await loadBookings();
    } catch (err) {
      setError(
        err.response?.data?.detail?.[0] ||
        "Unable to cancel this booking."
      );
    }
  }

  if (loading) {
    return <main className="my-consultations-page">Loading...</main>;
  }

  return (
    <main className="my-consultations-page">
      <header>
        <span>YOUR LUXELANE ACCOUNT</span>
        <h1>My consultations</h1>
        <p>View and manage your styling and beauty appointments.</p>
      </header>

      {error && <p className="consultation-error">{error}</p>}

      {bookings.length === 0 ? (
        <div className="my-consultations-empty">
          <h2>No consultations yet</h2>
          <p>Your booked appointments will appear here.</p>
        </div>
      ) : (
        <div className="my-consultations-list">
          {bookings.map((booking) => (
            <article
              className="my-consultation-card"
              key={booking.id}
            >
              <div>
                <span className="consultation-status">
                  {booking.status}
                </span>

                <h2>
                  {booking.slot_details?.consultation_type ===
                  "STYLING"
                    ? "Personal Styling"
                    : "Beauty Shade Match"}
                </h2>

                <p>
                  {new Date(
                    booking.slot_details.starts_at
                  ).toLocaleString("en-GB")}
                </p>

                <small>Reference: {booking.reference}</small>
              </div>

              {["PENDING", "CONFIRMED"].includes(booking.status) && (
                <button
                  type="button"
                  onClick={() => handleCancel(booking.id)}
                >
                  Cancel booking
                </button>
              )}
            </article>
          ))}
        </div>
      )}
    </main>
  );
}

export default MyConsultationsPage;