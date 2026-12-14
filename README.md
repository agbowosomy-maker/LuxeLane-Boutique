
# LuxeLane Boutique

A modern fashion and beauty e-commerce platform built to deliver a seamless online shopping experience.

LuxeLane Boutique brings fashion, beauty, product discovery, shopping cart management, secure checkout, order tracking and customer account management together in one platform.

## Project Overview

LuxeLane Boutique is a full-stack e-commerce application designed around a modern fashion and beauty retail experience.

The platform provides customers with the ability to discover products, explore brands and categories, manage their shopping bags, apply promotions, complete checkout, track orders and manage their accounts.

It also includes an administrative system for managing products, inventory, orders, customers and business analytics.

## Key Features

### Customer Experience
- Responsive homepage and product discovery.
- Product catalogue with search, filtering and sorting.
- Product detail pages.
- Product variants and selection.
- Shopping cart management.
- Wishlist functionality.
- Promotional codes and loyalty features.
- Checkout and delivery selection.
- Paystack payment integration in test mode.
- Customer registration and authentication.
- Order history and order tracking.
- Order receipts.
- Product reviews.
- Return requests.
- Back-in-stock alerts.
- Consultation requests.
- Editorial content.

### Administration
- Administrative dashboard.
- Sales and business analytics.
- Product management.
- Inventory management.
- Order fulfilment.
- Refund management.
- Customer and review management.
- Consultation management.
- Editorial content management.

### Technical Features
- REST API architecture.
- JWT authentication.
- PostgreSQL database.
- Backend payment verification.
- Transaction-safe inventory operations.
- API throttling.
- Static asset optimisation.
- SEO metadata and structured data.
- Analytics integration.
- Error monitoring.
- Automated tests and continuous integration.

## Technology Stack

### Frontend
- React
- JavaScript (ES6+)
- HTML5
- CSS3
- React Router
- Axios
- React Helmet Async
- Lucide React
- Recharts
- Vite

### Backend
- Python
- Django
- Django REST Framework
- SimpleJWT
- Waitress
- WhiteNoise

### Database
- PostgreSQL

### Integrations
- Paystack
- Cloudinary (where configured)
- Resend or another configured email provider
- Google Analytics 4
- Meta Pixel
- Sentry
- WhatsApp Click-to-Chat

### Testing
- Django testing framework
- Vitest
- React Testing Library
- Playwright
- Coverage reporting

## Design System

LuxeLane Boutique uses a consistent visual identity.

| Element | Colour |
|---|---|
| Warm Alabaster | #FAF8F5 |
| Crisp Ivory | #FFFFFF |
| Soft Sand | #F1ECE6 |
| Deep Espresso Charcoal | #181512 |
| Warm Taupe Gray | #6E655F |
| Burnished Champagne Gold | #B8864B |
| Terracotta Rose | #A8383B |
| Subtle Linen | #E5DFD7 |
| Sage Emerald | #2E6F40 |

Typography:
- Playfair Display: editorial headings and brand presentation.
- Inter: body text, navigation, product names, prices and buttons.

## Project Structure

```text
LuxeLane-Boutique/
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── context/
│       ├── hooks/
│       ├── pages/
│       ├── services/
│       ├── styles/
│       ├── utils/
│       └── App.jsx
│
├── backend/
│   ├── config/
│   ├── core/
│   ├── accounts/
│   ├── catalog/
│   ├── cart/
│   ├── orders/
│   ├── payments/
│   ├── inventory/
│   ├── reviews/
│   ├── returns/
│   ├── loyalty/
│   ├── consultations/
│   ├── analytics/
│   └── admin_dashboard/
│
├── docs/
├── .github/
└── README.md
```

The structure above describes the main project areas. Check the repository for the exact current folder and file names.

## Getting Started

### Prerequisites

Install:

- Python 3.11 or a compatible version used by the project.
- Node.js and npm.
- PostgreSQL.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/agbowosomy-maker/LuxeLane-Boutique
cd LuxeLane-Boutique
```

### 2. Backend setup

```bash
cd backend

python -m venv venv
```

Activate the environment.

Windows:

```powershell
venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your local environment file using the project's environment variable documentation.

Run migrations:

```bash
python manage.py migrate
```

Create an administrator:

```bash
python manage.py createsuperuser
```

Start Django:

```bash
python manage.py runserver
```

### 3. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL displayed by Vite in your browser.

## Environment Variables

The application uses environment variables for configuration and sensitive credentials.

Never commit `.env` files, payment secrets, database credentials, API keys or private tokens.

See:

- [Environment Configuration](docs/ENVIRONMENT.md)

## API Documentation

The backend exposes REST API endpoints for authentication, products, carts, orders, payments, inventory and administration.

See:

- [API Reference](docs/API.md)

## Architecture

See:

- [System Architecture](docs/ARCHITECTURE.md)
- [Database Overview](docs/DATABASE.md)

## Testing

Backend:

```bash
cd backend
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Frontend:

```bash
cd frontend
npm run lint
npm run test:run
npm run test:coverage
npm run build
```

Run the Playwright tests using the scripts configured in the frontend package.json.

## Deployment

The project uses a zero-cost deployment configuration for demonstration and portfolio purposes:

- Cloudflare Pages for the frontend.
- Render for the Django backend using Waitress.
- Neon for PostgreSQL.

Free-tier availability and limitations apply.

See:

- [Deployment Guide](docs/DEPLOYMENT.md)

## Security Considerations

- Sensitive credentials are stored in environment variables.
- Authentication is handled using JWT.
- Administrative endpoints require appropriate permissions.
- Payment verification takes place on the backend.
- Payment webhooks are validated.
- Order totals are calculated by the backend.
- Inventory updates are protected against duplicate fulfilment.
- API requests are subject to configured throttling.

Paystack test mode is used for demonstration. Do not use the deployed demonstration environment to collect real customer payments.

## Project Documentation

| Document | Description |
|---|---|
| Architecture | Application architecture |
| API | REST API reference |
| Database | Database structure |
| Deployment | Hosting and deployment |
| Environment | Environment variables |
| Screenshots | Application screenshots |
| Portfolio Case Study | Project presentation |
| Final Test Report | Final quality assurance report |

## Project Status

The project has progressed through its six-week development roadmap.

The final documentation, presentation and verification activities are covered in Week 6, Phase 30.

## Author

SOMTOCHUKWU AGBOWO

Advanced Diploma in Software Engineering (ADSE)

GitHub: (https://github.com/agbowosomy-maker)