import api from "./api";

const GUEST_TOKEN_KEY = "luxelane_guest_cart_token";

export const updateRecoveryConsent = async (data) => {
  const response = await api.post(
    "/cart/recovery-consent/",
    data
  );

  return response.data;
};

export const getRecoveryDetails = async (token) => {
  const response = await api.get(
    `/cart/recovery/${encodeURIComponent(token)}/`
  );

  return response.data;
};

export const restoreRecoveredCart = async (token) => {
  const response = await api.post(
    `/cart/recovery/${encodeURIComponent(token)}/restore/`
  );

  const cartToken =
    response.headers["x-cart-token"] ||
    response.headers["X-Cart-Token"];

  if (cartToken) {
    localStorage.setItem(GUEST_TOKEN_KEY, cartToken);
  }

  return response.data;
};