import { createBrowserRouter } from "react-router-dom";

import RootLayout from "../layouts/RootLayout";
import NotFound from "../pages/public/NotFound";
import Offline from "../pages/public/Offline";
import RoutePlaceholder from "../pages/RoutePlaceholder";
import DesignSystemTest from "../pages/DesignSystemTest";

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
            description="Product information will appear here."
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
  index: true,
  element: <DesignSystemTest />,
},
]);

export default router;