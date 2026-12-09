import ProductCard from "./ProductCard";
import "../../styles/product-grid.css";

function ProductGrid({ products, loading }) {
  if (loading) {
    return (
      <div className="shop-product-grid">
        {Array.from({ length: 8 }).map((_, index) => (
          <div className="shop-product-skeleton" key={index} />
        ))}
      </div>
    );
  }

  if (!products.length) {
    return (
      <div className="shop-empty-state">
        <h3>No products found</h3>
        <p>
          We couldn't find products matching those filters.
          Try changing your search or clearing some filters.
        </p>
      </div>
    );
  }

  return (
    <div className="shop-product-grid">
      {products.map((product) => (
        <ProductCard
          key={product.id}
          product={product}
        />
      ))}
    </div>
  );
}

export default ProductGrid;