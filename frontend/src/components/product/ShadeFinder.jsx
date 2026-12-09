import { useState } from "react";
import "../../styles/shade-finder.css";

function ShadeFinder({ variants = [], onSelectShade }) {
  const [undertone, setUndertone] = useState("");

  const shadeVariants = variants.filter(
    (variant) => variant.color_or_shade_name
  );

  const matchingShades = shadeVariants.filter((variant) => {
    if (!undertone) return true;

    return (
      variant.undertone?.toLowerCase() === undertone.toLowerCase()
    );
  });

  if (!shadeVariants.length) return null;

  return (
    <section className="shade-finder">
      <div className="shade-finder__heading">
        <span className="eyebrow">BEAUTY DISCOVERY</span>
        <h3>Find your shade</h3>
        <p>
          Explore the available shades by their listed undertone.
          This is a product filter, not a personalised skin assessment.
        </p>
      </div>

      <label htmlFor="shade-undertone">
        Choose an undertone
      </label>

      <select
        id="shade-undertone"
        value={undertone}
        onChange={(event) => setUndertone(event.target.value)}
      >
        <option value="">All undertones</option>
        <option value="warm">Warm</option>
        <option value="cool">Cool</option>
        <option value="neutral">Neutral</option>
      </select>

      <div className="shade-finder__results">
        {matchingShades.length ? (
          matchingShades.map((variant) => (
            <button
              type="button"
              key={variant.id}
              className="shade-finder__shade"
              onClick={() => onSelectShade(variant)}
            >
              {variant.hex_code && (
                <span
                  className="shade-finder__swatch"
                  style={{
                    backgroundColor: variant.hex_code,
                  }}
                />
              )}

              <span>{variant.color_or_shade_name}</span>
              <small>
                {variant.undertone || "Undertone not specified"}
              </small>
            </button>
          ))
        ) : (
          <p>No shades match that undertone.</p>
        )}
      </div>
    </section>
  );
}

export default ShadeFinder;