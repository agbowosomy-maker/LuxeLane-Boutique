export function getProductImage(product) {
  if (!product) return "";

  const primaryImage = product.primary_image;

  if (typeof primaryImage === "string") {
    return primaryImage;
  }

  if (primaryImage?.image_url) {
    return primaryImage.image_url;
  }

  if (primaryImage?.image) {
    return primaryImage.image;
  }

  if (product.primary_image_url) {
    return product.primary_image_url;
  }

  const images = product.images || [];

  const selectedImage =
    images.find((image) => image.is_primary) || images[0];

  if (typeof selectedImage === "string") {
    return selectedImage;
  }

  return (
    selectedImage?.image_url ||
    selectedImage?.image ||
    selectedImage?.url ||
    ""
  );
}

export function getProductBrand(product) {
  if (typeof product?.brand === "string") {
    return product.brand;
  }

  return product?.brand?.name || "";
}

export function getProductPrice(product) {
  const price = Number(product?.price);

  return Number.isFinite(price) ? price : 0;
}

export function getProductComparePrice(product) {
  const price = Number(product?.compare_at_price);

  return Number.isFinite(price) && price > getProductPrice(product)
    ? price
    : null;
}