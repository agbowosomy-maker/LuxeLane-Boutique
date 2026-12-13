
/**
 * Builds Schema.org Product structured data for search engines.
 *
 * @param {Object} product - Product returned by the LuxeLane API.
 * @returns {Object|null} Product structured data.
 */
export function buildProductStructuredData(product) {
  if (!product || typeof product !== "object" || !product.name) {
    return null;
  }

  const getAbsoluteUrl = (imageUrl) => {
    if (!imageUrl || typeof imageUrl !== "string") {
      return null;
    }

    try {
      const baseUrl =
        import.meta.env.VITE_SITE_URL ||
        (typeof window !== "undefined"
          ? window.location.origin
          : "");

      if (!baseUrl) {
        return imageUrl;
      }

      return new URL(imageUrl, baseUrl).href;
    } catch {
      return null;
    }
  };

  const images = [
    product.primary_image?.image,
    ...(product.images || []).map((image) => image?.image),
  ]
    .map(getAbsoluteUrl)
    .filter(Boolean);

  const uniqueImages = [...new Set(images)];

  const price = Number(product.price);

  const compareAtPrice = Number(product.compare_at_price);

  const stockQuantity = Number(product.stock_quantity ?? 0);

  const hasValidPrice =
    Number.isFinite(price) && price >= 0;

  const productType = product.product_type || "Product";

  const structuredData = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: product.name,
    description:
      product.description ||
      `Discover ${product.name} at LuxeLane Boutique.`,
    category: productType,
  };

  if (product.slug) {
    const baseUrl =
      import.meta.env.VITE_SITE_URL ||
      (typeof window !== "undefined"
        ? window.location.origin
        : "");

    if (baseUrl) {
      structuredData.url = new URL(
        `/product/${encodeURIComponent(product.slug)}`,
        baseUrl
      ).href;
    }
  }

  if (uniqueImages.length) {
    structuredData.image = uniqueImages;
  }

  if (product.brand?.name) {
    structuredData.brand = {
      "@type": "Brand",
      name: product.brand.name,
    };
  }

  if (product.sku) {
    structuredData.sku = product.sku;
  }

  if (hasValidPrice) {
    structuredData.offers = {
      "@type": "Offer",
      price: price.toFixed(2),
      priceCurrency: product.currency || "NGN",
      availability:
        stockQuantity > 0
          ? "https://schema.org/InStock"
          : "https://schema.org/OutOfStock",
      itemCondition: "https://schema.org/NewCondition",
      url: structuredData.url,
    };

    if (
      Number.isFinite(compareAtPrice) &&
      compareAtPrice > price
    ) {
      structuredData.offers.priceSpecification = {
        "@type": "UnitPriceSpecification",
        price: price.toFixed(2),
        priceCurrency: product.currency || "NGN",
      };
    }
  }

  return structuredData;
}
