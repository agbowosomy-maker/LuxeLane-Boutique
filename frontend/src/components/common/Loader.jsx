import { LoaderCircle } from "lucide-react";
import "../../styles/loader.css";

function Loader({ label = "Loading...", fullPage = false }) {
  return (
    <div
      className={`loader ${fullPage ? "loader--full-page" : ""}`}
      role="status"
      aria-live="polite"
    >
      <LoaderCircle className="loader__icon" size={28} />
      <span>{label}</span>
    </div>
  );
}

export default Loader;