import useRecentlyViewed from "../../hooks/useRecentlyViewed";
import ProductGrid from "./ProductGrid";
import "../../styles/recently-viewed.css";

function RecentlyViewed() {
  const products = useRecentlyViewed();

  if (!products.length) return null;

  return (
    <section className="recently-viewed">
      <div className="recently-viewed__heading">
        <span className="eyebrow">PICK UP WHERE YOU LEFT OFF</span>
        <h2>Recently viewed</h2>
      </div>

      <ProductGrid products={products} loading={false} />
    </section>
  );
}

export default RecentlyViewed;