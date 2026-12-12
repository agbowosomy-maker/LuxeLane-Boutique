import { useCallback, useEffect, useState } from "react";
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  BarChart,
  Bar,
} from "recharts";

import {
  CalendarDays,
  TrendingUp,
  Wallet,
  ShoppingBag,
  RefreshCcw,
  Truck,
  Download,
} from "lucide-react";

import analyticsService from "../../services/analyticsService";
import "../../styles/admin-analytics.css";


const formatNaira = (value) =>
  new Intl.NumberFormat("en-NG", {
    style: "currency",
    currency: "NGN",
    maximumFractionDigits: 0,
  }).format(Number(value || 0));


const formatNumber = (value) =>
  new Intl.NumberFormat("en-NG").format(Number(value || 0));


const getDateString = (date) => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
};


function AnalyticsStat({ icon: Icon, label, value, description }) {
  return (
    <div className="analytics-stat">
      <div className="analytics-stat-icon">
        <Icon size={21} />
      </div>

      <p>{label}</p>

      <h3>{value}</h3>

      <span>{description}</span>
    </div>
  );
}


async function fetchAnalyticsData(dates, groupBy) {
  const params = {
    ...dates,
  };

  const [
    overviewResponse,
    salesResponse,
    breakdownResponse,
  ] = await Promise.all([
    analyticsService.getOverview(params),
    analyticsService.getSalesTrend({
      ...params,
      group_by: groupBy,
    }),
    analyticsService.getProductBreakdown(params),
  ]);

  return {
    overview: overviewResponse.data,
    sales: salesResponse.data.results || [],
    breakdown: {
      categories: breakdownResponse.data.categories || [],
      brands: breakdownResponse.data.brands || [],
    },
  };
}


export default function AdminAnalyticsPage() {
  const [overview, setOverview] = useState(null);
  const [sales, setSales] = useState([]);
  const [breakdown, setBreakdown] = useState({
    categories: [],
    brands: [],
  });

  const [groupBy, setGroupBy] = useState("day");

  const [dates, setDates] = useState(() => {
    const end = new Date();
    const start = new Date();

    start.setDate(start.getDate() - 29);

    return {
      start_date: getDateString(start),
      end_date: getDateString(end),
    };
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const applyAnalyticsResult = useCallback((result) => {
    setOverview(result.overview);
    setSales(result.sales);
    setBreakdown(result.breakdown);
  }, []);

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const result = await fetchAnalyticsData(dates, groupBy);
      applyAnalyticsResult(result);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load analytics. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }, [applyAnalyticsResult, dates, groupBy]);

  useEffect(() => {
    let active = true;

    Promise.resolve()
      .then(() => {
        if (!active) return null;
        setLoading(true);
        setError("");
        return fetchAnalyticsData(dates, groupBy);
      })
      .then((result) => {
        if (!active || !result) return;
        applyAnalyticsResult(result);
      })
      .catch((err) => {
        if (!active) return;
        setError(
          err.response?.data?.detail ||
          "Unable to load analytics. Please try again."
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
  }, [applyAnalyticsResult, dates, groupBy]);

  const updateDate = (field, value) => {
    setDates((previous) => ({
      ...previous,
      [field]: value,
    }));
  };

  const applyPreset = (days) => {
    const end = new Date();
    const start = new Date();

    start.setDate(start.getDate() - (days - 1));

    setDates({
      start_date: getDateString(start),
      end_date: getDateString(end),
    });
  };

  const exportSalesCSV = () => {
    if (!sales.length) return;

    const rows = [
      ["Date", "Revenue (NGN)", "Orders"],
      ...sales.map((item) => [
        item.date,
        item.revenue,
        item.orders,
      ]),
    ];

    const csv = rows
      .map((row) =>
        row.map((value) => {
          const text = String(value ?? "");
          return `"${text.replaceAll('"', '""')}"`;
        }).join(",")
      )
      .join("\n");

    const blob = new Blob(
      [csv],
      { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "luxelane-sales-report.csv";
    link.click();

    URL.revokeObjectURL(url);
  };

  if (loading && !overview) {
    return (
      <div className="analytics-loading">
        <RefreshCcw size={24} className="analytics-spin" />
        <p>Preparing your analytics...</p>
      </div>
    );
  }

  if (error && !overview) {
    return (
      <div className="analytics-error">
        <h2>Analytics unavailable</h2>
        <p>{error}</p>
        <button onClick={loadAnalytics}>
          Try again
        </button>
      </div>
    );
  }

  const revenue = overview?.revenue || {};
  const orders = overview?.orders || {};
  const delivery = overview?.delivery || {};

  return (
    <div className="admin-analytics">

      <div className="analytics-heading">
        <div>
          <span className="analytics-eyebrow">
            BUSINESS PERFORMANCE
          </span>

          <h1>Analytics & Reports</h1>

          <p>
            Understand sales, revenue and customer order
            activity across LuxeLane Boutique.
          </p>
        </div>

        <button
          className="analytics-export-button"
          onClick={exportSalesCSV}
          disabled={!sales.length}
        >
          <Download size={17} />
          Export sales CSV
        </button>
      </div>

      <section className="analytics-filter-panel">

        <div className="analytics-filter-title">
          <CalendarDays size={19} />
          <h2>Reporting period</h2>
        </div>

        <div className="analytics-presets">
          <button onClick={() => applyPreset(7)}>
            7 days
          </button>

          <button onClick={() => applyPreset(30)}>
            30 days
          </button>

          <button onClick={() => applyPreset(90)}>
            90 days
          </button>
        </div>

        <div className="analytics-date-fields">
          <label>
            Start date
            <input
              type="date"
              value={dates.start_date}
              max={dates.end_date}
              onChange={(event) =>
                updateDate("start_date", event.target.value)
              }
            />
          </label>

          <label>
            End date
            <input
              type="date"
              value={dates.end_date}
              min={dates.start_date}
              max={getDateString(new Date())}
              onChange={(event) =>
                updateDate("end_date", event.target.value)
              }
            />
          </label>
        </div>

        <button
          className="analytics-apply-button"
          onClick={loadAnalytics}
          disabled={loading}
        >
          {loading ? "Updating..." : "Apply filters"}
        </button>
      </section>

      {error && (
        <div className="analytics-inline-error">
          {error}
        </div>
      )}

      <section className="analytics-section">
        <div className="analytics-section-heading">
          <div>
            <h2>Revenue overview</h2>
            <p>Financial performance for the selected period.</p>
          </div>
        </div>

        <div className="analytics-stats-grid">

          <AnalyticsStat
            icon={Wallet}
            label="Gross revenue"
            value={formatNaira(revenue.gross_revenue)}
            description="Successfully paid orders"
          />

          <AnalyticsStat
            icon={RefreshCcw}
            label="Refunds"
            value={formatNaira(revenue.refund_total)}
            description="Recorded refunds"
          />

          <AnalyticsStat
            icon={TrendingUp}
            label="Net revenue"
            value={formatNaira(revenue.net_revenue)}
            description="After recorded refunds"
          />

          <AnalyticsStat
            icon={ShoppingBag}
            label="Average order value"
            value={formatNaira(revenue.average_order_value)}
            description="Average paid order"
          />

        </div>
      </section>

      <section className="analytics-section">
        <div className="analytics-section-heading">
          <div>
            <h2>Sales performance</h2>
            <p>Revenue generated from paid orders.</p>
          </div>

          <select
            value={groupBy}
            onChange={(event) => setGroupBy(event.target.value)}
            aria-label="Sales chart grouping"
          >
            <option value="day">Daily</option>
            <option value="month">Monthly</option>
          </select>
        </div>

        <div className="analytics-chart-panel">
          {sales.length ? (
            <ResponsiveContainer width="100%" height={320}>
              <LineChart data={sales}>
                <CartesianGrid strokeDasharray="3 3" />

                <XAxis
                  dataKey="date"
                  tick={{ fontSize: 11 }}
                />

                <YAxis
                  tickFormatter={(value) =>
                    `₦${Number(value).toLocaleString("en-NG")}`
                  }
                  tick={{ fontSize: 11 }}
                />

                <Tooltip
                  formatter={(value) => formatNaira(value)}
                />

                <Legend />

                <Line
                  type="monotone"
                  dataKey="revenue"
                  name="Revenue"
                  stroke="#B8864B"
                  strokeWidth={3}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No sales data for this period.
            </div>
          )}
        </div>

        <div className="analytics-order-summary">
          <div>
            <span>Total orders</span>
            <strong>{formatNumber(orders.total_orders)}</strong>
          </div>

          <div>
            <span>Paid orders</span>
            <strong>{formatNumber(orders.paid_orders)}</strong>
          </div>

          <div>
            <span>Awaiting payment</span>
            <strong>{formatNumber(orders.pending_payment)}</strong>
          </div>

          <div>
            <span>Failed payments</span>
            <strong>{formatNumber(orders.failed_payments)}</strong>
          </div>
        </div>
      </section>

      <section className="analytics-section">
        <div className="analytics-section-heading">
          <div>
            <h2>Delivery performance</h2>
            <p>Order fulfilment activity during this period.</p>
          </div>
        </div>

        <div className="analytics-delivery-grid">
          <div className="analytics-delivery-card">
            <Truck size={22} />
            <span>Delivered</span>
            <strong>{formatNumber(delivery.delivered)}</strong>
          </div>

          <div className="analytics-delivery-card">
            <Truck size={22} />
            <span>Shipped</span>
            <strong>{formatNumber(delivery.shipped)}</strong>
          </div>

          <div className="analytics-delivery-card">
            <ShoppingBag size={22} />
            <span>Processing</span>
            <strong>{formatNumber(delivery.processing)}</strong>
          </div>

          <div className="analytics-delivery-card">
            <RefreshCcw size={22} />
            <span>Cancelled</span>
            <strong>{formatNumber(delivery.cancelled)}</strong>
          </div>
        </div>

        <div className="analytics-chart-panel">
          <h3>Orders by delivery method</h3>

          {delivery.by_method?.length ? (
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={delivery.by_method}>
                <CartesianGrid strokeDasharray="3 3" />

                <XAxis dataKey="delivery_method" />

                <YAxis allowDecimals={false} />

                <Tooltip />

                <Bar
                  dataKey="count"
                  name="Orders"
                  fill="#B8864B"
                  radius={[5, 5, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="analytics-empty">
              No delivery data available.
            </div>
          )}
        </div>
      </section>

      <section className="analytics-section">
        <div className="analytics-section-heading">
          <div>
            <h2>Product performance</h2>
            <p>Revenue and units sold by category and brand.</p>
          </div>
        </div>

        <div className="analytics-breakdown-grid">

          <div className="analytics-breakdown-panel">
            <h3>Top categories</h3>

            {breakdown.categories.length ? (
              <ResponsiveContainer width="100%" height={280}>
                <BarChart
                  data={breakdown.categories}
                  layout="vertical"
                  margin={{ left: 15, right: 20 }}
                >
                  <CartesianGrid strokeDasharray="3 3" />

                  <XAxis type="number" />

                  <YAxis
                    type="category"
                    dataKey="name"
                    width={100}
                    tick={{ fontSize: 11 }}
                  />

                  <Tooltip
                    formatter={(value) => formatNaira(value)}
                  />

                  <Bar
                    dataKey="revenue"
                    name="Revenue"
                    fill="#B8864B"
                    radius={[0, 5, 5, 0]}
                  />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="analytics-empty">
                No category sales yet.
              </div>
            )}
          </div>

          <div className="analytics-breakdown-panel">
            <h3>Top brands</h3>

            {breakdown.brands.length ? (
              <div className="analytics-ranking-list">
                {breakdown.brands.map((brand, index) => (
                  <div
                    className="analytics-ranking-item"
                    key={`${brand.name}-${index}`}
                  >
                    <div>
                      <span className="analytics-rank">
                        {index + 1}
                      </span>

                      <div>
                        <strong>{brand.name}</strong>
                        <small>
                          {formatNumber(brand.units_sold)} units sold
                        </small>
                      </div>
                    </div>

                    <strong>{formatNaira(brand.revenue)}</strong>
                  </div>
                ))}
              </div>
            ) : (
              <div className="analytics-empty">
                No brand sales yet.
              </div>
            )}
          </div>

        </div>
      </section>

    </div>
  );
}