
import api from "./api";

export const adminService = {
  getOverview: async () => {
    const response = await api.get("/admin/overview/");
    return response.data;
  },

  getRecentOrders: async () => {
    const response = await api.get("/admin/recent-orders/");
    return response.data;
  },

  checkHealth: async () => {
    const response = await api.get("/admin/health/");
    return response.data;
  },
};
