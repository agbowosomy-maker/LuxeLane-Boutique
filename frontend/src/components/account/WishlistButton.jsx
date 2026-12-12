
import { useState } from "react";
import { Heart } from "lucide-react";
import { wishlistService } from "../../services/wishlistService";
import "../../styles/wishlist-button.css";

export default function WishlistButton({
  productId,
  initiallySaved = false,
  isAuthenticated,
  onRequireLogin,
}) {
  const [saved, setSaved] = useState(initiallySaved);
  const [loading, setLoading] = useState(false);

  async function handleToggle(event) {
    event.preventDefault();
    event.stopPropagation();

    if (!isAuthenticated) {
      onRequireLogin?.();
      return;
    }

    if (loading) return;

    setLoading(true);

    try {
      const result = await wishlistService.toggleProduct(productId);
      setSaved(result.saved);
    } catch {
      // Keep the existing saved state if the request fails.
    } finally {
      setLoading(false);
    }
  }

  return (
    <button
      type="button"
      className={`wishlist-button ${saved ? "is-saved" : ""}`}
      onClick={handleToggle}
      disabled={loading}
      aria-label={saved ? "Remove from wishlist" : "Add to wishlist"}
      aria-pressed={saved}
    >
      <Heart
        size={19}
        fill={saved ? "currentColor" : "none"}
      />
    </button>
  );
}
