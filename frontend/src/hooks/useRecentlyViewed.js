import { useState } from "react";
import { getRecentlyViewed } from "../utils/recentlyViewed";

export default function useRecentlyViewed() {
  const [products] = useState(() => getRecentlyViewed());

  return products;
}
