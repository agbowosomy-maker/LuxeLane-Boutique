
# LuxeLane Boutique

A full-stack fashion and beauty e-commerce platform built with React, Django REST Framework and PostgreSQL.

LuxeLane Boutique brings product discovery, shopping bag management, customer accounts, checkout, payment verification and store administration into one application.

## Overview

LuxeLane Boutique is a fashion and beauty retail application developed as a practical software engineering project.

The customer-facing experience supports browsing products, viewing product details and variants, managing a shopping bag, registering and signing in, checking out and viewing order information.

The administrative side provides tools for managing store operations, including products, inventory, orders and other supported business areas.

The application separates frontend presentation from backend business logic through a REST API.

## Features

### Customer experience
- Responsive storefront and product discovery.
- Product catalogue, categories and product details.
- Product variants and selection.
- Shopping bag management.
- Guest and authenticated shopping experiences.
- Customer registration and authentication.
- Cart recovery functionality.
- Checkout and delivery information.
- Paystack payment initialisation and backend verification.
- Order history and customer account features.
- Additional shopping and customer features implemented in the application.

### Store administration
- Administrative dashboard.
- Product and catalogue management.
- Inventory management.
- Order management and fulfilment.
- Additional administrative tools available in the application.

### Engineering
- React single-page application.
- Django REST Framework API.
- JWT-based authentication.
- Relational database support.
- Backend validation of important business operations.
- Payment verification and webhook handling.
- Automated backend and frontend tests.
- Playwright browser testing.
- Static asset handling with WhiteNoise.
- Environment-based configuration.

## Technology stack

| Area | Technologies |
|---|---|
| Frontend | React, JavaScript, Vite |
| Routing | React Router |
| API communication | Axios |
| UI utilities | Lucide React, Recharts |
| Backend | Python, Django, Django REST Framework |
| Authentication | Simple JWT |
| Database | SQLite for local development; PostgreSQL when `DATABASE_URL` is configured |
| Application server | Waitress |
| Static files | WhiteNoise |
| Payments | Paystack |
| Testing | Django tests, Vitest, React Testing Library, Playwright |

Optional integrations such as Cloudinary, analytics and monitoring depend on environment configuration. They should not be assumed to be active in every deployment.

## Design system

LuxeLane uses a warm, editorial visual identity.

| Token | Colour |
|---|---|
| Warm Alabaster | `#FAF8F5` |
| Crisp Ivory | `#FFFFFF` |
| Soft Sand | `#F1ECE6` |
| Deep Espresso Charcoal | `#181512` |
| Warm Taupe Gray | `#6E655F` |
| Burnished Champagne Gold | `#B8864B` |
| Terracotta Rose | `#A8383B` |
| Subtle Linen | `#E5DFD7` |
| Sage Emerald | `#2E6F40` |

**Typography**
- Playfair Display — editorial headings, brand presentation and section titles.
- Inter — body text, navigation, product names, prices and buttons.

## Project structure

```text
LuxeLane Boutique/
├── backend/
│   ├── config/
│   ├── apps/
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── styles/
│   │   └── utils/
│   ├── e2e/
│   ├── package.json
│   └── vite.config.js
├── docs/
│   ├── screenshots/
│   ├── API.md
│   ├── ARCHITECTURE.md
│   ├── DATABASE.md
│   ├── DEPLOYMENT.md
│   ├── ENGINEERING-CHALLENGES.md
│   ├── ENVIRONMENT.md
│   ├── FINAL-TEST-REPORT.md
│   ├── PORTFOLIO-CASE-STUDY.md
│   └── SCREENSHOTS.md
└── README.md
```

The structure is a high-level guide. The repository itself is the source of truth for exact application modules and files.

## Getting started

### Requirements

- Python version compatible with the backend dependencies.
- Node.js version compatible with the frontend dependencies.
- Git.
- PostgreSQL for a PostgreSQL-backed environment.

### 1. Clone the repository

```bash
git clone https://github.com/agbowosomy-maker/LuxeLane-Boutique.git
cd "LuxeLane Boutique"
```

### 2. Configure the backend

```bash
cd backend
python -m venv .venv
```

Activate the environment.

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a local `.env` file using the variable reference in `docs/ENVIRONMENT.md`. Do not copy private credentials into the repository.

Run database migrations:

```bash
python manage.py migrate
```

Create an administrator account if required:

```bash
python manage.py createsuperuser
```

Start the local development server:

```bash
python manage.py runserver
```

The backend will normally be available at `http://127.0.0.1:8000/`.

### 3. Configure the frontend

Open a second terminal:

```bash
cd frontend
npm install
```

Create the local frontend environment file using `frontend/.env.example` and configure the API base URL.

Start Vite:

```bash
npm run dev
```

Open the local URL printed by Vite.

## Testing

### Backend

From the `backend` directory:

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

If the project test settings are required:

```bash
python manage.py test --settings=config.settings_test
```

### Frontend

From the `frontend` directory:

```bash
npm run lint
npm run test:run
npm run test:coverage
npm run build
```

### Browser tests

```bash
npx playwright install
npm run e2e
```

The Playwright configuration defines the browser projects and test execution settings. Run the suite against the correctly configured local application.

See `docs/TESTING.md` for additional testing guidance if present in the repository.

## Payment safety

Paystack integration must be demonstrated using test-mode credentials.

The backend is responsible for verifying payment status. A frontend redirect or callback alone must never be treated as proof of successful payment.

Never publish a Paystack secret key or use the portfolio demonstration to collect real customer payments.

## Deployment

The project is designed around a no-paid-service deployment approach where free tiers are available:

- Frontend: Cloudflare Pages.
- Backend: Render, served with Waitress.
- PostgreSQL: Neon, when configured.

Free-tier availability, storage behaviour, service sleep policies and usage limits can change. Check the provider's current terms before deployment.

See `docs/DEPLOYMENT.md`.

## Documentation

| Document | Description |
|---|---|
| [Architecture](docs/ARCHITECTURE.md) | Frontend, backend and integration overview |
| [Database](docs/DATABASE.md) | Data domains and conceptual relationships |
| [API](docs/API.md) | API reference |
| [Environment](docs/ENVIRONMENT.md) | Configuration variables and secret handling |
| [Deployment](docs/DEPLOYMENT.md) | Deployment setup |
| [Testing](docs/TESTING.md) | Test strategy and commands |
| [Screenshots](docs/SCREENSHOTS.md) | Visual application evidence |
| [Engineering Challenges](docs/ENGINEERING-CHALLENGES.md) | Key implementation challenges and solutions |
| [Portfolio Case Study](docs/PORTFOLIO-CASE-STUDY.md) | Project story and outcomes |
| [Final Test Report](docs/FINAL-TEST-REPORT.md) | Verification results |

## Project status

LuxeLane Boutique has progressed through its development roadmap, including critical fixes, deployment and security work, frontend completion, final verification and portfolio presentation.

The final test report should be consulted for the actual verification results. Features should only be described as passed or production-ready when supported by completed tests and deployment evidence.

## Author

**Somtochukwu Agbowo**

Advanced Diploma in Software Engineering (ADSE)

- GitHub: https://github.com/agbowosomy-maker

## Disclaimer

This is a portfolio and demonstration project. Payment processing should remain in test mode unless a separate production-readiness review and all required business, security and operational arrangements have been completed.
