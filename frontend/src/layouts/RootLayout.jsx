import { Outlet, useLocation } from "react-router-dom";

import AnnouncementBar from "../layout/AnnouncementBar";
import Header from "../layout/Header";
import Footer from "../layout/Footer";

function RootLayout() {
  const location = useLocation();

  const isAdminRoute = location.pathname.startsWith("/admin");

  if (isAdminRoute) {
    return <Outlet />;
  }

  return (
    <div className="storefront-layout">
      <AnnouncementBar />

      <Header />

      <main className="storefront-main">
        <Outlet />
      </main>

      <Footer />
    </div>
  );
}

export default RootLayout;