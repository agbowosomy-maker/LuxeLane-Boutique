import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Heart } from "lucide-react";
import { wishlistService } from "../../services/wishlistService";
import AccountSidebar from "../../components/account/AccountSidebar";
import ProductCard from "../../components/catalog/ProductCard"; // Assume this path
import "../../styles/account-wishlist.css";

export default function WishlistPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadWishlist() {
      try {
        const data = await wishlistService.getWishlist();
        setItems(data.results ?? data);
      } catch {
        setError("Could not load your wishlist.");
      } finally {
        setLoading(false);
      }
    }
    loadWishlist();
  }, []);

  if (loading) return <div className="account-loading">Loading wishlist...</div>;

  return (
    <main className="account-page">
      <div className="account-page__layout">
        <AccountSidebar />
        <section className="account-wishlist">
          <div className="account-wishlist__heading">
            <span>YOUR SAVED EDIT</span>
            <h1>My Wishlist</h1>
          </div>

          {error && <p className="account-error">{error}</p>}

          {items.length === 0 ? (
            <div className="account-wishlist__empty">
              <Heart size={40} strokeWidth={1} />
              <p>You haven't saved any products yet.</p>
              <Link to="/shop">Continue Shopping</Link>
            </div>
          ) : (
            <div className="product-grid">
              {items.map((item) => (
                <ProductCard key={item.id} product={item.product} />
              ))}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}