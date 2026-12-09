import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";

function CampaignBanner({ image, eyebrow, title, description, link, label }) {
  return (
    <article className="campaign-banner">
      <img
        src={image}
        alt=""
        className="campaign-banner__image"
        onError={(event) => {
          event.currentTarget.style.display = "none";
        }}
      />

      <div className="campaign-banner__content">
        <span className="eyebrow">{eyebrow}</span>
        <h3>{title}</h3>
        <p>{description}</p>

        <Link to={link} className="text-link">
          {label}
          <ArrowUpRight size={16} />
        </Link>
      </div>
    </article>
  );
}

export default CampaignBanner;