import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";

function ShopTheLook() {
  return (
    <section className="shop-the-look">
      <div className="shop-the-look__image-wrap">
        <img
          src="/images/luxelane/shop-the-look.jpg"
          alt="A curated LuxeLane fashion look"
          loading="lazy"
          onError={(event) => {
            event.currentTarget.style.display = "none";
          }}
        />
      </div>

      <div className="shop-the-look__content">
        <span className="eyebrow">STYLE NOTES</span>
        <h2>More than an outfit. It's a feeling.</h2>

        <p>
          Explore thoughtful combinations of fashion and beauty,
          selected to make getting dressed feel effortless.
        </p>

        <Link to="/shop" className="text-link">
          Discover the edit <ArrowUpRight size={17} />
        </Link>
      </div>
    </section>
  );
}

export default ShopTheLook;