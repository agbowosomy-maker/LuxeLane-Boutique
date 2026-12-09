import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { X } from "lucide-react";

import api from "../../services/api";

import ShopFilters from "../../components/shop/ShopFilters";
import ShopToolbar from "../../components/shop/ShopToolbar";
import ProductGrid from "../../components/shop/ProductGrid";
import Pagination from "../../components/shop/Pagination";
import RecentlyViewed from "../../components/shop/RecentlyViewed";

import "../../styles/shop-page.css";

const PAGE_SIZE = 12;

function ShopPage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [brands, setBrands] = useState([]);

  const queryString = searchParams.toString();
  
  const urlSearch = searchParams.get("search") || "";
  const [searchInput, setSearchInput] = useState(urlSearch);
  const [prevUrlSearch, setPrevUrlSearch] = useState(urlSearch);

  if (urlSearch !== prevUrlSearch) {
    setPrevUrlSearch(urlSearch);
    setSearchInput(urlSearch);
  }

  const [resultCount, setResultCount] = useState(0);
  const [totalPages, setTotalPages] = useState(1);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [filtersOpen, setFiltersOpen] = useState(false);
  
  // --- FIX B: Added retryKey state ---
  const [retryKey, setRetryKey] = useState(0);

  const currentPage = Math.max(
    1,
    Number(searchParams.get("page")) || 1
  );

  const currentSort = searchParams.get("ordering") || "-created_at";

  const activeFilters = useMemo(
    () => new URLSearchParams(queryString),
    [queryString]
  );

  // Load category and brand options.
  useEffect(() => {
    const controller = new AbortController();

    async function loadFilterOptions() {
      try {
        const [categoryResponse, brandResponse] = await Promise.all([
          api.get("/catalog/categories/", {
            signal: controller.signal,
          }),
          api.get("/catalog/brands/", {
            signal: controller.signal,
          }),
        ]);

        const categoryData =
          categoryResponse.data.results ?? categoryResponse.data;

        const brandData =
          brandResponse.data.results ?? brandResponse.data;

        setCategories(
          Array.isArray(categoryData) ? categoryData : []
        );

        setBrands(
          Array.isArray(brandData)
            ? brandData.filter((brand) => brand.is_active !== false)
            : []
        );
      } catch (err) {
        if (
          err.name !== "CanceledError" &&
          err.code !== "ERR_CANCELED"
        ) {
          console.error("Could not load catalogue filter options:", err);
        }
      }
    }

    loadFilterOptions();

    return () => controller.abort();
  }, []);

  // Fetch products whenever the URL filters change.
  useEffect(() => {
    const controller = new AbortController();

    async function loadProducts() {
      setLoading(true);
      setError(false);

      try {
        const params = Object.fromEntries(
          new URLSearchParams(queryString).entries()
        );

        const response = await api.get("/catalog/products/", {
          params: {
            ...params,
            page_size: PAGE_SIZE,
          },
          signal: controller.signal,
        });

        const data = response.data.results ?? response.data;

        const productResults = Array.isArray(data) ? data : [];

        setProducts(productResults);
        setResultCount(
          Number(response.data.count ?? productResults.length)
        );

        setTotalPages(
          Math.max(
            1,
            Math.ceil(
              Number(response.data.count ?? productResults.length) /
                PAGE_SIZE
            )
          )
        );
      } catch (err) {
        if (
          err.name !== "CanceledError" &&
          err.code !== "ERR_CANCELED"
        ) {
          setError(true);
          setProducts([]);
          setResultCount(0);
          setTotalPages(1);
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadProducts();

    return () => controller.abort();
  // --- FIX B: Added retryKey to dependency array ---
  }, [queryString, retryKey]);

  // Debounced search: update the URL after the customer pauses typing.
  useEffect(() => {
    const timer = window.setTimeout(() => {
      const next = new URLSearchParams(queryString);
      const value = searchInput.trim();

      if (value) {
        next.set("search", value);
      } else {
        next.delete("search");
      }

      next.delete("page");

      if (next.toString() !== queryString) {
        setSearchParams(next, { replace: true });
      }
    }, 350);

    return () => window.clearTimeout(timer);
  // --- FIX A: Added dependencies ---
  }, [searchInput, queryString, setSearchParams]);

  function updateFilter(name, value) {
    const next = new URLSearchParams(queryString);

    if (value) {
      next.set(name, value);
    } else {
      next.delete(name);
    }

    next.delete("page");

    setSearchParams(next);
  }

  function changePage(page) {
    const next = new URLSearchParams(queryString);

    if (page <= 1) {
      next.delete("page");
    } else {
      next.set("page", String(page));
    }

    setSearchParams(next);

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  }

  function clearFilters() {
    setSearchInput("");
    setSearchParams({});
  }

  function changeSort(value) {
    updateFilter("ordering", value);
  }

  return (
    <main className="shop-page">
      <div className="shop-page__header">
        <div className="shop-page__breadcrumb">
          <span>Home</span>
          <span>/</span>
          <span>Shop</span>
        </div>

        <span className="eyebrow">THE LUXELANE COLLECTION</span>

        <h1>Discover your style.</h1>

        <p>
          Explore fashion, footwear, bags, accessories and beauty
          from brands worth knowing.
        </p>
      </div>

      <div className="shop-page__search">
        <input
          type="search"
          value={searchInput}
          onChange={(event) => setSearchInput(event.target.value)}
          placeholder="Search products, brands and more..."
          aria-label="Search products"
        />

        {searchInput && (
          <button
            type="button"
            onClick={() => setSearchInput("")}
            aria-label="Clear search"
          >
            <X size={17} />
          </button>
        )}
      </div>

      <div className="shop-page__layout">
        <div
          className={
            filtersOpen
              ? "shop-page__filter-panel shop-page__filter-panel--open"
              : "shop-page__filter-panel"
          }
        >
          <div className="shop-page__mobile-filter-heading">
            <h2>Refine your search</h2>

            <button
              type="button"
              onClick={() => setFiltersOpen(false)}
              aria-label="Close filters"
            >
              <X size={21} />
            </button>
          </div>

          <ShopFilters
            categories={categories}
            brands={brands}
            searchParams={activeFilters}
            onFilterChange={updateFilter}
            onClear={clearFilters}
          />

          <button
            type="button"
            className="shop-page__apply-filters"
            onClick={() => setFiltersOpen(false)}
          >
            View results
          </button>
        </div>

        <section className="shop-page__results">
          <ShopToolbar
            resultCount={resultCount}
            sort={currentSort}
            onSortChange={changeSort}
            onOpenFilters={() => setFiltersOpen(true)}
          />

          {error ? (
            <div className="shop-page__error">
              <h2>Something went wrong</h2>
              <p>
                We couldn't load the catalogue. Check your connection
                and try again.
              </p>
              {/* --- FIX B: Updated Retry onClick --- */}
              <button
                type="button"
                onClick={() => setRetryKey((previous) => previous + 1)}
              >
                Try again
              </button>
            </div>
          ) : (
            <>
              <ProductGrid
                products={products}
                loading={loading}
              />

              {!loading && products.length > 0 && (
                <Pagination
                  currentPage={currentPage}
                  totalPages={totalPages}
                  onPageChange={changePage}
                />
              )}
            </>
          )}
        </section>
      </div>

      {!loading && !error && (
        <div className="shop-page__recent">
          <RecentlyViewed />
        </div>
      )}
    </main>
  );
}

export default ShopPage;