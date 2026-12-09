import "../../styles/shop-filters.css";

function ShopFilters({
  categories,
  brands,
  searchParams,
  onFilterChange,
  onClear,
}) {
  const getValue = (name) => searchParams.get(name) || "";

  function handleChange(event) {
    const { name, value } = event.target;
    onFilterChange(name, value);
  }

  return (
    <aside className="shop-filters">
      <div className="shop-filters__heading">
        <h2>Filters</h2>

        <button type="button" onClick={onClear}>
          Clear all
        </button>
      </div>

      <div className="shop-filter-group">
        <label htmlFor="filter-category">Category</label>

        <select
          id="filter-category"
          name="category"
          value={getValue("category")}
          onChange={handleChange}
        >
          <option value="">All categories</option>

          {categories.map((category) => (
            <option key={category.id} value={category.slug}>
              {category.name}
            </option>
          ))}
        </select>
      </div>

      <div className="shop-filter-group">
        <label htmlFor="filter-brand">Brand</label>

        <select
          id="filter-brand"
          name="brand"
          value={getValue("brand")}
          onChange={handleChange}
        >
          <option value="">All brands</option>

          {brands.map((brand) => (
            <option key={brand.id} value={brand.slug}>
              {brand.name}
            </option>
          ))}
        </select>
      </div>

      <div className="shop-filter-group">
        <label>Price range (₦)</label>

        <div className="shop-filter-group__price">
          <input
            type="number"
            name="min_price"
            min="0"
            placeholder="Minimum"
            value={getValue("min_price")}
            onChange={handleChange}
          />

          <input
            type="number"
            name="max_price"
            min="0"
            placeholder="Maximum"
            value={getValue("max_price")}
            onChange={handleChange}
          />
        </div>
      </div>

      <div className="shop-filter-group">
        <label htmlFor="filter-size">Size</label>

        <input
          id="filter-size"
          type="text"
          name="size"
          placeholder="e.g. M, 38, UK 6"
          value={getValue("size")}
          onChange={handleChange}
        />
      </div>

      <div className="shop-filter-group">
        <label htmlFor="filter-color">Colour or shade</label>

        <input
          id="filter-color"
          type="text"
          name="color"
          placeholder="e.g. Black, Nude"
          value={getValue("color")}
          onChange={handleChange}
        />
      </div>

      <div className="shop-filter-group">
        <label htmlFor="filter-undertone">Undertone</label>

        <select
          id="filter-undertone"
          name="undertone"
          value={getValue("undertone")}
          onChange={handleChange}
        >
          <option value="">All undertones</option>
          <option value="warm">Warm</option>
          <option value="cool">Cool</option>
          <option value="neutral">Neutral</option>
        </select>
      </div>

      <div className="shop-filter-group shop-filter-group--checkbox">
        <label>
          <input
            type="checkbox"
            name="is_new_arrival"
            checked={getValue("is_new_arrival") === "true"}
            onChange={(event) =>
              onFilterChange(
                "is_new_arrival",
                event.target.checked ? "true" : ""
              )
            }
          />
          New arrivals
        </label>

        <label>
          <input
            type="checkbox"
            name="is_trending"
            checked={getValue("is_trending") === "true"}
            onChange={(event) =>
              onFilterChange(
                "is_trending",
                event.target.checked ? "true" : ""
              )
            }
          />
          Trending
        </label>
      </div>
    </aside>
  );
}

export default ShopFilters;