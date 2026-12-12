import { NavLink } from "react-router-dom";
import {
  UserRound,
  MapPin,
  Heart,
  ShoppingBag,
  SlidersHorizontal,
  Star,
  Calendar,
} from "lucide-react";

import "../../styles/account-sidebar.css";

const accountLinks = [
  {
    label: "Overview",
    path: "/account",
    icon: UserRound,
    end: true,
  },
  {
    label: "My Orders",
    path: "/account/orders",
    icon: ShoppingBag,
  },
  {
    label: "Personal Details",
    path: "/account/profile",
    icon: UserRound,
  },
  {
    label: "Address Book",
    path: "/account/addresses",
    icon: MapPin,
  },
  {
    label: "Style Preferences",
    path: "/account/preferences",
    icon: SlidersHorizontal,
  },
  {
    label: "My Wishlist",
    path: "/account/wishlist",
    icon: Heart,
  },
  {
    label: "My Reviews",
    path: "/account/reviews",
    icon: Star,
  },
  {
    label: "My Consultations",
    path: "/account/consultations",
    icon: Calendar,
  },
];

export default function AccountSidebar() {
  return (
    <aside className="account-sidebar">
      <div className="account-sidebar__heading">
        <span>MY ACCOUNT</span>
        <h2>Account Centre</h2>
      </div>

      <nav className="account-sidebar__nav">
        {accountLinks.map(({ label, path, icon: Icon, end }) => (
          <NavLink
            key={path}
            to={path}
            end={end}
            className={({ isActive }) =>
              `account-sidebar__link ${
                isActive ? "is-active" : ""
              }`
            }
          >
            <Icon size={18} strokeWidth={1.7} />
            <span>{label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}