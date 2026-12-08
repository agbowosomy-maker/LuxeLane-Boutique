import { useState } from "react";
import { X } from "lucide-react";
import "../styles/announcement-bar.css";

function AnnouncementBar() {
  const [visible, setVisible] = useState(true);

  if (!visible) return null;

  return (
    <div className="announcement-bar">
      <p>
        Complimentary delivery on qualifying orders.
        <span> Discover more with LuxeLane.</span>
      </p>

      <button
        type="button"
        className="announcement-bar__close"
        aria-label="Dismiss announcement"
        onClick={() => setVisible(false)}
      >
        <X size={15} />
      </button>
    </div>
  );
}

export default AnnouncementBar;
