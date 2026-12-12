
import { Link } from "react-router-dom";
import { ShieldAlert } from "lucide-react";

import "../../styles/admin-layout.css";

export default function AdminAccessDeniedPage() {
  return (
    <main className="admin-access-denied">
      <ShieldAlert size={48} strokeWidth={1.4} />

      <span>RESTRICTED AREA</span>

      <h1>Access denied</h1>

      <p>
        Your account does not have permission to access
        the LuxeLane administration portal.
      </p>

      <Link to="/">
        Return to storefront
      </Link>
    </main>
  );
}
