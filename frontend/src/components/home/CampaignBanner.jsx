import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";

function CampaignBanner({
  eyebrow,
  title,
  description,
  link,
  label,
  image,
}) {
  return (
    <article className="campaign-banner">
      {image ? (
        <img
          src={image}
          alt=""
          className="campaign-banner__image"
          onError={(event) => event.currentTarget.remove()}
        />
      ) : null}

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