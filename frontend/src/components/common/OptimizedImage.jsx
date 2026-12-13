import { optimiseImage } from "../../utils/optimiseImage";

import "../../styles/optimized-image.css";

function OptimizedImage({
  src,
  alt,
  className = "",
  width = 800,
  loading = "lazy",
  priority = false,
  ...props
}) {
  const imageUrl = optimiseImage(src, {
    width,
    quality: "auto",
    format: "auto",
  });

  return (
    <img
      src={imageUrl}
      alt={alt || ""}
      className={`optimized-image ${className}`}
      loading={priority ? "eager" : loading}
      fetchPriority={priority ? "high" : "auto"}
      decoding="async"
      {...props}
    />
  );
}

export default OptimizedImage;