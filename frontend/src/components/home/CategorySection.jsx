import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import api from "../../services/api";

function CategorySection() {
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    async function fetchCategories() {
      try {
        const response = await api.get("/catalog/categories/", {
          signal: controller.signal,
        });

        const data = response.data.results ?? response.data;

        setCategories(Array.isArray(data) ? data : []);
      } catch (err) {
        if (
          err.name !== "CanceledError" &&
          err.code !== "ERR_CANCELED"
        ) {
          setError(true);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    fetchCategories();

    return () => controller.abort();
  }, []);

  return (
    <section className="home-section category-section">
      <div className="section-heading">
        <div>
          <span className="eyebrow">FIND YOUR NEXT FAVOURITE</span>
          <h2>Shop by category</h2>
          <p>Explore the pieces that make your style your own.</p>
        </div>

        <Link to="/shop" className="text-link">
          View everything <ArrowRight size={16} />
        </Link>
      </div>

      {loading ? (
        <div className="category-grid">
          {[1, 2, 3, 4, 5].map((item) => (
            <div className="category-skeleton" key={item} />
          ))}
        </div>
      ) : error ? (
        <p className="section-message">
          We couldn't load the categories. Please refresh the page.
        </p>
      ) : categories.length === 0 ? (
        <p className="section-message">
          Categories will appear here as soon as they are available.
        </p>
      ) : (
        <div className="category-grid">
          {categories.map((category, index) => (
            <Link
              to={`/shop?category=${encodeURIComponent(category.slug)}`}
              className={`category-tile category-tile--${index % 5}`}
              key={category.id}
            >
              {category.image_url || category.image?.url || category.image ? (
                <img
                  src={
                    category.image_url ||
                    category.image?.url ||
                    category.image
                  }
                  alt=""
                  className="category-tile__image"
                  loading="lazy"
                  onError={(event) => {
                    event.currentTarget.remove();
                  }}
                />
              ) : null}

              <div className="category-tile__shade" />

              <div className="category-tile__content">
                <h3>{category.name}</h3>
                <span>
                  Explore <ArrowRight size={15} />
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </section>
  );
}

export default CategorySection;