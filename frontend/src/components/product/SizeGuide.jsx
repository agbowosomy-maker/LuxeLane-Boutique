import { useState } from "react";
import { X } from "lucide-react";
import "../../styles/size-guide.css";

function SizeGuide({ productType = "" }) {
  const [open, setOpen] = useState(false);

  const type = productType.toLowerCase();

  const shoeProduct =
    type.includes("shoe") ||
    type.includes("footwear") ||
    type.includes("trainer");

  return (
    <>
      <button
        type="button"
        className="size-guide-trigger"
        onClick={() => setOpen(true)}
      >
        Size guide
      </button>

      {open && (
        <div
          className="size-guide-overlay"
          onClick={() => setOpen(false)}
        >
          <section
            className="size-guide-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="size-guide-title"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="size-guide-modal__header">
              <div>
                <span className="eyebrow">FIND YOUR FIT</span>
                <h2 id="size-guide-title">Size guide</h2>
              </div>

              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label="Close size guide"
              >
                <X size={21} />
              </button>
            </div>

            {shoeProduct ? (
              <>
                <p>
                  Use this general footwear reference as a starting
                  point. Brand sizing can vary, so always check the
                  manufacturer's measurements where available.
                </p>

                <table>
                  <thead>
                    <tr>
                      <th>UK</th>
                      <th>EU</th>
                      <th>US Women's</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr><td>3</td><td>36</td><td>5</td></tr>
                    <tr><td>4</td><td>37</td><td>6</td></tr>
                    <tr><td>5</td><td>38</td><td>7</td></tr>
                    <tr><td>6</td><td>39</td><td>8</td></tr>
                    <tr><td>7</td><td>40</td><td>9</td></tr>
                    <tr><td>8</td><td>41</td><td>10</td></tr>
                  </tbody>
                </table>
              </>
            ) : (
              <>
                <p>
                  Clothing measurements vary by brand and garment.
                  Use the brand's own measurement chart where
                  available, and check the product's fit note.
                </p>

                <table>
                  <thead>
                    <tr>
                      <th>Label</th>
                      <th>General fit</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr><td>XS</td><td>Extra small</td></tr>
                    <tr><td>S</td><td>Small</td></tr>
                    <tr><td>M</td><td>Medium</td></tr>
                    <tr><td>L</td><td>Large</td></tr>
                    <tr><td>XL</td><td>Extra large</td></tr>
                  </tbody>
                </table>
              </>
            )}

            <p className="size-guide-modal__note">
              These are general reference examples, not guaranteed
              measurements for every brand.
            </p>
          </section>
        </div>
      )}
    </>
  );
}

export default SizeGuide;