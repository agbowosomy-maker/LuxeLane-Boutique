import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../../services/api";

function FeaturedBrands() {
  const [brands, setBrands] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const controller = new AbortController();

    async function fetchBrands() {
      try {
        const response = await api.get("/catalog/brands/", {
          signal: controller.signal,
        });

        const data = response.data.results ?? response.data;

        const featured = Array.isArray(data)
          ? data.filter((brand) => brand.is_featured)
          : [];

        setBrands(featured);
      } catch (error) {
        if (error.name !== "CanceledError" && error.code !== "ERR_CANCELED") {
          setBrands([]);
        }
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }

    fetchBrands();

    return () => controller.abort();
  }, []);

  if (loading || brands.length === 0) return null;

  return (
    <section className="home-section featured-brands">
      <div className="section-heading section-heading--center">
        <div>
          <span className="eyebrow">THE NAMES YOU LOVE</span>
          <h2>Featured brands</h2>
          <p>Discover labels worth knowing.</p>
        </div>
      </div>

      <div className="featured-brands__grid">
        {brands.map((brand) => (
          <Link
            to={`/shop?brand=${encodeURIComponent(brand.slug)}`}
            key={brand.id}
            className="featured-brand"
          >
            {brand.logo ? (
              <img src={brand.logo} alt={brand.name} loading="lazy" />
            ) : (
              <span>{brand.name}</span>
            )}
          </Link>
        ))}
      </div>
    </section>
  );
}

export default FeaturedBrands;