import "../../styles/variant-selector.css";

function VariantSelector({
  variants = [],
  selections,
  onSelectionChange,
  selectedVariant,
}) {
  const availableSizes = [
    ...new Set(
      variants
        .map((variant) => variant.size)
        .filter(Boolean)
    ),
  ];

  const availableColours = [
    ...new Set(
      variants
        .map((variant) => variant.color_or_shade_name)
        .filter(Boolean)
    ),
  ];

  function isOptionAvailable(type, value) {
    const otherSelections = { ...selections };
    delete otherSelections[type];

    return variants.some((variant) => {
      if (type === "size" && variant.size !== value) return false;

      if (
        type === "color" &&
        variant.color_or_shade_name !== value
      ) {
        return false;
      }

      if (
        otherSelections.size &&
        variant.size !== otherSelections.size
      ) {
        return false;
      }

      if (
        otherSelections.color &&
        variant.color_or_shade_name !== otherSelections.color
      ) {
        return false;
      }

      return true;
    });
  }

  return (
    <div className="variant-selector">
      {availableSizes.length > 0 && (
        <div className="variant-selector__group">
          <div className="variant-selector__heading">
            <span>Size</span>
            {selections.size && <strong>{selections.size}</strong>}
          </div>

          <div className="variant-selector__options">
            {availableSizes.map((size) => {
              const available = isOptionAvailable("size", size);

              return (
                <button
                  type="button"
                  key={size}
                  disabled={!available}
                  className={[
                    "variant-selector__option",
                    selections.size === size
                      ? "variant-selector__option--selected"
                      : "",
                  ].join(" ")}
                  onClick={() => onSelectionChange("size", size)}
                >
                  {size}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {availableColours.length > 0 && (
        <div className="variant-selector__group">
          <div className="variant-selector__heading">
            <span>Colour / Shade</span>
            {selections.color && <strong>{selections.color}</strong>}
          </div>

          <div className="variant-selector__options">
            {availableColours.map((colour) => {
              const matchingVariant = variants.find(
                (variant) =>
                  variant.color_or_shade_name === colour
              );

              const available = isOptionAvailable("color", colour);

              return (
                <button
                  type="button"
                  key={colour}
                  disabled={!available}
                  className={[
                    "variant-selector__colour",
                    selections.color === colour
                      ? "variant-selector__colour--selected"
                      : "",
                  ].join(" ")}
                  onClick={() => onSelectionChange("color", colour)}
                >
                  {matchingVariant?.hex_code && (
                    <span
                      className="variant-selector__swatch"
                      style={{
                        backgroundColor: matchingVariant.hex_code,
                      }}
                    />
                  )}

                  {colour}
                </button>
              );
            })}
          </div>
        </div>
      )}

      {variants.length > 0 && selectedVariant && (
        <div className="variant-selector__availability">
          {selectedVariant.stock_quantity > 0 ? (
            <span className="variant-selector__in-stock">
              In stock
            </span>
          ) : (
            <span className="variant-selector__out-of-stock">
              Currently unavailable
            </span>
          )}
        </div>
      )}
    </div>
  );
}

export default VariantSelector;