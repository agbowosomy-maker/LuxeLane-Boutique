
# LuxeLane Boutique — API Reference

## Base URL

Local:

```text
http://127.0.0.1:8000/api/
```

Deployed:

```text
https://YOUR-RENDER-HOST.onrender.com/api/
```

## Authentication

Authentication uses JSON Web Tokens.

The application uses access and refresh tokens through its configured authentication endpoints.

Check the backend URL configuration for the exact authentication paths.

## Product Catalogue

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/products/` | Retrieve products |
| GET | `/api/categories/` | Retrieve categories |
| GET | `/api/brands/` | Retrieve brands |

The exact catalogue paths should be confirmed against the project's router configuration.

## Shopping Cart

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/cart/` | Retrieve cart |
| POST | `/api/cart/items/` | Add item |
| PATCH | `/api/cart/items/{id}/` | Update item |
| DELETE | `/api/cart/items/{id}/remove/` | Remove item |
| POST | `/api/cart/items/{id}/save/` | Save item |
| POST | `/api/cart/items/{id}/move-to-bag/` | Move saved item to cart |
| POST | `/api/cart/merge/` | Merge guest and account carts |

## Orders

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/orders/checkout/` | Create checkout order |

Other order endpoints depend on the configured order and tracking routers.

## Payments

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/payments/initialise/` | Initialise payment |
| POST | `/api/payments/verify/` | Verify payment |
| POST | `/api/payments/webhook/` | Receive payment webhook |

## Back-in-Stock Alerts

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/catalog/back-in-stock/` | Register an alert |

## Administration

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/admin/overview/` | Dashboard overview |
| GET | `/api/admin/recent-orders/` | Recent orders |
| GET | `/api/admin/health/` | Administrative health information |

Administrative endpoints require the appropriate permissions.

## Health Check

```text
GET /api/health/
```

The endpoint should return a successful response when the backend is healthy.

## API Security

- Validate incoming data.
- Enforce permissions.
- Apply request throttling.
- Keep credentials out of API responses.
- Calculate trusted financial values on the backend.
- Verify payment webhooks.
- Prevent duplicate payment fulfilment.

## Important

This document is a starting reference.

Before publishing it, compare every endpoint with the final Django URL configuration and remove or correct any endpoint that does not exist.
