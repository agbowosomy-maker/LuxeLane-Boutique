import { useEffect, useState } from "react";
import { Search, X, ArrowUpRight } from "lucide-react";
import { useNavigate } from "react-router-dom";

import api from "../services/api";
import { formatCurrency } from "../utils/formatCurrency";
import "../styles/search-bar.css";

function SearchBar({ onClose }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const navigate = useNavigate();

  function updateQuery(nextQuery) {
    setQuery(nextQuery);

    if (nextQuery.trim().length < 2) {
      setResults([]);
      setLoading(false);
      setError("");
    }
  }

  useEffect(() => {
    const searchTerm = query.trim();

    if (searchTerm.length < 2) {
      return;
    }

    const controller = new AbortController();

    const timer = setTimeout(async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get("/catalog/products/", {
          params: {
            search: searchTerm,
            page_size: 5,
          },
          signal: controller.signal,
        });

        const data = response.data;
        const products = Array.isArray(data)
          ? data
          : data.results || [];

        setResults(products);
      } catch (err) {
        if (err.name !== "CanceledError" && err.code !== "ERR_CANCELED") {
          setError("We couldn't load search suggestions.");
          setResults([]);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }, 350);

    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [query]);

  function submitSearch(event) {
    event.preventDefault();

    const searchTerm = query.trim();

    if (!searchTerm) return;

    navigate(`/shop?search=${encodeURIComponent(searchTerm)}`);
    updateQuery("");
    onClose?.();
  }

  function openProduct(slug) {
    if (!slug) return;

    navigate(`/product/${slug}`);
    updateQuery("");
    onClose?.();
  }

  return (
    <div className="search-bar">
      <form
        className="search-bar__form"
        onSubmit={submitSearch}
      >
        <Search size={19} />

        <input
          type="search"
          value={query}
          onChange={(event) => updateQuery(event.target.value)}
          placeholder="Search fashion, beauty, brands..."
          aria-label="Search products"
          autoComplete="off"
        />

        {query && (
          <button
            type="button"
            className="search-bar__clear"
            onClick={() => updateQuery("")}
            aria-label="Clear search"
          >
            <X size={17} />
          </button>
        )}

        <button
          type="submit"
          className="search-bar__submit"
          aria-label="Submit search"
        >
          <ArrowUpRight size={18} />
        </button>
      </form>

      {query.trim().length >= 2 && (
        <div className="search-bar__dropdown">
          {loading && (
            <p className="search-bar__message">
              Searching the collection...
            </p>
          )}

          {!loading && error && (
            <p className="search-bar__message search-bar__message--error">
              {error}
            </p>
          )}

          {!loading && !error && results.length === 0 && (
            <p className="search-bar__message">
              No matching products found.
            </p>
          )}

          {!loading && results.length > 0 && (
            <>
              <p className="search-bar__heading">
                SUGGESTED PRODUCTS
              </p>

              {results.map((product) => (
                <button
                  type="button"
                  className="search-bar__result"
                  key={product.id || product.slug}
                  onClick={() => openProduct(product.slug)}
                >
                  <span className="search-bar__result-name">
                    {product.name}
                  </span>

                  <span className="search-bar__result-price">
                    {formatCurrency(product.price)}
                  </span>
                </button>
              ))}
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default SearchBar;
