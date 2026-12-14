
# LuxeLane Boutique — Deployment Guide

## Deployment Overview

The demonstration deployment uses free hosting services.

| Component | Hosting |
|---|---|
| React frontend | Cloudflare Pages |
| Django backend | Render |
| PostgreSQL | Neon |
| Static assets | WhiteNoise |
| Application server | Waitress |

## Frontend Deployment

1. Connect the GitHub repository to Cloudflare Pages.
2. Select the frontend directory.
3. Configure the Vite build command.
4. Set the output directory to `dist`.
5. Configure the required frontend environment variables.
6. Deploy the application.

Build command:

```bash
npm run build
```

Output directory:

```text
dist
```

## Backend Deployment

1. Connect the GitHub repository to Render.
2. Set the backend directory as the service root.
3. Configure the build command.
4. Configure environment variables.
5. Use Waitress as the WSGI server.
6. Deploy the backend.

Build command:

```bash
bash build.sh
```

Start command:

```bash
waitress-serve --listen="*:$PORT" --threads=4 config.wsgi:application
```

## Database

Create a PostgreSQL project on Neon.

Copy the connection string into the backend environment variables.

Do not publish the connection string.

## CORS and CSRF

Configure the backend to trust the actual deployed frontend origin.

Use HTTPS origins and the correct backend hostname.

## Payment Configuration

Paystack should remain in test mode for the portfolio demonstration.

Never expose the secret key in frontend code.

## Deployment Verification

After deployment, check:

- Frontend homepage.
- Backend health endpoint.
- Product catalogue.
- Authentication.
- Cart functionality.
- Checkout.
- Test payment verification.
- Order history.
- Administrative dashboard.
- Product images.
- Browser console.
- Backend logs.

## Free-Tier Limitations

Free hosting services may have usage restrictions, temporary service interruptions, sleeping services or storage limitations.

This configuration is suitable for a portfolio demonstration, not a guarantee of production-grade availability.

Do not store important user-uploaded media on an ephemeral backend filesystem.
