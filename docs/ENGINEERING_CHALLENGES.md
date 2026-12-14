
# LuxeLane Boutique — Engineering Challenges and Solutions

## 1. Overview

LuxeLane Boutique combines several related e-commerce workflows. The main engineering challenge was keeping those workflows consistent across the customer interface, backend API and persistent data.

This document describes the main problems addressed during development and the engineering principles used to approach them.

## 2. Guest and authenticated shopping bags

### Challenge

Customers may add products before creating an account or signing in. Their shopping bag should not become disconnected from their account when they authenticate.

### Approach

The application supports guest and authenticated shopping experiences, with cart recovery and merging functionality forming part of the customer workflow.

The backend should remain responsible for validating product references, quantities and prices when cart data is submitted.

### Engineering considerations

- Preserve valid guest cart contents during authentication.
- Avoid duplicating the same cart item during a merge.
- Revalidate product and variant availability.
- Do not trust client-submitted prices.
- Handle unavailable products gracefully.

## 3. Customer authentication and protected routes

### Challenge

Customer-only pages must not be accessible to unauthenticated visitors, and administrative operations must not rely on frontend-only restrictions.

### Approach

The frontend uses authentication state and protected routes to guide navigation. The backend uses JWT authentication and permission checks to protect API operations.

### Engineering considerations

- Handle expired authentication tokens.
- Avoid displaying protected content while authentication is unresolved.
- Clear invalid authentication state.
- Enforce permissions on the backend.
- Keep customer and administrator access separate.

A protected frontend route is a usability measure, not a replacement for backend authorisation.

## 4. Payment verification

### Challenge

A customer returning from a payment gateway does not, by itself, prove that a payment succeeded.

### Approach

The payment workflow uses backend verification with Paystack. Payment records and order state must be updated based on trusted verification results.

### Engineering considerations

- Keep the Paystack secret key on the backend.
- Validate transaction references.
- Verify payment status with the payment provider.
- Validate webhook signatures.
- Handle repeated webhook events safely.
- Do not fulfil an order based solely on a browser redirect.
- Keep test and live payment configuration separate.

## 5. Duplicate payment events

### Challenge

Payment providers may retry webhook delivery. Processing the same successful event more than once could lead to duplicate fulfilment or repeated inventory changes.

### Approach

The backend payment workflow must recognise already-processed transactions and make fulfilment idempotent.

### Engineering considerations

- Identify transactions using stable provider references.
- Persist payment state.
- Check whether fulfilment has already been applied.
- Use database transactions where multiple related records must change together.
- Test repeated delivery of the same event.

## 6. Inventory and order consistency

### Challenge

Product availability can change while customers are shopping or checking out. Order creation and stock updates must not leave inconsistent records.

### Approach

The backend validates checkout information and owns the trusted order and inventory operations.

### Engineering considerations

- Validate product and variant availability.
- Recalculate order totals on the backend.
- Preserve purchase-time price information.
- Protect related database changes with transactions where appropriate.
- Avoid applying the same fulfilment operation more than once.

## 7. Frontend consistency

### Challenge

A multi-page storefront can become visually inconsistent when each page develops its own spacing, colours, typography and component styles.

### Approach

LuxeLane uses a shared visual direction with a defined colour palette and typography system.

### Design principles

- Warm Alabaster for the primary background.
- Crisp Ivory for cards and surfaces.
- Soft Sand for secondary surfaces.
- Deep Espresso Charcoal for primary text and actions.
- Burnished Champagne Gold for restrained accents.
- Playfair Display for editorial headings.
- Inter for interface and product text.

Component-specific styles are organised in the frontend styles directory.

## 8. Automated testing

### Challenge

A change to authentication, cart behaviour or checkout can affect other parts of the application.

### Approach

The project uses multiple testing layers:

- Django tests for backend behaviour.
- Vitest and React Testing Library for frontend behaviour.
- Playwright for browser-level workflows.
- ESLint for static frontend checks.
- Vite builds to verify production compilation.

### Engineering considerations

- Test both successful and unsuccessful outcomes.
- Cover protected and public routes.
- Verify important cart and checkout behaviour.
- Test mobile and desktop browser projects.
- Keep test credentials and payment transactions separate from real customer data.

## 9. Deployment without paid services

### Challenge

The project needed a deployment approach that did not depend on purchasing hosting or paid integrations.

### Approach

The deployment documentation uses free-tier services where available and configures the Django backend to run with Waitress.

### Engineering considerations

- Keep local and hosted configuration separate.
- Use environment variables for secrets.
- Configure the database through `DATABASE_URL`.
- Understand free-tier storage and availability limits.
- Avoid relying on ephemeral storage for important uploaded media.
- Keep payment integration in test mode for demonstration.

## 10. Lessons learned

The project reinforced the importance of:

- Assigning clear responsibilities to frontend and backend layers.
- Treating authentication and permissions as separate concerns.
- Verifying financial operations on the server.
- Designing for duplicate and repeated external events.
- Keeping persistent data consistent.
- Testing complete user workflows.
- Documenting deployment limitations honestly.

## 11. Further improvements

Potential future improvements include:

- Broader automated coverage of complete customer journeys.
- More detailed observability and operational monitoring.
- Additional accessibility testing.
- Performance testing under realistic traffic.
- A formal production-readiness and security review.
- More comprehensive recovery and failure-state testing.

These are improvement opportunities, not claims that the work has already been completed.
