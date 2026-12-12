import { useCallback, useEffect, useState } from "react";

import {
  Boxes,
  AlertTriangle,
  PackageX,
  CheckCircle2,
  RefreshCw,
  Save,
  Settings2,
} from "lucide-react";

import adminCatalogueService from "../../services/adminCatalogueService";
import "../../styles/admin-inventory.css";


function InventoryCard({ icon, label, value, description }) {
  const IconComponent = icon;

  return (
    <div className="inventory-card">
      <div className="inventory-card-icon">
        <IconComponent size={21} />
      </div>

      <span>{label}</span>
      <strong>{value ?? 0}</strong>
      <small>{description}</small>
    </div>
  );
}


async function fetchInventoryData() {
  const [
    summaryResponse,
    lowStockResponse,
    sourcesResponse,
  ] = await Promise.all([
    adminCatalogueService.getInventorySummary(),
    adminCatalogueService.getLowStock(),
    adminCatalogueService.getCatalogueSources(),
  ]);

  const rows =
    lowStockResponse.data.results ||
    lowStockResponse.data;

  return {
    summary: summaryResponse.data,
    variants: rows,
    stockValues: Object.fromEntries(
      rows.map((variant) => [
        variant.id,
        variant.stock_quantity,
      ])
    ),
    sources: sourcesResponse.data.sources || [],
  };
}


export default function AdminInventoryPage() {
  const [summary, setSummary] = useState(null);
  const [variants, setVariants] = useState([]);
  const [sources, setSources] = useState([]);

  const [stockValues, setStockValues] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [savingId, setSavingId] = useState(null);

  const applyInventoryResult = useCallback((result) => {
    setSummary(result.summary);
    setVariants(result.variants);
    setStockValues(result.stockValues);
    setSources(result.sources);
  }, []);

  const loadInventory = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await fetchInventoryData();
      applyInventoryResult(result);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load inventory."
      );
    } finally {
      setLoading(false);
    }
  }, [applyInventoryResult]);

  useEffect(() => {
    let active = true;

    Promise.resolve()
      .then(() => {
        if (!active) return null;
        setLoading(true);
        setError("");
        return fetchInventoryData();
      })
      .then((result) => {
        if (!active || !result) return;
        applyInventoryResult(result);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err.response?.data?.detail ||
          "Unable to load inventory."
        );
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [applyInventoryResult]);

  const updateStock = async (variantId) => {
    const quantity = Number(stockValues[variantId]);

    if (
      !Number.isInteger(quantity) ||
      quantity < 0
    ) {
      setError("Stock must be a non-negative whole number.");
      return;
    }

    setSavingId(variantId);
    setError("");
    setMessage("");

    try {
      await adminCatalogueService.updateStock(
        variantId,
        quantity
      );

      setMessage("Inventory updated successfully.");
      await loadInventory();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update stock."
      );
    } finally {
      setSavingId(null);
    }
  };

  if (loading && !summary) {
    return (
      <div className="inventory-loading">
        Loading inventory...
      </div>
    );
  }

  return (
    <div className="admin-inventory">

      <div className="inventory-heading">
        <div>
          <span>STORE MANAGEMENT</span>
          <h1>Inventory</h1>
          <p>
            Monitor product availability and manage stock levels.
          </p>
        </div>

        <button
          className="inventory-refresh-button"
          onClick={loadInventory}
          disabled={loading}
        >
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>

      {error && (
        <div className="inventory-alert inventory-alert-error">
          {error}
        </div>
      )}

      {message && (
        <div className="inventory-alert inventory-alert-success">
          {message}
        </div>
      )}

      <section className="inventory-stats">
        <InventoryCard
          icon={Boxes}
          label="Total variants"
          value={summary?.total_variants}
          description="Registered product variants"
        />

        <InventoryCard
          icon={CheckCircle2}
          label="Available"
          value={summary?.available_variants}
          description="Above low-stock threshold"
        />

        <InventoryCard
          icon={AlertTriangle}
          label="Low stock"
          value={summary?.low_stock_variants}
          description="Needs attention"
        />

        <InventoryCard
          icon={PackageX}
          label="Out of stock"
          value={summary?.out_of_stock_variants}
          description="No available units"
        />
      </section>

      <section className="inventory-table-panel">
        <div className="inventory-panel-heading">
          <div>
            <h2>Low-stock alerts</h2>
            <p>
              Variants with {summary?.threshold ?? 5} or fewer
              units available.
            </p>
          </div>
        </div>

        {variants.length ? (
          <div className="inventory-table-scroll">
            <table className="inventory-table">
              <thead>
                <tr>
                  <th>Product</th>
                  <th>Variant</th>
                  <th>Current stock</th>
                  <th>New stock</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                {variants.map((variant) => (
                  <tr key={variant.id}>
                    <td>
                      <strong>{variant.product_name}</strong>
                    </td>

                    <td>
                      {variant.color_or_shade_name ||
                        variant.value ||
                        variant.variant_type}
                    </td>

                    <td>
                      <span
                        className={
                          variant.stock_quantity === 0
                            ? "inventory-stock-out"
                            : "inventory-stock-low"
                        }
                      >
                        {variant.stock_quantity}
                      </span>
                    </td>

                    <td>
                      <input
                        type="number"
                        min="0"
                        step="1"
                        value={stockValues[variant.id] ?? ""}
                        onChange={(event) =>
                          setStockValues((previous) => ({
                            ...previous,
                            [variant.id]: event.target.value,
                          }))
                        }
                        aria-label={`New stock for ${variant.product_name}`}
                      />
                    </td>

                    <td>
                      <button
                        className="inventory-save-button"
                        disabled={savingId === variant.id}
                        onClick={() => updateStock(variant.id)}
                      >
                        <Save size={15} />
                        {savingId === variant.id
                          ? "Saving..."
                          : "Update"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="inventory-empty">
            <CheckCircle2 size={28} />
            <p>No low-stock variants need attention.</p>
          </div>
        )}
      </section>

      <section className="inventory-sources-panel">
        <div className="inventory-panel-heading">
          <div>
            <h2>Catalogue integrations</h2>
            <p>
              Check which external catalogue connections
              are configured.
            </p>
          </div>

          <Settings2 size={21} />
        </div>

        <div className="inventory-source-list">
          {sources.map((source) => (
            <div
              className="inventory-source"
              key={source.name}
            >
              <div>
                <strong>{source.name}</strong>
                <small>
                  {source.configured
                    ? "Configuration detected"
                    : "Not configured"}
                </small>
              </div>

              <span
                className={
                  source.configured
                    ? "inventory-source-active"
                    : "inventory-source-inactive"
                }
              >
                {source.configured ? "Configured" : "Unavailable"}
              </span>
            </div>
          ))}
        </div>

        <div className="inventory-sync-instructions">
          <strong>Manual catalogue synchronisation</strong>

          <p>
            Run the existing Django management command from
            the backend directory when you are ready to
            synchronise the configured sources.
          </p>

          <code>python manage.py sync_catalog</code>
        </div>
      </section>

    </div>
  );
}