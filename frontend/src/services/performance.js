import {
  onCLS,
  onINP,
  onLCP,
} from "web-vitals";

import { trackEvent } from "./analytics";

export function initialisePerformanceMonitoring() {
  function reportMetric(metric) {
    trackEvent("web_vital", {
      metric_name: metric.name,
      metric_value: Math.round(metric.value),
      metric_rating: metric.rating,
    });
  }

  onCLS(reportMetric);
  onINP(reportMetric);
  onLCP(reportMetric);
}