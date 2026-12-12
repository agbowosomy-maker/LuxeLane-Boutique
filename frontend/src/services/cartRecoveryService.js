import api from "./api";

export const updateRecoveryConsent = async (data) => {
  const response = await api.post(
    "/cart/recovery-consent/",
    data
  );

  return response.data;
};

export const getRecoveryDetails = async (token) => {
  const response = await api.get(
    `/cart/recovery/${token}/`
  );

  return response.data;
};

export const restoreRecoveredCart = async (token) => {
  const response = await api.post(
    `/cart/recovery/${token}/restore/`
  );

  return response.data;
};