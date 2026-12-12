
import api from "./api";

export const reviewService = {
  getProductReviews: async (productId) => {
    const response = await api.get(
      `/reviews/products/${productId}/`
    );
    return response.data;
  },

  createReview: async (data) => {
    const response = await api.post("/reviews/create/", data);
    return response.data;
  },
};
