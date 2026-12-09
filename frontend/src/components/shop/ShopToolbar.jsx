import { SlidersHorizontal } from "lucide-react";
import "../../styles/shop-toolbar.css";

function ShopToolbar({
  resultCount,
  sort,
  onSortChange,
  onOpenFilters,
}) {
  return (
    <div className="shop-toolbar">
      <div className="shop-toolbar__results">
        <span>{resultCount} products</span>
      </div>

      <div className="shop-toolbar__actions">
        <button
          type="button"
          className="shop-toolbar__filter-button"
          onClick={onOpenFilters}
        >
          <SlidersHorizontal size={17} />
          Filters
        </button>

        <label htmlFor="shop-sort">Sort by</label>

        <select
          id="shop-sort"
          value={sort}
          onChange={(event) => onSortChange(event.target.value)}
        >
          <option value="-created_at">Newest</option>
          <option value="price">Price: low to high</option>
          <option value="-price">Price: high to low</option>
          <option value="name">Name: A–Z</option>
          <option value="-name">Name: Z–A</option>
        </select>
      </div>
    </div>
  );
}

export default ShopToolbar;