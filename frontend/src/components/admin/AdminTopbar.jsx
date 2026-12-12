
import { Menu, Bell, UserRound } from "lucide-react";
import "../../styles/admin-topbar.css";

export default function AdminTopbar({
  onMenuClick,
  adminName,
}) {
  return (
    <header className="admin-topbar">
      <div className="admin-topbar__left">
        <button
          type="button"
          className="admin-topbar__menu"
          onClick={onMenuClick}
          aria-label="Open admin navigation"
        >
          <Menu size={22} />
        </button>

        <div className="admin-topbar__breadcrumb">
          <span>Administration</span>
          <span className="admin-topbar__separator">/</span>
          <strong>Overview</strong>
        </div>
      </div>

      <div className="admin-topbar__right">
        <button
          type="button"
          className="admin-topbar__notification"
          aria-label="Notifications"
          title="Notifications will be available in a later phase"
        >
          <Bell size={19} />
        </button>

        <div className="admin-topbar__profile">
          <div className="admin-topbar__avatar">
            <UserRound size={18} />
          </div>

          <div className="admin-topbar__identity">
            <strong>{adminName || "Administrator"}</strong>
            <span>Store Admin</span>
          </div>
        </div>
      </div>
    </header>
  );
}
