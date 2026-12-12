
import api from "./api";

export const getMyReturns = async () => {
  const response = await api.get("/returns/");
  return response.data;
};

export const getReturnDetails = async (reference) => {
  const response = await api.get(`/returns/${reference}/`);
  return response.data;
};

export const submitReturnRequest = async (formData) => {
  const response = await api.post(
    "/returns/create/",
    formData,
    {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    }
  );

  return response.data;
};

export const updateReturnRequest = async (reference, data) => {
  const response = await api.patch(
    `/returns/admin/${reference}/`,
    data
  );

  return response.data;
};

export const getAdminReturns = async (status = "") => {
  const response = await api.get("/returns/admin/", {
    params: status ? { status } : {},
  });

  return response.data;
};
