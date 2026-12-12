import { Link } from "react-router-dom";

export default function ProductCard({ product }) {
  if (!product) return null;

  const imageSrc =
    product.image ||
    product.primary_image ||
    product.images?.[0]?.image ||
    product.images?.[0] ||
    "";

  const productHref = product.slug
    ? `/product/${product.slug}`
    : product.id
      ? `/product/${product.id}`
      : "/shop";

  return (
    <article className="rounded-lg border p-3">
      <Link to={productHref} className="block">
        {imageSrc && (
          <img
            src={imageSrc}
            alt={product.name || "Product"}
            className="mb-3 aspect-square w-full rounded object-cover"
          />
        )}
        <h2 className="text-sm font-medium">{product.name}</h2>
        {product.price != null && (
          <p className="mt-1 text-sm opacity-80">{product.price}</p>
        )}
      </Link>
    </article>
  );
}