import { Helmet } from "react-helmet-async";

const SITE_NAME =
  import.meta.env.VITE_SITE_NAME || "LuxeLane Boutique";

const SITE_URL =
  import.meta.env.VITE_SITE_URL || "http://localhost:5173";

const DEFAULT_DESCRIPTION =
  "Discover fashion, beauty and lifestyle essentials at LuxeLane Boutique.";

function SEO({
  title,
  description = DEFAULT_DESCRIPTION,
  image = "/images/luxelane-social-preview.jpg",
  path = "/",
  noIndex = false,
  type = "website",
}) {
  const pageTitle = title
    ? `${title} | ${SITE_NAME}`
    : `${SITE_NAME} | Fashion & Beauty`;

  const canonicalUrl = new URL(path, SITE_URL).toString();

  const imageUrl = image.startsWith("http")
    ? image
    : new URL(image, SITE_URL).toString();

  return (
    <Helmet>
      <title>{pageTitle}</title>

      <meta
        name="description"
        content={description}
      />

      <link
        rel="canonical"
        href={canonicalUrl}
      />

      <meta
        name="robots"
        content={
          noIndex
            ? "noindex, nofollow"
            : "index, follow"
        }
      />

      {/* Open Graph */}
      <meta property="og:type" content={type} />
      <meta property="og:site_name" content={SITE_NAME} />
      <meta property="og:title" content={pageTitle} />
      <meta
        property="og:description"
        content={description}
      />
      <meta property="og:url" content={canonicalUrl} />
      <meta property="og:image" content={imageUrl} />

      {/* Twitter / social sharing */}
      <meta
        name="twitter:card"
        content="summary_large_image"
      />
      <meta name="twitter:title" content={pageTitle} />
      <meta
        name="twitter:description"
        content={description}
      />
      <meta name="twitter:image" content={imageUrl} />
    </Helmet>
  );
}

export default SEO;