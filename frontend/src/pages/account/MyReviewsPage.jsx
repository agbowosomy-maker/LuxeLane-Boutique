import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../../services/api";

export default function MyReviewsPage() {
  const [reviews, setReviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadReviews() {
      try {
        const response = await api.get("/reviews/mine/");
        if (!active) return;

        const data = Array.isArray(response.data)
          ? response.data
          : response.data?.results ?? [];
        setReviews(data);
      } catch (err) {
        if (!active) return;
        const status = err?.response?.status;
        if (status === 404) {
          setReviews([]);
        } else {
          setError("Could not load your reviews right now.");
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    loadReviews();
    return () => {
      active = false;
    };
  }, []);

  return (
    <section className="mx-auto max-w-4xl px-4 py-8">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold">My Reviews</h1>
          <p className="mt-1 text-sm text-gray-600">
            Reviews you have written for LuxeLane Boutique products.
          </p>
        </div>
        <Link
          to="/account"
          className="text-sm font-medium underline underline-offset-4"
        >
          Back to Account
        </Link>
      </div>

      {loading && <p className="text-sm text-gray-600">Loading reviews...</p>}

      {!loading && error && (
        <p className="text-sm text-red-600">{error}</p>
      )}

      {!loading && !error && reviews.length === 0 && (
        <div className="rounded-lg border p-6 text-sm text-gray-600">
          <p>You have not submitted any product reviews yet.</p>
          <Link
            to="/shop"
            className="mt-3 inline-block font-medium text-black underline underline-offset-4"
          >
            Browse products
          </Link>
        </div>
      )}

      {!loading && !error && reviews.length > 0 && (
        <div className="space-y-4">
          {reviews.map((review) => (
            <article key={review.id} className="rounded-lg border p-4">
              <div className="flex items-center justify-between gap-2">
                <h2 className="font-medium">
                  {review.title || review.product_name || "Product Review"}
                </h2>
                <span className="text-xs font-medium uppercase">
                  {review.status || "PENDING"}
                </span>
              </div>
              {review.rating != null && (
                <p className="mt-1 text-xs text-gray-600">
                  Rating: {review.rating} / 5
                </p>
              )}
              {review.comment && (
                <p className="mt-2 text-sm text-gray-700">{review.comment}</p>
              )}
            </article>
          ))}
        </div>
      )}
    </section>
  );
}