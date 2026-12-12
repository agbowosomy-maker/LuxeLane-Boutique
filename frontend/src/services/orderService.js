
import api from "./api";

const orderService = {
    async getMyOrders(params = {}) {
        const response = await api.get("/orders/", {
            params,
        });

        return response.data;
    },

    async getOrder(reference) {
        const response = await api.get(
            `/orders/${reference}/`
        );

        return response.data;
    },

    async lookupGuestOrder(reference, email) {
        const response = await api.post(
            "/orders/guest-lookup/",
            {
                reference,
                email,
            }
        );

        return response.data;
    },

    async updateTracking(reference, data) {
        const response = await api.patch(
            `/orders/admin/${reference}/tracking/`,
            data
        );

        return response.data;
    },
};

export default orderService;
