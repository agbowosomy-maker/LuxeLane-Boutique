import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { ChevronRight } from "lucide-react";

import api from "../../services/api";
import { formatCurrency } from "../../utils/formatCurrency";
import { addRecentlyViewed } from "../../utils/recentlyViewed";
import useCart from "../../hooks/useCart"; // <--- ADDED

import ProductGallery from "../../components/product/ProductGallery";
import VariantSelector from "../../components/product/VariantSelector";
import SizeGuide from "../../components/product/SizeGuide";
import ShadeFinder from "../../components/product/ShadeFinder";
import ProductInformation from "../../components/product/ProductInformation";
import BackInStockForm from "../../components/product/BackInStockForm";
import CompleteTheLook from "../../components/product/CompleteTheLook";

import "../../styles/product-detail.css";

function ProductDetailPage() {
  const { slug } = useParams();
  
  // <--- ADDED CART HOOK AND STATE ---
  const { addToCart } = useCart();
  const [addingToCart, setAddingToCart] = useState(false);
  const [cartMessage, setCartMessage] = useState("");

  const [product, setProduct] = useState(null);
  const [selections, setSelections] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    async function fetchProduct() {
      setLoading(true);
      setError(false);
      setProduct(null);
      setSelections({});

      try {
        const response = await api.get(
          `/catalog/products/${slug}/`,
          {
            signal: controller.signal,
          }
        );

        const data = response.data;

        setProduct(data);

        const variants = data.variants || [];

        if (variants.length) {
          const initialVariant =
            variants.find((variant) => variant.stock_quantity > 0) ||
            variants[0];

          setSelections({
            size: initialVariant.size || "",
            color: initialVariant.color_or_shade_name || "",
          });
        }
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

    fetchProduct();

    return () => controller.abort();
  }, [slug]);

  const variants = product?.variants || [];

  const selectedVariant = useMemo(() => {
    if (!variants.length) return null;

    return (
      variants.find((variant) => {
        const sizeMatches =
          !variant.size || variant.size === selections.size;

        const colourMatches =
          !variant.color_or_shade_name ||
          variant.color_or_shade_name === selections.color;

        return sizeMatches && colourMatches;
      }) || null
    );
  }, [variants, selections]);

  useEffect(() => {
    if (product) {
      addRecentlyViewed(product);
    }
  }, [product]);

  function handleSelectionChange(type, value) {
    setSelections((current) => ({
      ...current,
      [type]: value,
    }));
  }

  function handleShadeSelect(variant) {
    setSelections({
      size: variant.size || "",
      color: variant.color_or_shade_name || "",
    });
  }

  if (loading) {
    return (
      <main className="product-detail-loading">
        <div className="product-detail-loading__image" />
        <div className="product-detail-loading__content">
          <div />
          <div />
          <div />
          <div />
        </div>
      </main>
    );
  }

  if (error || !product) {
    return (
      <main className="product-detail-error">
        <span className="eyebrow">LUXELANE COLLECTION</span>
        <h1>We couldn't find that product.</h1>
        <p>
          It may have been removed or the link may no longer be valid.
        </p>
        <Link to="/shop" className="button button--dark">
          Return to shop
        </Link>
      </main>
    );
  }

  const hasVariants = variants.length > 0;

  const stockQuantity = hasVariants
    ? selectedVariant?.stock_quantity ?? 0
    : Number(product.stock_quantity ?? 0);

  const price = selectedVariant?.price_override
    ? Number(selectedVariant.price_override)
    : Number(product.price);

  const comparePrice = Number(product.compare_at_price);

  const productType = (product.product_type || "").toLowerCase();

  const isBeauty =
    productType.includes("beauty") ||
    productType.includes("makeup") ||
    productType.includes("cosmetic") ||
    productType.includes("skincare");

  const isClothingOrShoes =
    productType.includes("clothing") ||
    productType.includes("apparel") ||
    productType.includes("fashion") ||
    productType.includes("shoe") ||
    productType.includes("footwear") ||
    productType.includes("trainer");

  const variantNeedsSelection =
    hasVariants && !selectedVariant;

  const isOutOfStock =
    variantNeedsSelection || stockQuantity <= 0;

  const canRequestAlert =
    !variantNeedsSelection &&
    isOutOfStock &&
    (!hasVariants || selectedVariant);

  // <--- ADDED HANDLER ---
  const handleAddToBag = async () => {
    if (!product) return;

    if (hasVariants && !selectedVariant) {
      setCartMessage("Please select an available option first.");
      return;
    }

    if (stockQuantity < 1) {
      setCartMessage("This option is currently unavailable.");
      return;
    }

    setAddingToCart(true);
    setCartMessage("");

    const result = await addToCart(
      product,
      selectedVariant,
      1
    );

    if (!result.success) {
      setCartMessage(result.message);
    }

    setAddingToCart(false);
  };

  return (
    <main className="product-detail-page">
      <div className="product-detail-breadcrumb">
        <Link to="/">Home</Link>
        <ChevronRight size={14} />
        <Link to="/shop">Shop</Link>
        <ChevronRight size={14} />
        {product.category?.name && (
          <>
            <Link
              to={`/shop?category=${encodeURIComponent(
                product.category.slug
              )}`}
            >
              {product.category.name}
            </Link>
            <ChevronRight size={14} />
          </>
        )}
        <span>{product.name}</span>
      </div>

      <section className="product-detail-layout">
        <ProductGallery
          images={product.images || []}
          productName={product.name}
        />

        <div className="product-detail-info">
          {product.brand?.name && (
            <Link
              to={`/shop?brand=${encodeURIComponent(
                product.brand.slug
              )}`}
              className="product-detail-brand"
            >
              {product.brand.name}
            </Link>
          )}

          <h1>{product.name}</h1>

          {product.is_new_arrival && (
            <span className="product-detail-label">
              New arrival
            </span>
          )}

          {product.is_trending && (
            <span className="product-detail-label product-detail-label--trending">
              Trending
            </span>
          )}

          <div className="product-detail-price">
            <strong>{formatCurrency(price)}</strong>

            {comparePrice > price && (
              <span>{formatCurrency(comparePrice)}</span>
            )}
          </div>

          <p className="product-detail-description">
            {product.description ||
              "Discover more about this product below."}
          </p>

          {hasVariants && (
            <VariantSelector
              variants={variants}
              selections={selections}
              onSelectionChange={handleSelectionChange}
              selectedVariant={selectedVariant}
            />
          )}

          {isClothingOrShoes && (
            <SizeGuide productType={product.product_type} />
          )}

          {isBeauty && (
            <ShadeFinder
              variants={variants}
              onSelectShade={handleShadeSelect}
            />
          )}

          <div className="product-detail-stock">
            {variantNeedsSelection ? (
              <span className="product-detail-stock--unavailable">
                Please select an available combination.
              </span>
            ) : stockQuantity > 0 ? (
              <span className="product-detail-stock--available">
                In stock
              </span>
            ) : (
              <span className="product-detail-stock--unavailable">
                Currently out of stock
              </span>
            )}
          </div>

          {stockQuantity > 0 && (
            <p className="product-detail-stock-note">
              {stockQuantity <= 5
                ? "Limited availability."
                : "Available to order."}
            </p>
          )}

          {canRequestAlert && (
            <BackInStockForm
              productId={product.id}
              variantId={selectedVariant?.id}
            />
          )}

          {/* <--- REPLACED PLACEHOLDER BUTTON ---> */}
          <button
            type="button"
            className="product-detail__add-button"
            onClick={handleAddToBag}
            disabled={
              addingToCart ||
              !product ||
              (hasVariants && !selectedVariant) ||
              stockQuantity < 1
            }
          >
            {addingToCart
              ? "Adding..."
              : stockQuantity < 1
                ? "Currently unavailable"
                : "Add to bag"}
          </button>

          {cartMessage && (
            <p className="product-detail__cart-message" role="alert">
              {cartMessage}
            </p>
          )}

          <ProductInformation product={product} />
        </div>
      </section>

      <CompleteTheLook product={product} />
    </main>
  );
}

export default ProductDetailPage;