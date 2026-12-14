import { useCallback, useEffect, useMemo, useState } from "react";
import api, { getAccessToken } from "../services/api";
import { CartContext } from "./cartContextInstance";

const GUEST_TOKEN_KEY = "luxelane_guest_cart_token";
const GUEST_CART_KEY = "luxelane_guest_cart";

function readGuestCart() {
  try {
    return JSON.parse(
      localStorage.getItem(GUEST_CART_KEY) || "[]"
    );
  } catch {
    return [];
  }
}

function readGuestToken() {
  return localStorage.getItem(GUEST_TOKEN_KEY);
}

function getHeaders(token) {
  return token ? { "X-Cart-Token": token } : {};
}

export function CartProvider({ children }) {
  const [cart, setCart] = useState({
    items: readGuestCart(),
    saved_items: [],
    subtotal: "0.00",
    item_count: 0,
    free_delivery_threshold: "100000",
    remaining_for_free_delivery: "100000",
    free_delivery_progress: 0,
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [drawerOpen, setDrawerOpen] = useState(false);

  const [isAuthenticated, setIsAuthenticated] = useState(
    () => Boolean(getAccessToken())
  );

  useEffect(() => {
    const syncAuthentication = () => {
      setIsAuthenticated(Boolean(getAccessToken()));
    };

    window.addEventListener(
      "auth:session-changed",
      syncAuthentication
    );

    window.addEventListener(
      "auth:session-expired",
      syncAuthentication
    );

    return () => {
      window.removeEventListener(
        "auth:session-changed",
        syncAuthentication
      );

      window.removeEventListener(
        "auth:session-expired",
        syncAuthentication
      );
    };
  }, []);

  const saveGuestCart = useCallback((nextCart) => {
    localStorage.setItem(
      GUEST_CART_KEY,
      JSON.stringify(nextCart.items || [])
    );
  }, []);

  const syncCart = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const response = await api.get("/cart/", {
        headers: getHeaders(readGuestToken()),
      });

      setCart(response.data);

      if (!isAuthenticated) {
        if (response.data.guest_token) {
          localStorage.setItem(
            GUEST_TOKEN_KEY,
            response.data.guest_token
          );
        }
        saveGuestCart(response.data);
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "We couldn't load your shopping bag."
      );
    } finally {
      setLoading(false);
    }
  }, [isAuthenticated, saveGuestCart]);

  useEffect(() => {
    let active = true;
    
    const fetchCart = async () => {
      try {
        const response = await api.get("/cart/", {
          headers: getHeaders(readGuestToken()),
        });
        
        if (active) {
          setCart(response.data);
          if (!isAuthenticated && response.data.guest_token) {
            localStorage.setItem(GUEST_TOKEN_KEY, response.data.guest_token);
            saveGuestCart(response.data);
          }
        }
      } catch (err) {
        if (active) {
          setError(err.response?.data?.detail || "We couldn't load your shopping bag.");
        }
      }
    };

    fetchCart();

    return () => {
      active = false;
    };
  }, [isAuthenticated, saveGuestCart]);

  const addToCart = useCallback(async (product, variant, quantity = 1) => {
    setError("");

    try {
      const response = await api.post(
        "/cart/items/",
        {
          product: product.id,
          variant: variant?.id ?? null,
          quantity,
        },
        {
          headers: getHeaders(readGuestToken()),
        }
      );

      const nextCart = response.data.cart;

      setCart(nextCart);

      if (!isAuthenticated) {
        if (nextCart.guest_token) {
          localStorage.setItem(
            GUEST_TOKEN_KEY,
            nextCart.guest_token
          );
        }
        saveGuestCart(nextCart);
      }

      setDrawerOpen(true);
      return { success: true };
    } catch (err) {
      const message =
        err.response?.data?.quantity?.[0] ||
        err.response?.data?.detail ||
        "Unable to add this item to your bag.";

      setError(message);
      return { success: false, message };
    }
  }, [isAuthenticated, saveGuestCart]);

  const updateQuantity = useCallback(async (itemId, quantity) => {
    try {
      const response = await api.patch(
        `/cart/items/${itemId}/`,
        { quantity },
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data);
      saveGuestCart(response.data);
      return true;
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update this item."
      );
      return false;
    }
  }, [saveGuestCart]);

  const removeItem = useCallback(async (itemId) => {
    try {
      const response = await api.delete(
        `/cart/items/${itemId}/remove/`,
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data);
      saveGuestCart(response.data);
      return true;
    } catch {
      setError("Unable to remove this item.");
      return false;
    }
  }, [saveGuestCart]);

  const saveForLater = useCallback(async (itemId) => {
    try {
      const response = await api.post(
        `/cart/items/${itemId}/save/`,
        {},
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data);
      saveGuestCart(response.data);
      return true;
    } catch {
      setError("Unable to save this item.");
      return false;
    }
  }, [saveGuestCart]);

  const moveToBag = useCallback(async (itemId) => {
    try {
      const response = await api.post(
        `/cart/items/${itemId}/move-to-bag/`,
        {},
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data);
      saveGuestCart(response.data);
      return true;
    } catch {
      setError("Unable to move this item into your bag.");
      return false;
    }
  }, [saveGuestCart]);

  const mergeGuestCart = useCallback(async () => {
    const guestToken = readGuestToken();

    if (!guestToken) {
      await syncCart();
      return;
    }

    try {
      const response = await api.post("/cart/merge/", {
        guest_token: guestToken,
      });

      setCart(response.data);
      localStorage.removeItem(GUEST_TOKEN_KEY);
      localStorage.removeItem(GUEST_CART_KEY);
      await syncCart();
    } catch {
      setError("We couldn't merge your guest bag. Please refresh.");
    }
  }, [syncCart]);

  const applyCoupon = useCallback(async (code) => {
    try {
      const response = await api.post(
        "/cart/apply-coupon/",
        { code },
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data.cart);
      saveGuestCart(response.data.cart);

      return {
        success: true,
        message: response.data.message,
      };
    } catch (err) {
      return {
        success: false,
        message:
          err.response?.data?.detail ||
          "We couldn't apply that coupon.",
      };
    }
  }, [saveGuestCart]);

  const removeCoupon = useCallback(async () => {
    try {
      const response = await api.delete(
        "/cart/remove-coupon/",
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data.cart);
      saveGuestCart(response.data.cart);

      return { success: true };
    } catch {
      return { success: false };
    }
  }, [saveGuestCart]);

  const updateGiftOptions = useCallback(async (giftWrap, giftMessage) => {
    try {
      const response = await api.patch(
        "/cart/gift-options/",
        {
          gift_wrap: giftWrap,
          gift_message: giftMessage,
        },
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data.cart);
      saveGuestCart(response.data.cart);

      return { success: true };
    } catch (err) {
      return {
        success: false,
        message:
          err.response?.data?.detail ||
          "Unable to update gift options.",
      };
    }
  }, [saveGuestCart]);

  const redeemPoints = useCallback(async (points) => {
    try {
      const response = await api.post(
        "/cart/redeem-points/",
        { points },
        { headers: getHeaders(readGuestToken()) }
      );

      setCart(response.data.cart);

      return { success: true };
    } catch (err) {
      return {
        success: false,
        message:
          err.response?.data?.detail ||
          "Unable to apply reward points.",
      };
    }
  }, []);

  const openDrawer = useCallback(() => setDrawerOpen(true), []);
  const closeDrawer = useCallback(() => setDrawerOpen(false), []);

  const value = useMemo(() => ({
    cart,
    loading,
    error,
    drawerOpen,
    addToCart,
    updateQuantity,
    removeItem,
    saveForLater,
    moveToBag,
    mergeGuestCart,
    syncCart,
    openDrawer,
    closeDrawer,
    setDrawerOpen,
    // --- NEW ACTIONS ---
    applyCoupon,
    removeCoupon,
    updateGiftOptions,
    redeemPoints,
  }), [
    cart, loading, error, drawerOpen,
    addToCart, updateQuantity, removeItem, saveForLater,
    moveToBag, mergeGuestCart, syncCart, openDrawer, closeDrawer,
    // --- NEW DEPENDENCIES ---
    applyCoupon, removeCoupon, updateGiftOptions, redeemPoints
  ]);

  return (
    <CartContext.Provider value={value}>
      {children}
    </CartContext.Provider>
  );
}