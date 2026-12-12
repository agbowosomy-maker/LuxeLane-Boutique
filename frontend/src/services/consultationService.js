import api from "./api";

const consultationService = {
  getAvailableSlots: async (type = "") => {
    const response = await api.get("/consultations/slots/", {
      params: type ? { type } : {},
    });

    return response.data;
  },

  getMyBookings: async () => {
    const response = await api.get("/consultations/bookings/");
    return response.data;
  },

  createBooking: async (bookingData) => {
    const response = await api.post(
      "/consultations/bookings/create/",
      bookingData
    );

    return response.data;
  },

  cancelBooking: async (bookingId, reason = "") => {
    const response = await api.post(
      `/consultations/bookings/${bookingId}/cancel/`,
      { reason }
    );

    return response.data;
  },
};

export default consultationService;