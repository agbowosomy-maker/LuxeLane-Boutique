import { Link } from "react-router-dom";
import { Heart } from "lucide-react";
import { formatCurrency } from "../../utils/formatCurrency";
import {
  getProductImage,
  getProductBrand,
  getProductPrice,
  getProductComparePrice,
} from "../../utils/productHelpers";
import { addRecentlyViewed } from "../../utils/recentlyViewed";
import "../../styles/product-card.css";

function ProductCard({ product }) {
  const image = getProductImage(product);
  const brand = getProductBrand(product);
  const price = getProductPrice(product);
  const comparePrice = getProductComparePrice(product);

  const productLink = `/product/${product.slug}`;

  function handleProductClick() {
    addRecentlyViewed(product);
  }

  return (
    <article className="product-card">
      <Link
        to={productLink}
        className="product-card__image-wrap"
        onClick={handleProductClick}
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

        {product.is_new_arrival && (
          <span className="product-card__badge">
            New
          </span>
        )}

        {product.is_trending && (
          <span className="product-card__badge product-card__badge--trending">
            Trending
          </span>
        )}
      </Link>

      <button
        type="button"
        className="product-card__wishlist"
        aria-label={`Add ${product.name} to wishlist`}
        title="Wishlist functionality coming in a later phase"
        disabled
      >
        <Heart size={18} />
      </button>

      <div className="product-card__details">
        {brand && (
          <span className="product-card__brand">
            {brand}
          </span>
        )}

        <Link
          to={productLink}
          className="product-card__name"
          onClick={handleProductClick}
        >
          {product.name}
        </Link>

        <div className="product-card__prices">
          <span className="product-card__price">
            {formatCurrency(price)}
          </span>

          {comparePrice && (
            <span className="product-card__compare-price">
              {formatCurrency(comparePrice)}
            </span>
          )}
        </div>
      </div>
    </article>
  );
}

export default ProductCard;