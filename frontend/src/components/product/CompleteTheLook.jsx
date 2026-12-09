import { useEffect, useState } from "react";
import api from "../../services/api";
import ProductGrid from "../shop/ProductGrid";
import "../../styles/complete-the-look.css";

function CompleteTheLook({ product }) {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);

  const categorySlug = product?.category?.slug;
  const isLoading = Boolean(categorySlug) && loading;

  useEffect(() => {
    if (!categorySlug) {
      return;
    }

    const controller = new AbortController();

    async function fetchRelatedProducts() {
      try {
        setLoading(true);

        const response = await api.get("/catalog/products/", {
          params: {
            category: categorySlug,
            page_size: 8,
          },
          signal: controller.signal,
        });

        const data = response.data.results ?? response.data;

        const related = Array.isArray(data)
          ? data.filter((item) => item.id !== product?.id).slice(0, 4)
          : [];

        setProducts(related);
      } catch (error) {
        if (
          error.name !== "CanceledError" &&
          error.code !== "ERR_CANCELED"
        ) {
          setProducts([]);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    fetchRelatedProducts();

    return () => controller.abort();
  }, [product?.id, categorySlug]);

  if (!isLoading && !products.length) return null;

  return (
    <section className="complete-the-look">
      <div className="complete-the-look__heading">
        <span className="eyebrow">A LITTLE MORE TO EXPLORE</span>
        <h2>Complete the look</h2>
        <p>Discover more from this collection.</p>
      </div>

      <ProductGrid products={products} loading={isLoading} />
    </section>
  );
}

export default CompleteTheLook;
