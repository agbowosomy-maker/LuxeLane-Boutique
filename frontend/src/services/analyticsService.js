import api from "./api";

const analyticsService = {
  getOverview: (params = {}) =>
    api.get("/admin/analytics/overview/", { params }),

  getSalesTrend: (params = {}) =>
    api.get("/admin/analytics/sales-trend/", { params }),

  getProductBreakdown: (params = {}) =>
    api.get("/admin/analytics/product-breakdown/", { params }),
};

export default analyticsService;