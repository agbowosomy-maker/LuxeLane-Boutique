import { Link } from "react-router-dom";
import { ArrowRight } from "lucide-react";

import Button from "../components/common/Button";
import "../styles/footer.css";

function Footer() {
  function handleNewsletterSubmit(event) {
    event.preventDefault();

    const formData = new FormData(event.currentTarget);
    const email = formData.get("email");

    if (!email) return;

    // Newsletter API integration will be added in a later phase.
    alert("Newsletter subscription will be available soon.");
    event.currentTarget.reset();
  }

  return (
    <footer className="site-footer">
      <div className="site-footer__main">
        <div className="site-footer__brand">
          <Link to="/" className="site-logo site-footer__logo">
            <span className="site-logo__name">LuxeLane</span>
            <span className="site-logo__subtitle">
              FASHION & BEAUTY
            </span>
          </Link>

          <p>
            A considered destination for fashion, beauty
            and the pieces that make personal style.
          </p>

          <div className="site-footer__socials">
            <a href="https://instagram.com" aria-label="Instagram">
              <svg
                width="19"
                height="19"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <rect width="20" height="20" x="2" y="2" rx="5" ry="5" />
                <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z" />
                <line x1="17.5" x2="17.51" y1="6.5" y2="6.5" />
              </svg>
            </a>

            <a href="https://facebook.com" aria-label="Facebook">
              <svg
                width="19"
                height="19"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="M18 2h-3a5 5 0 0 0-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 0 1 1-1h3z" />
              </svg>
            </a>

            <a href="https://x.com" aria-label="X">
              <svg
                width="19"
                height="19"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
                aria-hidden="true"
              >
                <path d="M4 4l11.733 16h4.267l-11.733 -16z" />
                <path d="M4 20l6.768 -6.768m2.46 -2.46l6.772 -6.772" />
              </svg>
            </a>
          </div>
        </div>

        <div className="site-footer__column">
          <h3>EXPLORE</h3>
          <Link to="/shop">Shop All</Link>
          <Link to="/shop?sort=newest">New Arrivals</Link>
          <Link to="/shop?category=clothing">Clothing</Link>
          <Link to="/shop?category=shoes">Shoes</Link>
          <Link to="/shop?category=beauty">Beauty</Link>
          <Link to="/shop?category=accessories">Accessories</Link>
        </div>

        <div className="site-footer__column">
          <h3>CUSTOMER CARE</h3>
          <Link to="/contact">Contact Us</Link>
          <Link to="/shipping">Shipping Information</Link>
          <Link to="/returns">Returns & Exchanges</Link>
          <Link to="/faq">Frequently Asked Questions</Link>
          <Link to="/track-order">Track an Order</Link> {/* <-- ADDED THIS LINE */}
          <Link to="/account">My Account</Link>
        </div>

        <div className="site-footer__newsletter">
          <h3>THE LUXELANE EDIT</h3>

          <p>
            Be the first to discover new arrivals,
            exclusive offers and the latest edits.
          </p>

          <form onSubmit={handleNewsletterSubmit}>
            <label className="sr-only" htmlFor="newsletter-email">
              Email address
            </label>

            <input
              id="newsletter-email"
              name="email"
              type="email"
              placeholder="Enter your email address"
              required
            />

            <Button type="submit" aria-label="Subscribe to newsletter">
              <ArrowRight size={17} />
            </Button>
          </form>

          <small>
            By subscribing, you agree to receive LuxeLane updates.
          </small>
        </div>
      </div>

      <div className="site-footer__bottom">
        <p>
          © {new Date().getFullYear()} LuxeLane Boutique.
          All rights reserved.
        </p>

        <div>
          <Link to="/privacy">Privacy Policy</Link>
          <Link to="/terms">Terms & Conditions</Link>
        </div>

        <p className="site-footer__country">
          Nigeria · NGN ₦
        </p>
      </div>
    </footer>
  );
}

export default Footer;