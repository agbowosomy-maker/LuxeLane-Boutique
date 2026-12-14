
# LuxeLane Boutique — System Architecture

## 1. Architecture overview

LuxeLane Boutique uses a client-server architecture.

The React frontend communicates with the Django REST Framework backend through HTTP API requests. The backend validates incoming requests, applies authentication and permission rules, executes business logic and reads or writes application data.

The configured relational database stores persistent records.

## 2. System context

```mermaid
flowchart TD
    Customer[Customer] --> Frontend[React Frontend]
    Admin[Administrator] --> Frontend

    Frontend --> Router[React Router]
    Router --> APIClient[Axios API Client]
    APIClient --> API[Django REST Framework API]

    API --> Auth[Authentication and Permissions]
    API --> Services[Application Logic]
    Services --> Database[(Configured Database)]

    Services --> Payment[Paystack]
    Services --> Media[Configured Media Storage]
    Services --> Email[Configured Email Provider]

    Frontend --> Analytics[Optional Analytics]
    API --> Monitoring[Optional Error Monitoring]
```

Optional services are only active when their required configuration is present.

## 3. Frontend layer

The frontend is built with React and Vite.

Its responsibilities include:

- Rendering customer and administrative interfaces.
- Managing client-side navigation.
- Displaying catalogue and product information.
- Handling shopping bag interactions.
- Collecting and validating form input.
- Managing authentication-related interface state.
- Communicating with backend API endpoints.
- Displaying loading, success and error states.
- Providing responsive layouts.

The frontend is not the trusted authority for payment status, inventory availability or final order totals.

## 4. Backend layer

The backend uses Django and Django REST Framework.

Its responsibilities include:

- Exposing API endpoints.
- Validating request data.
- Authenticating users.
- Enforcing permissions.
- Managing catalogue and product data.
- Handling shopping cart operations.
- Processing checkout and order creation.
- Initialising and verifying payments.
- Managing inventory-related operations.
- Supporting administrative operations.
- Returning structured API responses.

Business rules that affect persistent data or financial outcomes belong on the backend.

## 5. Authentication and permissions

The application uses JSON Web Token authentication through Simple JWT.

Protected customer and administrative operations must be authorised by the backend. Frontend route protection improves the user experience but does not replace API permission checks.

Sensitive credentials are stored in environment configuration and must not be embedded in frontend source code.

## 6. Payment architecture

The payment flow is designed around backend verification.

```mermaid
sequenceDiagram
    actor Customer
    participant UI as React Frontend
    participant API as Django API
    participant DB as Database
    participant Paystack

    Customer->>UI: Submit checkout
    UI->>API: Send checkout details
    API->>API: Validate cart and calculate total
    API->>DB: Create order/payment records
    API->>Paystack: Initialise transaction
    Paystack-->>API: Return transaction details
    API-->>UI: Return payment authorisation data
    UI->>Paystack: Customer completes test payment
    Paystack-->>UI: Return payment result
    UI->>API: Request payment verification
    API->>Paystack: Verify transaction
    Paystack-->>API: Return verified transaction
    API->>DB: Update payment/order state
    Paystack->>API: Send webhook event
    API->>API: Validate webhook and handle duplicate events
    API->>DB: Apply any outstanding fulfilment once
    API-->>UI: Return verified order status
```

The exact ordering and responsibilities must be checked against the current payment implementation. The important security principle is that a browser redirect is not proof of payment.

## 7. Data layer

The application supports SQLite for local development when no `DATABASE_URL` is supplied and PostgreSQL when a database URL is configured.

In production, the settings require a database URL.

The main data domains include:

- Accounts.
- Product catalogue.
- Shopping cart.
- Orders.
- Payments.
- Inventory.
- Reviews.
- Returns.
- Loyalty and promotions.
- Consultations.
- Administration.

See `DATABASE.md` for the conceptual data overview.

## 8. Static and media files

WhiteNoise is configured for serving collected static files.

Media storage is configurable. Cloudinary-related storage settings are present in the backend configuration, so deployment behaviour depends on the environment and storage configuration.

Do not assume that files stored on an ephemeral hosting filesystem will persist indefinitely.

## 9. Deployment model

The documented demonstration arrangement is:

| Component | Intended service |
|---|---|
| Frontend | Cloudflare Pages |
| Backend | Render |
| WSGI server | Waitress |
| Database | Neon PostgreSQL |
| Static files | WhiteNoise |
| Media | Configured storage backend |

This is a deployment target, not proof that every service is currently live.

## 10. Security boundaries

Important boundaries include:

- Browser code must not contain backend secrets.
- Backend endpoints must enforce permissions.
- The backend must calculate trusted order totals.
- Payment status must be verified with the payment provider.
- Webhook signatures must be validated.
- Duplicate payment events must not cause duplicate fulfilment.
- Environment files and database backups must not be distributed publicly.

## 11. Architecture limitations

This document presents the system at a high level. It does not replace the Django source code, URL configuration, settings or model definitions.

For exact endpoint paths, model relationships and enabled integrations, inspect the current implementation and its environment configuration.