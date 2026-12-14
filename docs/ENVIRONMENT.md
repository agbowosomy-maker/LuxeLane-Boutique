
# LuxeLane Boutique — Environment Configuration

## General Rules

- Store private credentials in local `.env` files or hosting environment settings.
- Never commit real secrets.
- Never expose backend secrets in React environment variables.
- Use separate development and deployment configurations.
- Rotate any credential that has accidentally been exposed.

## Backend Variables

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key |
| `DJANGO_DEBUG` | Debug mode |
| `DJANGO_ALLOWED_HOSTS` | Allowed backend hostnames |
| `DATABASE_URL` | PostgreSQL connection |
| `CORS_ALLOWED_ORIGINS` | Allowed frontend origins |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Trusted HTTPS origins |
| `FRONTEND_URL` | Frontend base URL |
| `PAYSTACK_SECRET_KEY` | Private Paystack key |
| `PAYSTACK_PUBLIC_KEY` | Paystack public key |
| `PAYSTACK_WEBHOOK_SECRET` | Webhook verification secret |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary account name, if configured |
| `CLOUDINARY_API_KEY` | Cloudinary API key, if configured |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret, if configured |
| `SENTRY_DSN` | Error monitoring, if configured |

## Frontend Variables

Vite exposes variables prefixed with `VITE_` to browser code.

| Variable | Purpose |
|---|---|
| `VITE_API_BASE_URL` | Backend API base URL |
| `VITE_SITE_NAME` | Website name |
| `VITE_SITE_URL` | Frontend URL |

Other analytics variables should be documented only if they are actually used in the frontend.

## Security Warning

Never put these values in frontend variables:

- Django secret key.
- Database password.
- Paystack secret key.
- Cloudinary API secret.
- Private email credentials.
- Sentry authentication tokens.

## Local Configuration

Create a local `.env` file using the variables required by the settings and application code.

The exact variable names in this document must match the project's actual configuration.
