
import api from "./api";

export const accountService = {
  getProfile: async () => {
    const response = await api.get("/accounts/profile/");
    return response.data;
  },

  updateProfile: async (data) => {
    const response = await api.patch("/accounts/profile/", data);
    return response.data;
  },

  getAddresses: async () => {
    const response = await api.get("/accounts/addresses/");
    return response.data;
  },

  createAddress: async (data) => {
    const response = await api.post("/accounts/addresses/", data);
    return response.data;
  },

  updateAddress: async (id, data) => {
    const response = await api.patch(`/accounts/addresses/${id}/`, data);
    return response.data;
  },

  deleteAddress: async (id) => {
    await api.delete(`/accounts/addresses/${id}/`);
  },

  setDefaultAddress: async (id) => {
    const response = await api.post(
      `/accounts/addresses/${id}/default/`
    );
    return response.data;
  },
};
