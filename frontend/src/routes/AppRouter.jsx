import { createBrowserRouter } from "react-router-dom";

// Layouts
import RootLayout from "../layouts/RootLayout";
import AdminLayout from "../layouts/AdminLayout";

// Customer Pages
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
import ReturnRequestPage from "../pages/ReturnRequestPage";
import MyReturnsPage from "../pages/MyReturnsPage";
import ReturnDetailPage from "../pages/ReturnDetailPage";

// Account Pages
import AccountDashboardPage from "../pages/account/AccountDashboardPage";
import ProfilePage from "../pages/account/ProfilePage";
import AddressBookPage from "../pages/account/AddressBookPage";
import StylePreferencesPage from "../pages/account/StylePreferencesPage";
import WishlistPage from "../pages/account/WishlistPage";
import MyReviewsPage from "../pages/account/MyReviewsPage";
import ConsultationBookingPage from "../pages/ConsultationBookingPage";
import MyConsultationsPage from "../pages/MyConsultationsPage";

// New Public Pages
import StyleEditPage from "../pages/StyleEditPage";
import StyleArticlePage from "../pages/StyleArticlePage";
import FAQPage from "../pages/FaqPage";
import PolicyPage from "../pages/PolicyPage";

// Admin Pages
import AdminLoginPage from "../pages/admin/AdminLoginPage";
import AdminDashboardPage from "../pages/admin/AdminDashboardPage";
import AdminAccessDeniedPage from "../pages/admin/AdminAccessDeniedPage";
import AdminAnalyticsPage from "../pages/admin/AdminAnalyticsPage";
import AdminProductsPage from "../pages/admin/AdminProductsPage";
import AdminInventoryPage from "../pages/admin/AdminInventoryPage";
import AdminOrdersPage from "../pages/admin/AdminOrdersPage";
import AdminOrderDetailPage from "../pages/admin/AdminOrderDetailPage";
import AdminReturnsPage from "../pages/admin/AdminReturnsPage";
import AdminConsultationsPage from "../pages/admin/AdminConsultationsPage";
import AdminEditorialPage from "../pages/admin/AdminEditorialPage";

// Protected Routes
import ProtectedRoute from "../components/ProtectedRoute";
import AdminProtectedRoute from "../components/admin/AdminProtectedRoute";

const router = createBrowserRouter([
  // ---------------------------------------------------------
  // CUSTOMER / PUBLIC ROUTES
  // ---------------------------------------------------------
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

      // Protected Account Routes
      {
        path: "account",
        element: (
          <ProtectedRoute>
            <AccountDashboardPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/profile",
        element: (
          <ProtectedRoute>
            <ProfilePage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/addresses",
        element: (
          <ProtectedRoute>
            <AddressBookPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/preferences",
        element: (
          <ProtectedRoute>
            <StylePreferencesPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/wishlist",
        element: (
          <ProtectedRoute>
            <WishlistPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/reviews",
        element: (
          <ProtectedRoute>
            <MyReviewsPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/orders",
        element: (
          <ProtectedRoute>
            <AccountOrdersPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "account/orders/:reference",
        element: (
          <ProtectedRoute>
            <OrderDetailPage />
          </ProtectedRoute>
        ),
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
        path: "account/consultations",
        element: (
          <ProtectedRoute>
            <MyConsultationsPage />
          </ProtectedRoute>
        ),
      },

      // Public / Other Routes
      {
        path: "track-order",
        element: <GuestOrderLookupPage />,
      },
      {
        path: "wishlist",
        element: (
          <ProtectedRoute>
            <WishlistPage />
          </ProtectedRoute>
        ),
      },
      {
        path: "bag",
        element: <BagPage />,
      },
      {
        path: "recover-cart/:token",
        element: (
          <RoutePlaceholder
            title="Recover Bag"
            description="Restoring your saved shopping bag."
          />
        ),
      },
      {
        path: "consultations",
        element: <ConsultationBookingPage />,
      },

      // Style Edit & FAQ Routes
      {
        path: "style-edit",
        element: <StyleEditPage />,
      },
      {
        path: "style-edit/:slug",
        element: <StyleArticlePage />,
      },
      {
        path: "faqs",
        element: <FAQPage />,
      },

      // Policy Route
      {
        path: "policies/:policy",
        element: <PolicyPage />,
      },

      {
        path: "contact",
        element: <RoutePlaceholder title="Contact Us" description="Get in touch with LuxeLane." />,
      },
      {
        path: "shipping",
        element: <RoutePlaceholder title="Shipping Information" description="Learn about delivery options." />,
      },
      {
        path: "returns",
        element: <RoutePlaceholder title="Returns & Exchanges" description="Information about returns and exchanges." />,
      },
      {
        path: "faq",
        element: <RoutePlaceholder title="Frequently Asked Questions" description="Answers to common customer questions." />,
      },
      {
        path: "privacy",
        element: <RoutePlaceholder title="Privacy Policy" description="How LuxeLane handles customer information." />,
      },
      {
        path: "terms",
        element: <RoutePlaceholder title="Terms & Conditions" description="The terms governing the use of LuxeLane." />,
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

  // ---------------------------------------------------------
  // ADMIN ROUTES
  // ---------------------------------------------------------

  // 1. Admin Login (Public)
  {
    path: "/admin/login",
    element: <AdminLoginPage />,
  },

  // 2. Admin Access Denied (Public)
  {
    path: "/admin/access-denied",
    element: <AdminAccessDeniedPage />,
  },

  // 3. Protected Admin Routes
  {
    element: <AdminProtectedRoute />,
    children: [
      {
        element: <AdminLayout />,
        children: [
          {
            path: "/admin",
            element: <AdminDashboardPage />,
          },
          {
            path: "/admin/analytics",
            element: <AdminAnalyticsPage />,
          },
          {
            path: "/admin/products",
            element: <AdminProductsPage />,
          },
          {
            path: "/admin/inventory",
            element: <AdminInventoryPage />,
          },
          {
            path: "/admin/orders",
            element: <AdminOrdersPage />,
          },
          {
            path: "/admin/orders/:reference",
            element: <AdminOrderDetailPage />,
          },
          {
            path: "/admin/returns",
            element: <AdminReturnsPage />,
          },
          // NEW ROUTES
          {
            path: "/admin/consultations",
            element: <AdminConsultationsPage />,
          },
          {
            path: "/admin/editorial",
            element: <AdminEditorialPage />,
          },
        ],
      },
    ],
  },
]);

export default router;