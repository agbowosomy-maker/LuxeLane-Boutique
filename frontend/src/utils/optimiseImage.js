export function optimiseImage(
  imageUrl,
  {
    width = 800,
    quality = "auto",
    format = "auto",
  } = {}
) {
  if (!imageUrl) return "";

  try {
    const url = new URL(imageUrl);

    // Only transform images served from Cloudinary.
    if (!url.hostname.endsWith("cloudinary.com")) {
      return imageUrl;
    }

    const uploadIndex = url.pathname.indexOf("/upload/");

    if (uploadIndex === -1) {
      return imageUrl;
    }

    const transformation =
      `/f_${format},q_${quality},w_${width},c_limit/`;

    url.pathname =
      url.pathname.slice(0, uploadIndex + 8) +
      transformation +
      url.pathname.slice(uploadIndex + 8);

    return url.toString();

  } catch {
    return imageUrl;
  }
}