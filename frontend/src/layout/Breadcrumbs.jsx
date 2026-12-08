import { Link } from "react-router-dom";
import { ChevronRight } from "lucide-react";
import "../styles/breadcrumbs.css";

function Breadcrumbs({ items = [] }) {
  const breadcrumbs = [
    { label: "Home", path: "/" },
    ...items,
  ];

  return (
    <nav className="breadcrumbs" aria-label="Breadcrumb">
      <ol>
        {breadcrumbs.map((item, index) => {
          const isLast = index === breadcrumbs.length - 1;

          return (
            <li key={`${item.label}-${index}`}>
              {isLast ? (
                <span aria-current="page">{item.label}</span>
              ) : (
                <>
                  <Link to={item.path || "/shop"}>
                    {item.label}
                  </Link>
                  <ChevronRight size={13} />
                </>
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
}

export default Breadcrumbs;
