import { useEffect, useRef } from "react";
import { useLocation } from "react-router-dom";

import { trackPageView } from "../../services/analytics";

function AnalyticsPageTracker() {
  const location = useLocation();
  const previousPath = useRef(null);

  const currentPath =
    location.pathname + location.search;

  useEffect(() => {
    if (previousPath.current !== null) {
      trackPageView(currentPath);
    }

    previousPath.current = currentPath;
  }, [currentPath]);

  return null;
}

export default AnalyticsPageTracker;