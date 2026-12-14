
# LuxeLane Boutique — System Architecture

## 1. Overview

LuxeLane Boutique follows a full-stack client-server architecture.

The React frontend communicates with a Django REST Framework backend through HTTP requests.

The backend handles authentication, business logic, data validation, order processing, inventory management and payment verification.

PostgreSQL stores application data.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Customer / Administrator] --> B[React Frontend]

    B --> C[Axios API Client]
    C --> D[Django REST Framework API]

    D --> E[Authentication and Permissions]
    D --> F[Business Logic]
    D --> G[PostgreSQL Database]

    F --> H[Product Catalogue]
    F --> I[Shopping Cart]
    F --> J[Orders and Inventory]
    F --> K[Payments]
    F --> L[Reviews and Loyalty]
    F --> M[Administration]

    K --> N[Paystack]
    F --> O[Email Provider]
    F --> P[Cloudinary, if configured]

    B --> Q[Google Analytics / Meta Pixel]
    D --> R[Sentry Monitoring]
```

## 3. Frontend Responsibilities

The React application handles:

- User interface rendering.
- Navigation and routing.
- Product discovery.
- Shopping cart interactions.
- Form validation and feedback.
- Customer account interfaces.
- Checkout presentation.
- Administrative interfaces.
- Analytics event collection.

The frontend does not independently determine trusted order totals or payment status.

## 4. Backend Responsibilities

Django and Django REST Framework handle:

- API endpoints.
- Authentication and authorisation.
- Product and category data.
- Cart persistence.
- Coupon validation.
- Checkout and order creation.
- Payment initialisation and verification.
- Inventory updates.
- Order fulfilment.
- Customer reviews.
- Administrative operations.
- Email notifications.

## 5. Database

PostgreSQL stores persistent application records.

The main application areas include:

- Accounts
- Catalogue
- Cart
- Orders
- Payments
- Inventory
- Reviews
- Returns
- Loyalty
- Consultations
- Analytics

## 6. Payment Flow

1. Customer submits checkout details.
2. Backend validates the cart and calculates the order total.
3. Backend creates the order and payment record.
4. Backend initialises the Paystack transaction.
5. Customer completes the test payment.
6. Backend verifies the transaction.
7. The webhook signature is validated.
8. Payment and order records are updated.
9. Inventory is adjusted once after successful verification.

The frontend redirect alone must never mark an order as paid.

## 7. Deployment Architecture

- Frontend: Cloudflare Pages.
- Backend: Render using Waitress.
- Database: Neon PostgreSQL.

The deployment is intended for portfolio demonstration and testing.
