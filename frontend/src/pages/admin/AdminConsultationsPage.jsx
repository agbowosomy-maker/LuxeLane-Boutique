import { useCallback, useEffect, useState } from "react";
import adminExperienceService from "../../services/adminExperienceService";
import "../../styles/admin-consultations.css";

async function fetchConsultationData() {
  const [bookingData, slotData] = await Promise.all([
    adminExperienceService.getConsultationBookings(),
    adminExperienceService.getConsultationSlots(),
  ]);

  return {
    bookings: bookingData.results || bookingData,
    slots: slotData.results || slotData,
  };
}

function AdminConsultationsPage() {
  const [bookings, setBookings] = useState([]);
  const [slots, setSlots] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [slotForm, setSlotForm] = useState({
    consultation_type: "STYLING",
    starts_at: "",
    ends_at: "",
    capacity: 1,
  });

  const applyConsultationData = useCallback((data) => {
    setBookings(data.bookings);
    setSlots(data.slots);
    setError("");
  }, []);

  const loadData = useCallback(async () => {
    setLoading(true);

    try {
      const data = await fetchConsultationData();
      applyConsultationData(data);
    } catch {
      setError("Unable to load consultation data.");
    } finally {
      setLoading(false);
    }
  }, [applyConsultationData]);

  useEffect(() => {
    let active = true;

    Promise.resolve()
      .then(() => {
        if (!active) return null;
        setLoading(true);
        return fetchConsultationData();
      })
      .then((data) => {
        if (!active || !data) return;
        applyConsultationData(data);
      })
      .catch(() => {
        if (!active) return;
        setError("Unable to load consultation data.");
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [applyConsultationData]);

  async function handleCreateSlot(event) {
    event.preventDefault();
    setError("");

    try {
      await adminExperienceService.createConsultationSlot({
        ...slotForm,
        capacity: Number(slotForm.capacity),
      });

      setSlotForm({
        consultation_type: "STYLING",
        starts_at: "",
        ends_at: "",
        capacity: 1,
      });

      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to create the appointment slot."
      );
    }
  }

  async function updateStatus(id, status) {
    try {
      await adminExperienceService.updateConsultationBooking(
        id,
        { status }
      );

      await loadData();
    } catch {
      setError("Unable to update the booking.");
    }
  }

  return (
    <main className="admin-consultations">
      <header>
        <span>ADMINISTRATION</span>
        <h1>Consultations</h1>
        <p>Manage availability and customer appointments.</p>
      </header>

      {error && <p className="admin-consultation-error">{error}</p>}

      <section className="admin-consultation-panel">
        <h2>Create an appointment slot</h2>

        <form onSubmit={handleCreateSlot}>
          <label>
            Consultation type
            <select
              value={slotForm.consultation_type}
              onChange={(event) =>
                setSlotForm({
                  ...slotForm,
                  consultation_type: event.target.value,
                })
              }
            >
              <option value="STYLING">Personal Styling</option>
              <option value="SHADE_MATCH">Beauty Shade Match</option>
            </select>
          </label>

          <label>
            Starts at
            <input
              type="datetime-local"
              value={slotForm.starts_at}
              onChange={(event) =>
                setSlotForm({
                  ...slotForm,
                  starts_at: event.target.value,
                })
              }
              required
            />
          </label>

          <label>
            Ends at
            <input
              type="datetime-local"
              value={slotForm.ends_at}
              onChange={(event) =>
                setSlotForm({
                  ...slotForm,
                  ends_at: event.target.value,
                })
              }
              required
            />
          </label>

          <label>
            Capacity
            <input
              type="number"
              min="1"
              value={slotForm.capacity}
              onChange={(event) =>
                setSlotForm({
                  ...slotForm,
                  capacity: event.target.value,
                })
              }
              required
            />
          </label>

          <button type="submit">Create slot</button>
        </form>
      </section>

      <section className="admin-consultation-panel">
        <h2>Appointment slots</h2>

        {loading ? (
          <p>Loading...</p>
        ) : (
          <div className="admin-consultation-table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Type</th>
                  <th>Starts</th>
                  <th>Ends</th>
                  <th>Capacity</th>
                  <th>Availability</th>
                </tr>
              </thead>

              <tbody>
                {slots.map((slot) => (
                  <tr key={slot.id}>
                    <td>{slot.consultation_type}</td>
                    <td>{new Date(slot.starts_at).toLocaleString()}</td>
                    <td>{new Date(slot.ends_at).toLocaleString()}</td>
                    <td>{slot.capacity}</td>
                    <td>{slot.remaining_capacity}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <section className="admin-consultation-panel">
        <h2>Customer bookings</h2>

        {loading ? (
          <p>Loading...</p>
        ) : bookings.length === 0 ? (
          <p>No consultation bookings yet.</p>
        ) : (
          <div className="admin-consultation-table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Customer</th>
                  <th>Appointment</th>
                  <th>Email</th>
                  <th>Status</th>
                  <th>Update</th>
                </tr>
              </thead>

              <tbody>
                {bookings.map((booking) => (
                  <tr key={booking.id}>
                    <td>{booking.full_name}</td>
                    <td>
                      {new Date(
                        booking.slot_details.starts_at
                      ).toLocaleString()}
                    </td>
                    <td>{booking.email}</td>
                    <td>{booking.status}</td>
                    <td>
                      <select
                        value={booking.status}
                        onChange={(event) =>
                          updateStatus(
                            booking.id,
                            event.target.value
                          )
                        }
                      >
                        <option value="PENDING">Pending</option>
                        <option value="CONFIRMED">Confirmed</option>
                        <option value="COMPLETED">Completed</option>
                        <option value="CANCELLED">Cancelled</option>
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}

export default AdminConsultationsPage;