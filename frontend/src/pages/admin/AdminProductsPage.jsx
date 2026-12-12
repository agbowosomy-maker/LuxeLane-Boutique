import { useCallback, useEffect, useState } from "react";
import {
  Plus,
  Search,
  Pencil,
  Upload,
  ImagePlus,
  Package,
  X,
  RefreshCw,
} from "lucide-react";

import adminCatalogueService from "../../services/adminCatalogueService";
import "../../styles/admin-products.css";


const formatNaira = (value) =>
  new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));


function ProductForm({
  product,
  brands,
  categories,
  onClose,
  onSaved,
}) {
  const [form, setForm] = useState({
    name: product?.name || "",
    description: product?.description || "",
    price: product?.price || "",
    compare_at_price: product?.compare_at_price || "",
    brand_id: product?.brand?.id || product?.brand_id || "",
    category_id: product?.category?.id || product?.category_id || "",
  });

  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const update = (field, value) => {
    setForm((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const submit = async (event) => {
    event.preventDefault();
    setSaving(true);
    setError("");

    try {
      const payload = {
        ...form,
        price: Number(form.price),
        compare_at_price: form.compare_at_price
          ? Number(form.compare_at_price)
          : null,
        brand_id: Number(form.brand_id),
        category_id: Number(form.category_id),
      };

      if (product?.id) {
        await adminCatalogueService.updateProduct(
          product.id,
          payload
        );
      } else {
        await adminCatalogueService.createProduct(payload);
      }

      await onSaved();
      onClose();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to save this product. Check the fields and try again."
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="product-modal-backdrop">
      <form className="product-modal" onSubmit={submit}>
        <div className="product-modal-heading">
          <div>
            <span>CATALOGUE MANAGEMENT</span>
            <h2>{product ? "Edit product" : "Add a product"}</h2>
          </div>

          <button
            type="button"
            className="product-modal-close"
            onClick={onClose}
            aria-label="Close product form"
          >
            <X size={20} />
          </button>
        </div>

        {error && (
          <div className="product-form-error">
            {error}
          </div>
        )}

        <label>
          Product name
          <input
            required
            value={form.name}
            onChange={(event) =>
              update("name", event.target.value)
            }
          />
        </label>

        <label>
          Description
          <textarea
            rows={4}
            value={form.description}
            onChange={(event) =>
              update("description", event.target.value)
            }
          />
        </label>

        <div className="product-form-grid">
          <label>
            Price (₦)
            <input
              type="number"
              min="0"
              step="0.01"
              required
              value={form.price}
              onChange={(event) =>
                update("price", event.target.value)
              }
            />
          </label>

          <label>
            Compare-at price (₦)
            <input
              type="number"
              min="0"
              step="0.01"
              value={form.compare_at_price}
              onChange={(event) =>
                update("compare_at_price", event.target.value)
              }
            />
          </label>
        </div>

        <label>
          Brand
          <select
            required
            value={form.brand_id}
            onChange={(event) =>
              update("brand_id", event.target.value)
            }
          >
            <option value="">Select a brand</option>
            {brands.map((brand) => (
              <option key={brand.id} value={brand.id}>
                {brand.name}
              </option>
            ))}
          </select>
        </label>

        <label>
          Category
          <select
            required
            value={form.category_id}
            onChange={(event) =>
              update("category_id", event.target.value)
            }
          >
            <option value="">Select a category</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </label>

        <div className="product-modal-actions">
          <button
            type="button"
            className="product-cancel-button"
            onClick={onClose}
          >
            Cancel
          </button>

          <button
            type="submit"
            className="product-save-button"
            disabled={saving}
          >
            {saving ? "Saving..." : "Save product"}
          </button>
        </div>
      </form>
    </div>
  );
}


export default function AdminProductsPage() {
  const [products, setProducts] = useState([]);
  const [brands, setBrands] = useState([]);
  const [categories, setCategories] = useState([]);

  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [selectedProduct, setSelectedProduct] = useState(null);
  const [showForm, setShowForm] = useState(false);

  const [imageProduct, setImageProduct] = useState(null);
  const [imageFile, setImageFile] = useState(null);
  const [imageError, setImageError] = useState("");

  const [csvFile, setCsvFile] = useState(null);
  const [csvPreview, setCsvPreview] = useState(null);
  const [csvLoading, setCsvLoading] = useState(false);

  const loadProducts = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [productResponse, brandResponse, categoryResponse] =
        await Promise.all([
          adminCatalogueService.getProducts({
            search,
            page_size: 100,
          }),
          adminCatalogueService.getBrands(),
          adminCatalogueService.getCategories(),
        ]);

      setProducts(
        productResponse.data.results || productResponse.data
      );

      setBrands(
        brandResponse.data.results || brandResponse.data
      );

      setCategories(
        categoryResponse.data.results || categoryResponse.data
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load products."
      );
    } finally {
      setLoading(false);
    }
  }, [search]);

  useEffect(() => {
    const timer = setTimeout(loadProducts, 300);
    return () => clearTimeout(timer);
  }, [loadProducts]);

  const openCreate = () => {
    setSelectedProduct(null);
    setShowForm(true);
  };

  const openEdit = (product) => {
    setSelectedProduct(product);
    setShowForm(true);
  };

  const uploadImage = async () => {
    if (!imageProduct || !imageFile) return;

    setImageError("");

    try {
      await adminCatalogueService.uploadImage(
        imageProduct.id,
        imageFile
      );

      setImageProduct(null);
      setImageFile(null);

      await loadProducts();
    } catch (err) {
      setImageError(
        err.response?.data?.detail ||
        "Image upload failed. Check the image and try again."
      );
    }
  };

  const previewCSV = async () => {
    if (!csvFile) return;

    setCsvLoading(true);
    setCsvPreview(null);

    try {
      const response =
        await adminCatalogueService.previewCSV(csvFile);

      setCsvPreview(response.data);
    } catch (err) {
      setCsvPreview({
        message:
          err.response?.data?.detail ||
          "Unable to validate this CSV file.",
        errors: err.response?.data?.errors || [],
      });
    } finally {
      setCsvLoading(false);
    }
  };

  return (
    <div className="admin-products">

      <div className="products-heading">
        <div>
          <span className="products-eyebrow">
            STORE MANAGEMENT
          </span>
          <h1>Products</h1>
          <p>
            Manage the LuxeLane product catalogue.
          </p>
        </div>

        <button
          className="products-primary-button"
          onClick={openCreate}
        >
          <Plus size={18} />
          Add product
        </button>
      </div>

      <div className="products-toolbar">
        <div className="products-search">
          <Search size={18} />

          <input
            value={search}
            onChange={(event) =>
              setSearch(event.target.value)
            }
            placeholder="Search products..."
          />
        </div>

        <button
          className="products-refresh-button"
          onClick={loadProducts}
          disabled={loading}
        >
          <RefreshCw size={16} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="products-error">
          {error}
        </div>
      )}

      <section className="products-table-panel">
        <div className="products-table-heading">
          <h2>Product catalogue</h2>
          <span>{products.length} loaded products</span>
        </div>

        {loading ? (
          <div className="products-empty">
            Loading products...
          </div>
        ) : products.length ? (
          <div className="products-table-scroll">
            <table className="products-table">
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Brand</th>
                  <th>Price</th>
                  <th>Category</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                {products.map((product) => (
                  <tr key={product.id}>
                    <td>
                      <div className="products-product-cell">
                        {product.primary_image ? (
                          <img
                            src={product.primary_image}
                            alt={product.name}
                          />
                        ) : (
                          <div className="products-image-placeholder">
                            <Package size={20} />
                          </div>
                        )}

                        <div>
                          <strong>{product.name}</strong>
                          <small>{product.slug}</small>
                        </div>
                      </div>
                    </td>

                    <td>
                      {product.brand?.name || "—"}
                    </td>

                    <td>
                      {formatNaira(product.price)}
                    </td>

                    <td>
                      {product.category?.name || "—"}
                    </td>

                    <td>
                      <div className="products-actions">
                        <button
                          onClick={() => openEdit(product)}
                          aria-label={`Edit ${product.name}`}
                        >
                          <Pencil size={16} />
                        </button>

                        <button
                          onClick={() => {
                            setImageProduct(product);
                            setImageFile(null);
                            setImageError("");
                          }}
                          aria-label={`Upload image for ${product.name}`}
                        >
                          <ImagePlus size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="products-empty">
            No products found.
          </div>
        )}
      </section>

      <section className="products-upload-panel">
        <div>
          <span className="products-eyebrow">
            BULK CATALOGUE
          </span>

          <h2>Import products using CSV</h2>

          <p>
            Upload a product spreadsheet to validate its
            contents before importing.
          </p>
        </div>

        <div className="products-csv-controls">
          <input
            type="file"
            accept=".csv,text/csv"
            onChange={(event) => {
              setCsvFile(event.target.files?.[0] || null);
              setCsvPreview(null);
            }}
          />

          <button
            className="products-secondary-button"
            disabled={!csvFile || csvLoading}
            onClick={previewCSV}
          >
            <Upload size={17} />
            {csvLoading ? "Validating..." : "Preview CSV"}
          </button>
        </div>

        {csvPreview && (
          <div className="products-csv-result">
            <strong>{csvPreview.message}</strong>

            {csvPreview.valid_count !== undefined && (
              <p>
                Valid rows: {csvPreview.valid_count}
                {" · "}
                Invalid rows: {csvPreview.invalid_count}
              </p>
            )}

            {csvPreview.errors?.map((item, index) => (
              <p key={index}>
                Row {item.line}: {item.error}
              </p>
            ))}

            <small>
              This is a validation preview. No products have
              been imported yet.
            </small>
          </div>
        )}
      </section>

      {imageProduct && (
        <div className="product-modal-backdrop">
          <div className="product-modal">
            <div className="product-modal-heading">
              <div>
                <span>PRODUCT MEDIA</span>
                <h2>Upload product image</h2>
              </div>

              <button
                className="product-modal-close"
                onClick={() => setImageProduct(null)}
                aria-label="Close image upload"
              >
                <X size={20} />
              </button>
            </div>

            <p>{imageProduct.name}</p>

            <label>
              Select an image
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                onChange={(event) =>
                  setImageFile(event.target.files?.[0] || null)
                }
              />
            </label>

            {imageError && (
              <div className="product-form-error">
                {imageError}
              </div>
            )}

            <div className="product-modal-actions">
              <button
                className="product-cancel-button"
                onClick={() => setImageProduct(null)}
              >
                Cancel
              </button>

              <button
                className="product-save-button"
                disabled={!imageFile}
                onClick={uploadImage}
              >
                Upload image
              </button>
            </div>
          </div>
        </div>
      )}

      {showForm && (
        <ProductForm
          product={selectedProduct}
          brands={brands}
          categories={categories}
          onClose={() => setShowForm(false)}
          onSaved={loadProducts}
        />
      )}

    </div>
  );
}