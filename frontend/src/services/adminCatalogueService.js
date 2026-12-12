import api from "./api";

const adminCatalogueService = {
  getProducts: (params = {}) =>
    api.get("/catalog/products/", { params }),

  getProduct: (id) =>
    api.get(`/catalog/products/${id}/`),

  createProduct: (data) =>
    api.post("/catalog/products/", data),

  updateProduct: (id, data) =>
    api.patch(`/catalog/products/${id}/`, data),

  getBrands: () =>
    api.get("/catalog/brands/"),

  getCategories: () =>
    api.get("/catalog/categories/"),

  uploadImage: (productId, file) => {
    const formData = new FormData();

    formData.append("product", productId);
    formData.append("image", file);

    return api.post(
      "/catalog/product-images/",
      formData
    );
  },

  previewCSV: (file) => {
    const formData = new FormData();

    formData.append("file", file);

    return api.post(
      "/admin/inventory/products/csv-preview/",
      formData
    );
  },

  getInventorySummary: () =>
    api.get("/admin/inventory/summary/"),

  getLowStock: () =>
    api.get("/admin/inventory/low-stock/"),

  updateStock: (variantId, stockQuantity) =>
    api.patch(
      `/admin/inventory/variants/${variantId}/stock/`,
      { stock_quantity: stockQuantity }
    ),

  getCatalogueSources: () =>
    api.get("/admin/inventory/catalogue-sources/"),
};

export default adminCatalogueService;