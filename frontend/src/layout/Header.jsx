import { useEffect, useState } from "react";
import {
  Menu,
  X,
  Search,
  Heart,
  ShoppingBag,
  ChevronDown,
  UserRound,
} from "lucide-react";

import {
  Link,
  NavLink,
  useLocation,
} from "react-router-dom";

import api from "../services/api";
import SearchBar from "./SearchBar";
import useCart from "../hooks/useCart";
import CartDrawer from "../components/cart/CartDrawer";
import "../styles/header.css";


function Header() {
  const { cart, openDrawer } = useCart();

  const [categories, setCategories] = useState([]);
  const [menuRoute, setMenuRoute] = useState(null);
  const [searchRoute, setSearchRoute] = useState(null);
  const [categoryMenuRoute, setCategoryMenuRoute] = useState(null);
  const [categoryError, setCategoryError] = useState(false);

  const location = useLocation();
  const currentRoute = `${location.pathname}${location.search}`;

  const menuOpen = menuRoute === currentRoute;
  const searchOpen = searchRoute === currentRoute;
  const categoryMenuOpen = categoryMenuRoute === currentRoute;

  const setMenuOpen = (open) => setMenuRoute(open ? currentRoute : null);
  const setSearchOpen = (open) => setSearchRoute(open ? currentRoute : null);
  const setCategoryMenuOpen = (open) =>
    setCategoryMenuRoute(open ? currentRoute : null);

  useEffect(() => {
    let active = true;

    async function loadCategories() {
      try {
        const response = await api.get("/catalog/categories/");
        const data = response.data;
        const categoryList = Array.isArray(data)
          ? data
          : data.results || [];

        if (active) {
          setCategories(categoryList);
          setCategoryError(false);
        }
      } catch {
        if (active) {
          setCategoryError(true);
        }
      }
    }

    loadCategories();

    return () => {
      active = false;
    };
  }, []);

  useEffect(() => {
    document.body.style.overflow = menuOpen ? "hidden" : "";

    return () => {
      document.body.style.overflow = "";
    };
  }, [menuOpen]);

  const mainLinks = [
    { label: "New Arrivals", path: "/shop?sort=newest" },
    { label: "Clothing", path: "/shop?category=clothing" },
    { label: "Shoes", path: "/shop?category=shoes" },
    { label: "Bags", path: "/shop?category=bags" },
    { label: "Beauty", path: "/shop?category=beauty" },
    { label: "Accessories", path: "/shop?category=accessories" },
  ];

  return (
    <header className="site-header">
      <div className="site-header__main">
        <div className="site-header__left">
          <button
            type="button"
            className="site-header__icon mobile-only"
            onClick={() => setMenuOpen(true)}
            aria-label="Open navigation menu"
          >
            <Menu size={22} />
          </button>

          <button
            type="button"
            className="site-header__icon desktop-only"
            onClick={() => setSearchOpen(!searchOpen)}
            aria-label="Toggle search"
          >
            {searchOpen ? <X size={21} /> : <Search size={21} />}
          </button>
        </div>

        <Link to="/" className="site-logo" aria-label="LuxeLane home">
          <span className="site-logo__name">LuxeLane</span>
          <span className="site-logo__subtitle">FASHION & BEAUTY</span>
        </Link>

        <div className="site-header__actions">
          <Link
            to="/account"
            className="site-header__icon desktop-only"
            aria-label="My account"
          >
            <UserRound size={20} />
          </Link>

          <Link
            to="/wishlist"
            className="site-header__icon"
            aria-label="Wishlist, 0 items"
          >
            <Heart size={20} />
            <span className="site-header__counter">0</span>
          </Link>

          <button
            type="button"
            className="site-header__icon"
            onClick={openDrawer}
            aria-label={`Open shopping bag, ${cart?.item_count || 0} items`}
          >
            <ShoppingBag size={20} />
            {(cart?.item_count || 0) > 0 && (
              <span className="site-header__counter">
                {cart.item_count > 99 ? "99+" : cart.item_count}
              </span>
            )}
          </button>
        </div>
      </div>

      {searchOpen && (
        <div className="site-header__search">
          <SearchBar onClose={() => setSearchOpen(false)} />
        </div>
      )}

      <nav className="desktop-navigation" aria-label="Main navigation">
        <div className="desktop-navigation__links">
          <NavLink to="/shop?sort=newest">New Arrivals</NavLink>

          <div className="desktop-navigation__category">
            <button
              type="button"
              onClick={() => setCategoryMenuOpen(!categoryMenuOpen)}
              aria-expanded={categoryMenuOpen}
            >
              Shop by Category
              <ChevronDown size={14} />
            </button>

            {categoryMenuOpen && (
              <div className="category-dropdown">
                {categories.length > 0 ? (
                  categories.map((category) => (
                    <Link
                      key={category.id || category.slug}
                      to={`/shop?category=${encodeURIComponent(category.slug)}`}
                    >
                      {category.name}
                    </Link>
                  ))
                ) : (
                  <p>
                    {categoryError
                      ? "Categories are currently unavailable."
                      : "No categories available yet."}
                  </p>
                )}
              </div>
            )}
          </div>

          {mainLinks.slice(1).map((item) => (
            <Link key={item.label} to={item.path}>
              {item.label}
            </Link>
          ))}
          
          {/* NEW: CONSULTATIONS LINK */}
          <Link to="/consultations" className="nav-highlight">
            Consultations
          </Link>
        </div>
      </nav>

      <div className={`mobile-navigation ${menuOpen ? "mobile-navigation--open" : ""}`}>
        <div className="mobile-navigation__top">
          <Link to="/" className="site-logo">
            <span className="site-logo__name">LuxeLane</span>
            <span className="site-logo__subtitle">FASHION & BEAUTY</span>
          </Link>

          <button
            type="button"
            className="site-header__icon"
            onClick={() => setMenuOpen(false)}
            aria-label="Close navigation menu"
          >
            <X size={23} />
          </button>
        </div>

        <div className="mobile-navigation__search">
          <SearchBar onClose={() => setMenuOpen(false)} />
        </div>

        <nav aria-label="Mobile navigation">
          <Link to="/shop?sort=newest">New Arrivals</Link>
          <Link to="/shop?category=clothing">Clothing</Link>
          <Link to="/shop?category=shoes">Shoes</Link>
          <Link to="/shop?category=bags">Bags</Link>
          <Link to="/shop?category=beauty">Beauty</Link>
          <Link to="/shop?category=accessories">Accessories</Link>
          
          {/* NEW: MOBILE CONSULTATIONS LINK */}
          <Link to="/consultations" className="nav-highlight">
            Book a Consultation
          </Link>

          {categories.length > 0 && (
            <div className="mobile-navigation__categories">
              <p>ALL CATEGORIES</p>

              {categories.map((category) => (
                <Link
                  key={category.id || category.slug}
                  to={`/shop?category=${encodeURIComponent(category.slug)}`}
                >
                  {category.name}
                </Link>
              ))}
            </div>
          )}
        </nav>

        <div className="mobile-navigation__bottom">
          <Link to="/account">
            <UserRound size={17} />
            My Account
          </Link>
          <Link to="/wishlist">
            <Heart size={17} />
            My Wishlist
          </Link>
        </div>
      </div>

      {menuOpen && (
        <button
          type="button"
          className="mobile-navigation__overlay"
          onClick={() => setMenuOpen(false)}
          aria-label="Close navigation menu"
        />
      )}
      
      <CartDrawer />
    </header>
  );
}

export default Header;