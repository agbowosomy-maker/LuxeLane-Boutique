import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";

function HeroSection() {
  return (
    <section className="hero-section">
      <img
        className="hero-section__image"
        src="/images/luxelane/hero-fashion.jpg"
        alt="LuxeLane fashion campaign"
        onError={(event) => {
          event.currentTarget.style.display = "none";
        }}
      />

      <div className="hero-section__overlay" />

      <div className="hero-section__content">
        <span className="eyebrow hero-section__eyebrow">
          THE LUXELANE EDIT
        </span>

        <h1>
          Style that speaks.
          <br />
          Confidence that stays.
        </h1>

        <p>
          Discover considered fashion and beauty pieces
          from the brands you love.
        </p>

        <div className="hero-section__actions">
          <Link to="/shop" className="button button--light">
            Explore the collection
            <ArrowRight size={17} />
          </Link>

          <Link to="/shop?category=beauty" className="hero-section__secondary">
            Discover beauty
          </Link>
        </div>
      </div>

      <div className="hero-section__caption">
        FASHION · BEAUTY · EVERYDAY LUXURY
      </div>
    </section>
  );
}

export default HeroSection;