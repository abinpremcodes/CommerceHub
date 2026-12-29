# CommerceHub – E-commerce Management Platform

A full-stack e-commerce management platform built with **Python, Django, Django REST Framework and PostgreSQL**. CommerceHub provides customer shopping functionality, inventory management, order processing, simulated payments, and an administrative dashboard with sales reporting.

## Project Overview

CommerceHub is designed to demonstrate the development of a structured e-commerce application with RESTful APIs, role-based access control, database transactions, inventory reservations and idempotent operations.

The platform includes two main interfaces:

- **Customer Interface:** Browse products, manage shopping carts, apply coupons, checkout, complete simulated payments and view order history.
- **Admin Interface:** Monitor business statistics, manage products and inventory through administrative APIs, and view orders, sales reports and best-selling products through a custom dashboard.

## Key Features

### Customer Features
- Customer registration, login and logout.
- JWT-based authentication.
- Product listing and product details.
- Product search, filtering and sorting.
- Shopping cart management.
- Coupon application and discount calculation.
- Checkout with billing and shipping addresses.
- Simulated payment success and failure.
- Customer order history.

### Admin Features
- Custom administrative dashboard.
- Business overview and statistics.
- Recent order information.
- Low-stock product monitoring.
- Best-selling product and category reports.
- Daily and monthly sales reports.
- CSV sales report export.
- Role-based administrative API access.

### Backend Features
- RESTful API architecture.
- Product and category management.
- Inventory and stock movement tracking.
- Stock reservation during checkout.
- Automatic stock release when an order is cancelled or payment fails.
- Order status history.
- Checkout and payment idempotency.
- Database transactions for critical operations.
- Server-side price and discount calculations.

### Payment Processing
CommerceHub implements a simulated payment workflow.

It supports:
- Payment initiation.
- Successful and failed payment scenarios.
- Payment status tracking.
- Idempotent callback processing.
- Inventory updates based on payment results.

No real payment gateway is connected.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Backend programming |
| Django 6.1 | Web framework |
| Django REST Framework | REST API development |
| PostgreSQL | Relational database |
| HTML5 | Frontend structure |
| CSS3 | Frontend styling |
| JavaScript | Frontend interactions and API integration |
| JWT | Authentication |
| Docker | Containerization |
| Docker Compose | Application and database orchestration |
| Gunicorn | WSGI application server |
| drf-spectacular | Swagger/OpenAPI documentation |
| django-filter | API filtering |

## Project Structure

```text
CommerceHub/
│
├── accounts/       # Authentication and user management
├── catalog/        # Products and categories
├── inventory/      # Stock management and stock movements
├── cart/           # Shopping cart and coupon operations
├── orders/         # Checkout and order management
├── payments/       # Simulated payment processing
├── dashboard/      # Admin reporting APIs
├── storefront/     # Customer and admin frontend pages
│
├── config/         # Django project configuration
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
├── manage.py
└── README.md
```

## Installation and Setup

### Prerequisites

- Python 3.11 or higher
- Docker Desktop
- Git

### 1. Clone the repository

```bash
git clone https://github.com/abinpremcodes/CommerceHub.git
cd CommerceHub
```

### 2. Configure environment variables

Create your local environment file:

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Update the environment variables with your database credentials and Django secret key.

### 3. Start the application

Build and start the containers:

```bash
docker compose up --build -d
```

Docker Compose starts the PostgreSQL database and Django application. Database migrations are applied during application startup.

### 4. Create an administrator account

```bash
docker compose exec web python manage.py createsuperuser
```

Follow the prompts to create your administrator account.

### 5. Access CommerceHub

| Interface | URL |
|---|---|
| Customer Homepage | http://localhost:8000/ |
| Customer Login | http://localhost:8000/login/ |
| Customer Registration | http://localhost:8000/register/ |
| Shopping Cart | http://localhost:8000/cart/ |
| Order History | http://localhost:8000/orders/ |
| Custom Admin Dashboard | http://localhost:8000/admin-dashboard/ |
| Django Administration | http://localhost:8000/admin/ |
| Swagger API Documentation | http://localhost:8000/api/docs/ |
| OpenAPI Schema | http://localhost:8000/api/schema/ |

## REST API Endpoints

### Authentication

| Endpoint | Method |
|---|---|
| `/api/auth/register/` | POST |
| `/api/auth/login/` | POST |
| `/api/auth/token/refresh/` | POST |
| `/api/auth/logout/` | POST |

### Products and Categories

| Endpoint | Method |
|---|---|
| `/api/products/` | GET, POST |
| `/api/products/<id>/` | GET, PUT, PATCH |
| `/api/categories/` | GET, POST |

### Inventory

| Endpoint | Method |
|---|---|
| `/api/inventory/` | GET |
| `/api/inventory/<id>/adjust/` | POST |
| `/api/inventory/movements/` | GET |

### Cart and Checkout

| Endpoint | Method |
|---|---|
| `/api/cart/` | GET, POST |
| `/api/cart/items/<id>/` | PATCH, DELETE |
| `/api/cart/apply-coupon/` | POST |
| `/api/checkout/` | POST |

### Orders

| Endpoint | Method |
|---|---|
| `/api/orders/` | GET |
| `/api/orders/<id>/` | GET |
| `/api/admin/orders/<id>/status/` | POST |

### Payments

| Endpoint | Method |
|---|---|
| `/api/payments/initiate/` | POST |
| `/api/payments/callback/` | POST |
| `/api/payments/history/` | GET |

### Dashboard and Reports

| Endpoint | Method |
|---|---|
| `/api/dashboard/overview/` | GET |
| `/api/dashboard/low-stock/` | GET |
| `/api/dashboard/recent-orders/` | GET |
| `/api/dashboard/sales-report/` | GET |
| `/api/dashboard/best-selling/` | GET |
| `/api/dashboard/sales-report/csv/` | GET |

For request formats, authentication requirements and response details, refer to the Swagger documentation.

## Authentication and Authorization

CommerceHub uses JSON Web Token (JWT) authentication.

The application supports three user roles:

- **Super Admin**
- **Admin**
- **Customer**

Role-based permissions restrict administrative operations and ensure customers can access only their own cart, orders and payment information.

Protected API requests require an appropriate access token.

## Important Technical Implementations

### Inventory Reservation

During checkout, available inventory is reserved instead of immediately reducing the physical stock quantity.

This helps prevent the same available stock from being allocated to multiple orders.

### Database Transactions

Database transactions and row-level locking are used in critical checkout, inventory and payment operations to maintain data consistency.

### Idempotency

Idempotency keys are used to help prevent duplicate checkout operations and repeated payment callback processing.

### Order Snapshots

Order items preserve product names, SKUs, quantities and prices at the time of purchase, even if the original product information changes later.

### Stock Movement Tracking

Inventory operations are recorded, including stock adjustments, reservations, releases and completed stock deductions.

## Running Automated Tests

Run the test suite:

```bash
docker compose exec web python manage.py test
```

The current automated test suite contains 11 tests covering:

- Registration permissions.
- Product validation.
- Inventory adjustments.
- Checkout and inventory reservation.
- Duplicate checkout handling.
- Successful and failed payments.
- Duplicate payment callbacks.
- Dashboard permissions.

## Useful Docker Commands

```bash
# Start containers
docker compose up -d

# Rebuild containers
docker compose up --build -d

# Check container status
docker compose ps

# View application logs
docker compose logs web

# Run database migrations
docker compose exec web python manage.py migrate

# Stop containers
docker compose down
```

The PostgreSQL database uses a named Docker volume to preserve data when containers are stopped.

## Limitations and Future Improvements

- Payment processing currently uses a simulated workflow rather than a real payment gateway.
- Production payment integration would require provider-specific webhook signature verification and additional security.
- Automated tests cover important business scenarios but do not constitute exhaustive concurrency testing.
- Additional production deployment configuration and monitoring would be required for a live commercial environment.

## Author

**Abin Prem**

- GitHub: https://github.com/abinpremcodes
- Project Repository: https://github.com/abinpremcodes/CommerceHub

---

*CommerceHub – E-commerce Management Platform | Python Django REST Framework Project*