
import api from "./api";

export const wishlistService = {
  getWishlist: async () => {
    const response = await api.get("/accounts/wishlist/");
    return response.data;
  },

  toggleProduct: async (productId) => {
    const response = await api.post(
      `/accounts/wishlist/toggle/${productId}/`
    );
    return response.data;
  },

  removeItem: async (itemId) => {
    await api.delete(`/accounts/wishlist/${itemId}/remove/`);
  },
};
