const GA_ID = import.meta.env.VITE_GA4_MEASUREMENT_ID;
const META_ID = import.meta.env.VITE_META_PIXEL_ID;

let analyticsConsent = false;
let analyticsInitialised = false;

function loadGoogleAnalytics() {
  if (!GA_ID || window.gtag) return;

  const script = document.createElement("script");

  script.async = true;
  script.src =
    `https://www.googletagmanager.com/gtag/js?id=${GA_ID}`;

  document.head.appendChild(script);

  window.dataLayer = window.dataLayer || [];

  window.gtag = function () {
    window.dataLayer.push(arguments);
  };

  window.gtag("js", new Date());

  window.gtag("config", GA_ID, {
    send_page_view: false,
    anonymize_ip: true,
  });
}

function loadMetaPixel() {
  if (!META_ID || window.fbq) return;

  // Meta Pixel is loaded only after the visitor consents.
  (function (f, b, e, v, n, t, s) {
    if (f.fbq) return;

    n = f.fbq = function () {
      n.callMethod
        ? n.callMethod.apply(n, arguments)
        : n.queue.push(arguments);
    };

    if (!f._fbq) f._fbq = n;

    n.push = n;
    n.loaded = true;
    n.version = "2.0";
    n.queue = [];

    t = b.createElement(e);
    t.async = true;
    t.src = v;

    s = b.getElementsByTagName(e)[0];
    s.parentNode.insertBefore(t, s);
  })(
    window,
    document,
    "script",
    "https://connect.facebook.net/en_US/fbevents.js"
  );

  window.fbq("init", META_ID);
}

export function enableAnalytics() {
  analyticsConsent = true;

  loadGoogleAnalytics();
  loadMetaPixel();

  analyticsInitialised = true;

  trackEvent("page_view", {
    page_location: window.location.href,
    page_title: document.title,
  });
}

export function disableAnalytics() {
  analyticsConsent = false;
  analyticsInitialised = false;
}

export function hasAnalyticsConsent() {
  return analyticsConsent;
}

export function trackEvent(eventName, parameters = {}) {
  if (!analyticsConsent || !analyticsInitialised) return;

  if (typeof window.gtag === "function") {
    window.gtag("event", eventName, parameters);
  }

  if (typeof window.fbq === "function") {
    const metaEvents = {
      view_item: "ViewContent",
      add_to_cart: "AddToCart",
      begin_checkout: "InitiateCheckout",
      purchase: "Purchase",
      search: "Search",
    };

    const metaEvent = metaEvents[eventName];

    if (metaEvent) {
      // NEW: Format the parameters for Meta Pixel
      const items = parameters.items || [];

      window.fbq("track", metaEvent, {
        content_type: "product",
        content_ids: items.map((item) => item.item_id),
        value: Number(parameters.value || 0),
        currency: parameters.currency || "NGN",
      });
    }
  }
}

export function trackPageView(path) {
  if (!analyticsConsent || !analyticsInitialised) return;

  if (typeof window.gtag === "function") {
    window.gtag("event", "page_view", {
      page_path: path,
      page_location: window.location.origin + path,
      page_title: document.title,
    });
  }
}

export function reopenAnalyticsPreferences() {
  localStorage.removeItem("luxelane-analytics-consent");
  disableAnalytics();
  
  window.dispatchEvent(
    new Event("luxelane:open-analytics-preferences")
  );
}