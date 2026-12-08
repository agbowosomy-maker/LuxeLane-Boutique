import "../../styles/skeleton-card.css";

function SkeletonCard() {
  return (
    <div className="skeleton-card" aria-hidden="true">
      <div className="skeleton skeleton-card__image" />

      <div className="skeleton-card__details">
        <div className="skeleton skeleton-card__brand" />
        <div className="skeleton skeleton-card__name" />
        <div className="skeleton skeleton-card__price" />
      </div>
    </div>
  );
}

export default SkeletonCard;