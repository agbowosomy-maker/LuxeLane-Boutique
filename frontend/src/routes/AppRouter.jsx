import { createBrowserRouter } from "react-router-dom";

import RootLayout from "../layouts/RootLayout";
import NotFound from "../pages/public/NotFound";
import Offline from "../pages/public/Offline";
import RoutePlaceholder from "../pages/RoutePlaceholder";
import HomePage from "../pages/public/HomePage";

const router = createBrowserRouter([
  {
    path: "/",
    element: <RootLayout />,
    errorElement: <Offline />,

    children: [
      {
        index: true,
        element: (
          <RoutePlaceholder
            title="LuxeLane Boutique"
            description="Your destination for fashion, beauty and more."
          />
        ),
      },

      {
        path: "shop",
        element: (
          <RoutePlaceholder
            title="Shop All"
            description="Discover the LuxeLane collection."
          />
        ),
      },

      {
        path: "product/:slug",
        element: (
          <RoutePlaceholder
            title="Product Details"
            description="Discover product details and available options."
          />
        ),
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
        element: (
          <RoutePlaceholder
            title="Shopping Bag"
            description="Your selected items will appear here."
          />
        ),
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
  {
  path: "/",
  element: <HomePage />,
}
]);

export default router;