import { useState } from "react";
import { ChevronLeft, ChevronRight, X, ZoomIn } from "lucide-react";

import "../../styles/product-gallery.css";

function getImageUrl(image) {
  if (typeof image === "string") return image;

  return (
    image?.image_url ||
    image?.image ||
    image?.url ||
    ""
  );
}

function ProductGallery({ images = [], productName = "" }) {
  const sortedImages = [...images].sort(
    (a, b) => Number(Boolean(b.is_primary)) - Number(Boolean(a.is_primary))
  );

  const [activeIndex, setActiveIndex] = useState(0);
  const [lightboxOpen, setLightboxOpen] = useState(false);

  const activeImage = sortedImages[activeIndex];
  const activeImageUrl = getImageUrl(activeImage);

  function previousImage() {
    setActiveIndex((current) =>
      current === 0 ? sortedImages.length - 1 : current - 1
    );
  }

  function nextImage() {
    setActiveIndex((current) =>
      current === sortedImages.length - 1 ? 0 : current + 1
    );
  }

  if (!sortedImages.length) {
    return (
      <div className="product-gallery__placeholder">
        <span>LuxeLane</span>
      </div>
    );
  }

  return (
    <>
      <div className="product-gallery">
        <div className="product-gallery__main">
          <img
            src={activeImageUrl}
            alt={activeImage?.alt_text || productName}
            className="product-gallery__main-image"
          />

          <button
            type="button"
            className="product-gallery__zoom"
            onClick={() => setLightboxOpen(true)}
            aria-label="Enlarge product image"
          >
            <ZoomIn size={19} />
          </button>

          {sortedImages.length > 1 && (
            <>
              <button
                type="button"
                className="product-gallery__arrow product-gallery__arrow--left"
                onClick={previousImage}
                aria-label="Previous image"
              >
                <ChevronLeft size={20} />
              </button>

              <button
                type="button"
                className="product-gallery__arrow product-gallery__arrow--right"
                onClick={nextImage}
                aria-label="Next image"
              >
                <ChevronRight size={20} />
              </button>
            </>
          )}
        </div>

        {sortedImages.length > 1 && (
          <div className="product-gallery__thumbnails">
            {sortedImages.map((image, index) => (
              <button
                type="button"
                key={image.id ?? index}
                className={
                  activeIndex === index
                    ? "product-gallery__thumbnail product-gallery__thumbnail--active"
                    : "product-gallery__thumbnail"
                }
                onClick={() => setActiveIndex(index)}
                aria-label={`View product image ${index + 1}`}
              >
                <img
                  src={getImageUrl(image)}
                  alt={image?.alt_text || `${productName} image ${index + 1}`}
                />
              </button>
            ))}
          </div>
        )}
      </div>

      {lightboxOpen && (
        <div
          className="product-lightbox"
          role="dialog"
          aria-modal="true"
          aria-label="Product image viewer"
          onClick={() => setLightboxOpen(false)}
        >
          <button
            type="button"
            className="product-lightbox__close"
            onClick={() => setLightboxOpen(false)}
            aria-label="Close image viewer"
          >
            <X size={24} />
          </button>

          <button
            type="button"
            className="product-lightbox__arrow product-lightbox__arrow--left"
            onClick={(event) => {
              event.stopPropagation();
              previousImage();
            }}
            aria-label="Previous image"
          >
            <ChevronLeft size={27} />
          </button>

          <img
            src={activeImageUrl}
            alt={productName}
            onClick={(event) => event.stopPropagation()}
          />

          <button
            type="button"
            className="product-lightbox__arrow product-lightbox__arrow--right"
            onClick={(event) => {
              event.stopPropagation();
              nextImage();
            }}
            aria-label="Next image"
          >
            <ChevronRight size={27} />
          </button>
        </div>
      )}
    </>
  );
}

export default ProductGallery;