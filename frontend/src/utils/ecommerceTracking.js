import { trackEvent } from "../services/analytics";

function createAnalyticsItem(product, quantity = 1) {
  if (!product) return null;

  return {
    item_id: String(product.sku || product.id || product.slug),
    item_name: product.name,
    item_brand: product.brand?.name || undefined,
    item_category: product.category?.name || undefined,
    price: Number(product.price),
    quantity: Number(quantity),
  };
}

export function trackProductView(product) {
  const item = createAnalyticsItem(product);

  if (!item) return;

  trackEvent("view_item", {
    currency: "NGN",
    value: item.price,
    items: [item],
  });
}

export function trackProductList(products, listName) {
  const items = products
    .map((product) => createAnalyticsItem(product))
    .filter(Boolean);

  if (!items.length) return;

  trackEvent("view_item_list", {
    item_list_name: listName,
    items,
  });
}

export function trackProductSelection(product, listName) {
  const item = createAnalyticsItem(product);

  if (!item) return;

  trackEvent("select_item", {
    item_list_name: listName,
    items: [item],
  });
}

export function trackAddToCart(product, quantity = 1) {
  const item = createAnalyticsItem(product, quantity);

  if (!item) return;

  trackEvent("add_to_cart", {
    currency: "NGN",
    value: item.price * item.quantity,
    items: [item],
  });
}

export function trackRemoveFromCart(product, quantity = 1) {
  const item = createAnalyticsItem(product, quantity);

  if (!item) return;

  trackEvent("remove_from_cart", {
    currency: "NGN",
    value: item.price * item.quantity,
    items: [item],
  });
}

export function trackCheckout(cart) {
  const items = (cart?.items || [])
    .map((cartItem) =>
      createAnalyticsItem(
        cartItem.product,
        cartItem.quantity
      )
    )
    .filter(Boolean);

  if (!items.length) return;

  trackEvent("begin_checkout", {
    currency: "NGN",
    value: Number(cart.total),
    items,
  });
}

// --- NEW: PURCHASE TRACKING ---
export function trackPurchase(order) {
  if (!order?.reference || !order?.items?.length) {
    return;
  }

  const storageKey = `luxelane-purchase-${order.reference}`;

  // Prevent duplicate purchase events in the same browser session.
  if (sessionStorage.getItem(storageKey)) {
    return;
  }

  const items = order.items
    .map((orderItem) => ({
      item_id: String(orderItem.sku || orderItem.product_id),
      item_name: orderItem.product_name,
      item_brand: orderItem.brand_name || undefined,
      price: Number(orderItem.unit_price_at_purchase),
      quantity: Number(orderItem.quantity),
    }))
    .filter((item) =>
      item.item_name &&
      Number.isFinite(item.price) &&
      Number.isFinite(item.quantity)
    );

  if (!items.length) return;

  const value = Number(order.total);

  if (!Number.isFinite(value) || value < 0) return;

  trackEvent("purchase", {
    transaction_id: order.reference,
    currency: "NGN",
    value,
    items,
  });

  sessionStorage.setItem(storageKey, "sent");
}