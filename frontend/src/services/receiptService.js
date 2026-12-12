
import api from "./api";

export const getOrderReceipt = async (reference, email = "") => {
  const response = await api.get(
    `/orders/${reference}/receipt/`,
    {
      params: email ? { email } : {},
    }
  );

  return response.data;
};
