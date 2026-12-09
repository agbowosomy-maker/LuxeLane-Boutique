const STORAGE_KEY = "luxelane_recently_viewed";
const MAX_RECENT_PRODUCTS = 8;

export function getRecentlyViewed() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    const parsed = saved ? JSON.parse(saved) : [];

    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function addRecentlyViewed(product) {
  if (!product?.id || !product?.slug) return;

  const recent = getRecentlyViewed();

  const productRecord = {
    id: product.id,
    slug: product.slug,
    name: product.name,
    price: product.price,
    compare_at_price: product.compare_at_price,
    brand: product.brand,
    images: product.images,
    primary_image: product.primary_image,
    primary_image_url: product.primary_image_url,
  };

  const updated = [
    productRecord,
    ...recent.filter((item) => item.id !== product.id),
  ].slice(0, MAX_RECENT_PRODUCTS);

  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(updated));
  } catch {
    // Browsing can continue even if storage is unavailable.
  }
}