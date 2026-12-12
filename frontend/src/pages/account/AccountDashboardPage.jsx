
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Heart,
  ShoppingBag,
  MapPin,
  UserRound,
  ArrowRight,
} from "lucide-react";

import { accountService } from "../../services/accountService";
import { wishlistService } from "../../services/wishlistService";
import AccountSidebar from "../../components/account/AccountSidebar";
import "../../styles/account-dashboard.css";

export default function AccountDashboardPage() {
  const [profile, setProfile] = useState(null);
  const [wishlist, setWishlist] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadDashboard() {
      try {
        const [profileData, wishlistData] = await Promise.all([
          accountService.getProfile(),
          wishlistService.getWishlist(),
        ]);

        if (!active) return;

        setProfile(profileData);
        setWishlist(wishlistData.results ?? wishlistData);
      } catch {
        if (active) {
          setError("We couldn't load your account information.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadDashboard();

    return () => {
      active = false;
    };
  }, []);

  if (loading) {
    return <div className="account-loading">Loading your account...</div>;
  }

  return (
    <main className="account-page">
      <div className="account-page__layout">
        <AccountSidebar />

        <section className="account-dashboard">
          <div className="account-dashboard__heading">
            <span>YOUR LUXELANE ACCOUNT</span>
            <h1>
              Welcome back{profile?.first_name
                ? `, ${profile.first_name}`
                : ""}
            </h1>
            <p>Manage your details, orders and saved favourites.</p>
          </div>

          {error && (
            <p role="alert" className="account-error">{error}</p>
          )}

          <div className="account-dashboard__cards">
            <Link to="/account/profile" className="account-summary-card">
              <UserRound size={23} />
              <span>Personal details</span>
              <ArrowRight size={18} />
            </Link>

            <Link to="/account/orders" className="account-summary-card">
              <ShoppingBag size={23} />
              <span>My orders</span>
              <ArrowRight size={18} />
            </Link>

            <Link to="/account/addresses" className="account-summary-card">
              <MapPin size={23} />
              <span>Address book</span>
              <ArrowRight size={18} />
            </Link>

            <Link to="/account/wishlist" className="account-summary-card">
              <Heart size={23} />
              <span>Wishlist ({wishlist.length})</span>
              <ArrowRight size={18} />
            </Link>
          </div>

          <div className="account-dashboard__wishlist">
            <div>
              <span>YOUR SAVED EDIT</span>
              <h2>Favourite pieces</h2>
            </div>
            <Link to="/account/wishlist">View wishlist</Link>
          </div>

          {wishlist.length === 0 ? (
            <p>You haven't saved any products yet.</p>
          ) : (
            <p>
              You currently have {wishlist.length} saved{" "}
              {wishlist.length === 1 ? "product" : "products"}.
            </p>
          )}
        </section>
      </div>
    </main>
  );
}
