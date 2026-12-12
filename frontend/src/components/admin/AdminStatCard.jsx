
import {
  Users,
  Package,
  ShoppingBag,
  Clock3,
  Wallet,
} from "lucide-react";

const icons = {
  customers: Users,
  products: Package,
  orders: ShoppingBag,
  pending: Clock3,
  revenue: Wallet,
};

export default function AdminStatCard({
  type,
  label,
  value,
  description,
}) {
  const Icon = icons[type] || Package;

  return (
    <article className="admin-stat-card">
      <div className="admin-stat-card__top">
        <span>{label}</span>

        <div className="admin-stat-card__icon">
          <Icon size={20} strokeWidth={1.7} />
        </div>
      </div>

      <strong className="admin-stat-card__value">
        {value}
      </strong>

      {description && (
        <p className="admin-stat-card__description">
          {description}
        </p>
      )}
    </article>
  );
}
