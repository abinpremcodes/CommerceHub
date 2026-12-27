# CommerceHub – E-commerce Management Platform

## Project Overview

CommerceHub is a backend e-commerce management platform developed using Python, Django and Django REST Framework.

It provides REST APIs for user authentication, product and category management, inventory tracking, shopping cart operations, coupon management, order processing, simulated payments and dashboard reporting.

The application uses PostgreSQL as its database and Docker Compose for containerization.

## Technologies Used

- Python 3.13
- Django 6.1
- Django REST Framework
- PostgreSQL
- JWT Authentication
- Docker and Docker Compose
- Gunicorn
- drf-spectacular (Swagger/OpenAPI)
- django-filter

## Main Features

### Authentication and Authorization
- Customer registration and JWT login.
- Access token and refresh token support.
- Logout with refresh-token blacklisting.
- Role-based permissions for Super Admin, Admin and Customer.

### Product and Category Management
- Product and category APIs.
- Product SKU validation.
- Product activation and deactivation.
- Product search, filtering, ordering and pagination.
- Product image upload support.

### Inventory Management
- Stock quantity and reserved quantity tracking.
- Available stock calculation.
- Stock adjustments.
- Stock movement history.
- Prevention of stock adjustments beyond available quantity.

### Cart and Coupons
- Add, update and remove cart items.
- Server-side price calculations.
- Coupon validation and discount calculation.

### Order Management
- Checkout and order creation.
- Order item and price snapshots.
- Inventory reservation during checkout.
- Idempotency support for duplicate checkout requests.
- Order status history and cancellation handling.

### Payment Processing
- Simulated payment initiation.
- Successful and failed payment handling.
- Idempotent payment callback processing.
- Inventory updates after payment processing.

### Dashboard and Reports
- Order and revenue statistics.
- Low-stock product information.
- Recent orders.
- Daily and monthly sales reports.
- Best-selling products and categories.
- CSV sales report export.

## Project Structure

```text
CommerceHub/
│
├── accounts/
├── catalog/
├── inventory/
├── cart/
├── orders/
├── payments/
├── dashboard/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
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

### 1. Clone the Repository

```bash
git clone https://github.com/abinpremcodes/CommerceHub.git
cd CommerceHub
```

### 2. Configure Environment Variables

Copy the example environment file.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Update the `.env` file with your own secret key and database credentials.

### 3. Start Using Docker Compose

```bash
docker compose up --build -d
```

Docker Compose starts PostgreSQL and the Django application. Database migrations are applied automatically when the application starts.

### 4. Create an Admin Account

```bash
docker compose exec web python manage.py createsuperuser
```

Follow the prompts to create your administrator account.

### 5. Access the Application

| Service | URL |
|---|---|
| Swagger API Documentation | http://localhost:8000/api/docs/ |
| OpenAPI Schema | http://localhost:8000/api/schema/ |
| Django Admin | http://localhost:8000/admin/ |

## API Endpoints

| Module | Endpoint | Method |
|---|---|---|
| Registration | `/api/auth/register/` | POST |
| Login | `/api/auth/login/` | POST |
| Token Refresh | `/api/auth/token/refresh/` | POST |
| Logout | `/api/auth/logout/` | POST |
| Products | `/api/products/` | GET, POST |
| Product Details | `/api/products/<id>/` | GET, PUT, PATCH |
| Categories | `/api/categories/` | GET, POST |
| Inventory | `/api/inventory/` | GET |
| Stock Adjustment | `/api/inventory/<id>/adjust/` | POST |
| Stock Movements | `/api/inventory/movements/` | GET |
| Cart | `/api/cart/` | GET, POST |
| Cart Item | `/api/cart/items/<id>/` | PATCH, DELETE |
| Apply Coupon | `/api/cart/apply-coupon/` | POST |
| Checkout | `/api/checkout/` | POST |
| Customer Orders | `/api/orders/` | GET |
| Order Details | `/api/orders/<id>/` | GET |
| Update Order Status | `/api/admin/orders/<id>/status/` | POST |
| Initiate Payment | `/api/payments/initiate/` | POST |
| Payment Callback | `/api/payments/callback/` | POST |
| Payment History | `/api/payments/history/` | GET |

Dashboard endpoints:

- `/api/dashboard/overview/`
- `/api/dashboard/low-stock/`
- `/api/dashboard/recent-orders/`
- `/api/dashboard/sales-report/`
- `/api/dashboard/best-selling/`
- `/api/dashboard/sales-report/csv/`

Refer to Swagger UI for request formats, authentication requirements and response examples.

## Authentication

CommerceHub uses JWT authentication.

1. Register a customer using the registration endpoint.
2. Log in to obtain access and refresh tokens.
3. Use the access token in Swagger's Authorize option.
4. Use the token refresh endpoint when the access token expires.
5. Use the logout endpoint to blacklist the refresh token.

Protected endpoints require authentication and appropriate permissions.

## Running Automated Tests

Run the test suite inside the Docker application container:

```bash
docker compose exec web python manage.py test
```

The project includes automated tests for registration permissions, product validation, inventory adjustments, checkout, duplicate checkout handling, payment processing and dashboard permissions.

## Docker Commands

Start the application:

```bash
docker compose up -d
```

Rebuild and start:

```bash
docker compose up --build -d
```

View container status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs web
```

Stop containers:

```bash
docker compose down
```

The PostgreSQL database uses a named Docker volume to preserve database data when containers are stopped.

## Important Design Decisions

- **JWT Authentication:** Used for stateless API authentication.
- **Role-Based Permissions:** Restricts administrative operations to authorized users.
- **Database Transactions:** Used in critical checkout, inventory and payment operations.
- **Inventory Reservations:** Separates reserved stock from available stock.
- **Idempotency:** Helps prevent duplicate checkout and repeated payment callback processing.
- **Order Snapshots:** Preserves product details and prices at the time an order is created.
- **PostgreSQL:** Provides relational data storage and transaction support.

## Limitations

- Payment processing uses a simulated payment flow rather than a real payment gateway.
- The payment callback is authenticated for the simulated workflow; production gateway integration would require provider signature verification and webhook security.
- Automated tests cover important business scenarios, but do not constitute exhaustive concurrency testing.
- Production deployment and real payment gateway integration require additional configuration.

## Author

**Abin Prem**

GitHub: https://github.com/abinpremcodes

Repository: https://github.com/abinpremcodes/CommerceHub