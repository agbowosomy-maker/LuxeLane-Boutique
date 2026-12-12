import api from "./api";

const adminExperienceService = {
  getConsultationSlots: async () => {
    const response = await api.get(
      "/admin/consultations/slots/"
    );
    return response.data;
  },

  createConsultationSlot: async (data) => {
    const response = await api.post(
      "/admin/consultations/slots/",
      data
    );
    return response.data;
  },

  updateConsultationSlot: async (id, data) => {
    const response = await api.patch(
      `/admin/consultations/slots/${id}/`,
      data
    );
    return response.data;
  },

  getConsultationBookings: async (status = "") => {
    const response = await api.get(
      "/admin/consultations/bookings/",
      { params: status ? { status } : {} }
    );
    return response.data;
  },

  updateConsultationBooking: async (id, data) => {
    const response = await api.patch(
      `/admin/consultations/bookings/${id}/`,
      data
    );
    return response.data;
  },

  getEditorialPosts: async () => {
    const response = await api.get("/admin/editorial/posts/");
    return response.data;
  },

  createEditorialPost: async (data) => {
    const response = await api.post(
      "/admin/editorial/posts/",
      data
    );
    return response.data;
  },

  updateEditorialPost: async (id, data) => {
    const response = await api.patch(
      `/admin/editorial/posts/${id}/`,
      data
    );
    return response.data;
  },

  deleteEditorialPost: async (id) => {
    return api.delete(`/admin/editorial/posts/${id}/`);
  },

  getFAQs: async () => {
    const response = await api.get("/admin/editorial/faqs/");
    return response.data;
  },

  createFAQ: async (data) => {
    const response = await api.post(
      "/admin/editorial/faqs/",
      data
    );
    return response.data;
  },

  updateFAQ: async (id, data) => {
    const response = await api.patch(
      `/admin/editorial/faqs/${id}/`,
      data
    );
    return response.data;
  },
};

export default adminExperienceService;