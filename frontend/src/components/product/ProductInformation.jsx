import "../../styles/product-information.css";

function ProductInformation({ product }) {
  return (
    <section className="product-information">
      <details open>
        <summary>Product description</summary>
        <div className="product-information__content">
          <p>
            {product.description ||
              "Product information will be updated shortly."}
          </p>
        </div>
      </details>

      {product.model_fit_note && (
        <details>
          <summary>Fit and styling notes</summary>
          <div className="product-information__content">
            <p>{product.model_fit_note}</p>
          </div>
        </details>
      )}

      {product.care_or_ingredients && (
        <details>
          <summary>Care / ingredients</summary>
          <div className="product-information__content">
            <p>{product.care_or_ingredients}</p>
          </div>
        </details>
      )}

      {product.occasion_tag && (
        <details>
          <summary>Occasion</summary>
          <div className="product-information__content">
            <p>{product.occasion_tag}</p>
          </div>
        </details>
      )}

      {product.brand?.name && (
        <details>
          <summary>About the brand</summary>
          <div className="product-information__content">
            <p>{product.brand.name}</p>
            {product.brand.origin && (
              <p>Origin: {product.brand.origin}</p>
            )}
          </div>
        </details>
      )}
    </section>
  );
}

export default ProductInformation;