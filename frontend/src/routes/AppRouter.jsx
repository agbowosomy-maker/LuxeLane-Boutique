import { createBrowserRouter } from "react-router-dom";

import RootLayout from "../layouts/RootLayout";
import NotFound from "../pages/public/NotFound";
import Offline from "../pages/public/Offline";
import RoutePlaceholder from "../pages/RoutePlaceholder";
import HomePage from "../pages/public/HomePage";
import ShopPage from "../pages/public/ShopPage";
import ProductDetailPage from "../pages/public/ProductDetailPage";
import BagPage from "../pages/public/BagPage";
import CheckoutPage from "../pages/CheckoutPage";
import CheckoutSuccessPage from "../pages/CheckoutSuccessPage";
import PaymentCallbackPage from "../pages/PaymentCallbackPage";
import ForgotPasswordPage from "../pages/ForgotPasswordPage";
import ResetPasswordPage from "../pages/ResetPasswordPage";
import AccountOrdersPage from "../pages/AccountOrdersPage";
import OrderDetailPage from "../pages/OrderDetailPage";
import GuestOrderLookupPage from "../pages/GuestOrderLookupPage";
import OrderReceiptPage from "../pages/OrderReceiptPage";
import ProtectedRoute from "../components/ProtectedRoute";
import ReturnRequestPage from "../pages/ReturnRequestPage";
import MyReturnsPage from "../pages/MyReturnsPage";
import ReturnDetailPage from "../pages/ReturnDetailPage";
import RecoverCartPage from "../pages/RecoverCartPage"; // <-- Added import

const router = createBrowserRouter([
  {
    path: "/",
    element: <RootLayout />,
    errorElement: <Offline />,

    children: [
      {
        index: true,
        element: <HomePage />,
      },
      {
        path: "shop",
        element: <ShopPage />,
      },
      {
        path: "product/:slug",
        element: <ProductDetailPage />,
      },
      {
        path: "login",
        element: (
          <RoutePlaceholder
            title="Welcome Back"
            description="Sign in to your LuxeLane account."
          />
        ),
      },
      {
        path: "register",
        element: (
          <RoutePlaceholder
            title="Create an Account"
            description="Join the LuxeLane community."
          />
        ),
      },
      {
        path: "account",
        element: (
          <RoutePlaceholder
            title="My Account"
            description="Manage your LuxeLane account."
          />
        ),
      },
      {
        path: "account/orders",
        element: <AccountOrdersPage />,
      },
      {
        path: "account/orders/:reference",
        element: <OrderDetailPage />,
      },
      {
        path: "account/orders/:reference/receipt",
        element: (
          <ProtectedRoute>
            <OrderReceiptPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/orders/:reference/return",
        element: (
          <ProtectedRoute>
            <ReturnRequestPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/returns",
        element: (
          <ProtectedRoute>
            <MyReturnsPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/returns/:reference",
        element: (
          <ProtectedRoute>
            <ReturnDetailPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "track-order",
        element: <GuestOrderLookupPage />,
      },
      {
        path: "wishlist",
        element: (
          <RoutePlaceholder
            title="My Wishlist"
            description="Your saved products will appear here."
          />
        ),
      },
      {
        path: "bag",
        element: <BagPage />,
      },
      
      // NEW ROUTE
      {
        path: "recover-cart/:token",
        element: <RecoverCartPage />,
      },
      
      {
        path: "contact",
        element: (
          <RoutePlaceholder
            title="Contact Us"
            description="Get in touch with LuxeLane."
          />
        ),
      },
      {
        path: "shipping",
        element: (
          <RoutePlaceholder
            title="Shipping Information"
            description="Learn about delivery options."
          />
        ),
      },
      {
        path: "returns",
        element: (
          <RoutePlaceholder
            title="Returns & Exchanges"
            description="Information about returns and exchanges."
          />
        ),
      },
      {
        path: "faq",
        element: (
          <RoutePlaceholder
            title="Frequently Asked Questions"
            description="Answers to common customer questions."
          />
        ),
      },
      {
        path: "privacy",
        element: (
          <RoutePlaceholder
            title="Privacy Policy"
            description="How LuxeLane handles customer information."
          />
        ),
      },
      {
        path: "terms",
        element: (
          <RoutePlaceholder
            title="Terms & Conditions"
            description="The terms governing the use of LuxeLane."
          />
        ),
      },
      {
        path: "offline",
        element: <Offline />,
      },
      {
        path: "checkout",
        element: <CheckoutPage />,
      },
      {
        path: "checkout/success/:reference",
        element: <CheckoutSuccessPage />,
      },
      {
        path: "payment/callback",
        element: <PaymentCallbackPage />,
      },
      {
        path: "forgot-password",
        element: <ForgotPasswordPage />,
      },
      {
        path: "reset-password",
        element: <ResetPasswordPage />,
      },
      {
        path: "*",
        element: <NotFound />,
      },
    ],
  },
  {
    path: "/admin",
    element: (
      <RoutePlaceholder
        title="Admin Dashboard"
        description="LuxeLane administration."
      />
    ),
  },
]);

export default router;