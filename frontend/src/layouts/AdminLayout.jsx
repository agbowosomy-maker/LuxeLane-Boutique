import { useState } from "react";
import { Outlet, useNavigate } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import AdminSidebar from "../components/admin/AdminSidebar";
import AdminTopbar from "../components/admin/AdminTopbar";

import "../styles/admin-layout.css";

export default function AdminLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const { user, logout } = useAuth();
  const navigate = useNavigate();

  async function handleLogout() {
    try {
      await logout();
    } finally {
      navigate("/admin/login", { replace: true });
    }
  }

  const adminName =
    user?.first_name ||
    user?.email ||
    "Administrator";

  return (
    <div className="admin-layout">
      <AdminSidebar
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
        onLogout={handleLogout}
      />

      <div className="admin-layout__main">
        <AdminTopbar
          onMenuClick={() => setSidebarOpen(true)}
          adminName={adminName}
        />

        <main className="admin-layout__content">
          <Outlet />
        </main>

        <footer className="admin-layout__footer">
          <span>© {new Date().getFullYear()} LuxeLane Boutique</span>
          <span>Administration Portal</span>
        </footer>
      </div>
    </div>
  );
}