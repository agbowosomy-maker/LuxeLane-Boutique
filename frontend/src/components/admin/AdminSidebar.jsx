import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  ShoppingBag,
  Package,
  Users,
  Star,
  BarChart3,
  Settings,
  LogOut,
  X,
  Boxes,
  PackageCheck,
  Calendar,
  FileText,
} from "lucide-react";

import "../../styles/admin-sidebar.css";

const navigationGroups = [
  {
    title: "MAIN MENU",
    links: [
      {
        label: "Overview",
        path: "/admin",
        icon: LayoutDashboard,
        end: true,
      },
      {
        label: "Orders",
        path: "/admin/orders",
        icon: ShoppingBag,
      },
      {
        label: "Products",
        path: "/admin/products",
        icon: Package,
      },
      {
        label: "Inventory",
        path: "/admin/inventory",
        icon: Boxes,
      },
      {
        label: "Customers",
        path: "/admin/customers",
        icon: Users,
      },
      {
        label: "Reviews",
        path: "/admin/reviews",
        icon: Star,
      },
    ],
  },
  {
    title: "MANAGEMENT",
    links: [
      {
        label: "Returns",
        path: "/admin/returns",
        icon: PackageCheck,
      },
      {
        label: "Consultations",
        path: "/admin/consultations",
        icon: Calendar,
      },
      {
        label: "Editorial",
        path: "/admin/editorial",
        icon: FileText,
      },
      {
        label: "Analytics",
        path: "/admin/analytics",
        icon: BarChart3,
      },
      {
        label: "Settings",
        path: "/admin/settings",
        icon: Settings,
      },
    ],
  },
];

export default function AdminSidebar({
  open,
  onClose,
  onLogout,
}) {
  return (
    <>
      <div
        className={`admin-sidebar-overlay ${open ? "is-visible" : ""}`}
        onClick={onClose}
        aria-hidden="true"
      />

      <aside
        className={`admin-sidebar ${open ? "is-open" : ""}`}
      >
        <div className="admin-sidebar__brand">
          <div>
            <h2>LuxeLane</h2>
            <span>ADMINISTRATION</span>
          </div>

          <button
            type="button"
            className="admin-sidebar__close"
            onClick={onClose}
            aria-label="Close navigation"
          >
            <X size={20} />
          </button>
        </div>

        <nav className="admin-sidebar__navigation">
          {navigationGroups.map((group) => (
            <div
              className="admin-sidebar__group"
              key={group.title}
            >
              <span className="admin-sidebar__group-title">
                {group.title}
              </span>

              {group.links.map((link) => {
                const Icon = link.icon;

                return (
                  <NavLink
                    key={link.path}
                    to={link.path}
                    end={link.end}
                    onClick={onClose}
                    className={({ isActive }) =>
                      `admin-sidebar__link ${
                        isActive ? "is-active" : ""
                      }`
                    }
                  >
                    <Icon size={18} strokeWidth={1.7} />
                    <span>{link.label}</span>
                  </NavLink>
                );
              })}
            </div>
          ))}
        </nav>

        <div className="admin-sidebar__footer">
          <button
            type="button"
            onClick={onLogout}
            className="admin-sidebar__logout"
          >
            <LogOut size={18} />
            <span>Sign out</span>
          </button>
        </div>
      </aside>
    </>
  );
}