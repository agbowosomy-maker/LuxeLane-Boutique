
# LuxeLane Boutique
## Full-Stack Fashion and Beauty E-Commerce Platform

## Project summary

LuxeLane Boutique is a full-stack fashion and beauty e-commerce application designed around a modern online shopping experience.

The platform brings together product discovery, product variants, shopping bag management, customer authentication, checkout, payment verification and store administration.

The project demonstrates how a customer-facing React application can work with a Django REST Framework backend to support real e-commerce workflows.

## Project objectives

The project was developed to:

- Build a complete shopping experience rather than an isolated storefront.
- Create a consistent visual identity across the application.
- Separate frontend presentation from backend business logic.
- Implement customer authentication and protected account experiences.
- Support product, cart, order and inventory workflows.
- Integrate a payment gateway using a backend verification process.
- Apply automated testing and security practices.
- Prepare the application for a free-tier demonstration deployment.

## My contribution

**Role:** Full-stack application developer.

My work covered the frontend, backend integration, application workflows, testing, deployment configuration and technical documentation.

## Technology

| Layer | Tools |
|---|---|
| Frontend | React, JavaScript, Vite |
| Routing and API | React Router, Axios |
| Backend | Python, Django, Django REST Framework |
| Authentication | Simple JWT |
| Database | SQLite locally; PostgreSQL when configured |
| Application server | Waitress |
| Static files | WhiteNoise |
| Payments | Paystack |
| Testing | Django tests, Vitest, React Testing Library, Playwright |

Optional integrations are dependent on the application's environment configuration.

## Product experience

The customer-facing application includes:

- Homepage and product discovery.
- Product catalogue and product detail pages.
- Product variant selection.
- Shopping bag management.
- Customer registration and login.
- Guest and authenticated cart experiences.
- Cart recovery.
- Checkout and delivery information.
- Payment initialisation and verification.
- Customer account and order-related pages.

The administrative application supports store operations such as product, inventory and order management.

## Design direction

The visual direction uses a warm, editorial luxury-inspired identity.

The palette combines Warm Alabaster, Crisp Ivory, Soft Sand, Deep Espresso Charcoal and Burnished Champagne Gold.

Playfair Display is used for editorial headings, while Inter provides readable typography for navigation, product information, prices and controls.

The aim is to give the storefront a recognisable identity while keeping shopping tasks clear and usable.

## Architecture

The application uses a client-server structure.

The React frontend handles presentation, navigation, user interaction and API communication. Django REST Framework handles validation, authentication, permissions and business operations. Persistent application data is stored in the configured relational database.

The backend remains responsible for trusted operations such as order totals and payment verification.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the system overview.

## Engineering challenges

The project involved several important engineering concerns:

1. Keeping guest and authenticated shopping bag data consistent.
2. Protecting customer-only routes and account data.
3. Verifying payment status on the backend.
4. Preventing duplicate payment fulfilment.
5. Keeping inventory and order records consistent.
6. Maintaining a consistent frontend across customer and administrative pages.
7. Testing workflows across backend, frontend and browser levels.

The decisions and approaches are documented in [ENGINEERING-CHALLENGES.md](ENGINEERING-CHALLENGES.md).

## Testing and quality assurance

The project includes multiple testing layers:

- Django automated tests for backend behaviour.
- Vitest and React Testing Library for frontend behaviour.
- Playwright for browser-level workflows.
- ESLint for frontend code checks.
- Vite production builds.

Actual outcomes, unresolved issues and test dates belong in the [Final Test Report](FINAL-TEST-REPORT.md). This case study does not substitute for that evidence.

## Deployment approach

The project is configured for a no-paid-service demonstration deployment where free tiers are available:

- Cloudflare Pages for the frontend.
- Render for the Django backend using Waitress.
- Neon PostgreSQL when a hosted PostgreSQL database is configured.

Free hosting plans have limitations. The project should be presented as a portfolio demonstration, not as a guarantee of production-grade availability.

## Project evidence

Add genuine screenshots from the running application to `screenshots/`.

Recommended evidence includes:

- Homepage.
- Product catalogue.
- Product details.
- Shopping bag.
- Registration and login.
- Checkout.
- Customer account.
- Administrative dashboard.
- Inventory management.
- Mobile layouts.

See [SCREENSHOTS.md](SCREENSHOTS.md).

## What I learned

Working on LuxeLane strengthened my experience with:

- Full-stack application development.
- React component and page organisation.
- Django REST Framework.
- REST API integration.
- Authentication and permissions.
- Relational data modelling.
- Cart, order and inventory workflows.
- Payment gateway integration.
- Automated testing.
- Deployment configuration.
- Technical writing and project presentation.

## Project links

- **GitHub repository:** https://github.com/agbowosomy-maker/LuxeLane-Boutique
- **Live demonstration:** Add the verified public URL here, if the application is currently deployed.

## Conclusion

LuxeLane Boutique brings together frontend design, backend engineering, database operations, payment integration and automated testing in one e-commerce project.

It represents a practical application of software engineering concepts to a multi-feature retail platform.
