import api from "./api";

const adminOrderService = {
  getOrders: (params = {}) =>
    api.get("/orders/admin/", { params }),

  getOrder: (reference) =>
    api.get(`/orders/admin/${reference}/`),

  updateTracking: (reference, data) =>
    api.patch(
      `/orders/admin/${reference}/tracking/`,
      data
    ),

  refundOrder: (reference, data) =>
    api.post(
      `/payments/admin/orders/${reference}/refund/`,
      data
    ),

  getRefundHistory: (reference) =>
    api.get(
      `/payments/admin/orders/${reference}/refunds/`
    ),

  getReturns: (params = {}) =>
    api.get("/returns/admin/", { params }),

  updateReturn: (returnId, data) =>
    api.patch(
      `/returns/admin/${returnId}/`,
      data
    ),

  restockReturn: (inspectionId) =>
    api.post(
      `/returns/admin/inspections/${inspectionId}/restock/`
    ),
};

export default adminOrderService;