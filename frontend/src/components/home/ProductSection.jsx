import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight, Heart } from "lucide-react";
import api from "../../services/api";
import { formatCurrency } from "../../utils/formatCurrency";


function getProductImage(product) {
  if (product.primary_image?.image) {
    return product.primary_image.image;
  }

  if (product.primary_image?.image_url) {
    return product.primary_image.image_url;
  }

  if (product.primary_image_url) {
    return product.primary_image_url;
  }

  const primary = product.images?.find((image) => image.is_primary);
  return primary?.image_url || primary?.image || "";
}

function ProductSection({ title, eyebrow, description, filter }) {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    async function fetchProducts() {
      setLoading(true);
      setError(false);

      try {
        const response = await api.get("/catalog/products/", {
          params: {
            ...filter,
            page_size: 8,
          },
          signal: controller.signal,
        });

        const data = response.data.results ?? response.data;
        setProducts(Array.isArray(data) ? data : []);
      } catch (err) {
        if (err.name !== "CanceledError" && err.code !== "ERR_CANCELED") {
          setError(true);
        }
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }

    fetchProducts();

    return () => controller.abort();
  }, [filter]);

  return (
    <section className="home-section product-section">
      <div className="section-heading">
        <div>
          <span className="eyebrow">{eyebrow}</span>
          <h2>{title}</h2>
          <p>{description}</p>
        </div>

        <Link to="/shop" className="text-link">
          Shop all <ArrowRight size={16} />
        </Link>
      </div>

      {loading ? (
        <div className="product-grid">
          {Array.from({ length: 4 }).map((_, index) => (
            <div className="product-skeleton" key={index} />
          ))}
        </div>
      ) : error ? (
        <p className="section-message">
          Products could not be loaded. Please try again later.
        </p>
      ) : products.length === 0 ? (
        <p className="section-message">
          New pieces are being added. Check back soon.
        </p>
      ) : (
        <div className="product-grid">
          {products.map((product) => {
            const image = getProductImage(product);

            return (
              <article className="product-card" key={product.id}>
                <Link
                  to={`/product/${product.slug}`}
                  className="product-card__image-wrap"
                >
                  {image ? (
                    <img
                      src={image}
                      alt={product.name}
                      className="product-card__image"
                      loading="lazy"
                    />
                  ) : (
                    <div className="product-card__image-placeholder">
                      <span>LuxeLane</span>
                    </div>
                  )}
                </Link>

                <button
                  type="button"
                  className="product-card__wishlist"
                  aria-label={`Add ${product.name} to wishlist`}
                  onClick={() => {
                    window.dispatchEvent(
                      new CustomEvent("wishlist:add", {
                        detail: { product },
                      })
                    );
                  }}
                >
                  <Heart size={18} />
                </button>

                {product.brand?.name && (
                  <span className="product-card__brand">
                    {product.brand.name}
                  </span>
                )}

                <Link
                  to={`/product/${product.slug}`}
                  className="product-card__name"
                >
                  {product.name}
                </Link>

                <span className="product-card__price">
                  {formatCurrency(product.price)}
                </span>
              </article>
            );
          })}
        </div>
      )}
    </section>
  );
}

export default ProductSection;