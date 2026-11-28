# Inventory & Warehouse Management API

A production-deployed backend REST API for managing warehouse operations, inventory, suppliers, and purchase orders.

Built with **Django REST Framework, PostgreSQL, Docker, Nginx, and Gunicorn**, featuring JWT authentication, Role-Based Access Control (RBAC), automated testing, and GitHub Actions CI/CD with AWS EC2 deployment.

## Features

### Authentication & Authorization
- User registration and login
- JWT access and refresh tokens
- Token refresh endpoint
- User profile retrieval and updates
- Role-Based Access Control (RBAC)
- Protected API endpoints
- Default `VIEWER` role for newly registered users
- Users cannot assign themselves elevated roles through registration or profile updates

### User Roles

| Role | Permissions |
|---|---|
| ADMIN | Full access to implemented warehouse and inventory operations |
| MANAGER | Manage warehouses, suppliers, products, and purchase orders; perform stock operations |
| STAFF | View resources, perform stock operations, and receive purchase order items |
| VIEWER | Read-only access to protected resources |

### Warehouse Management
- Create, retrieve, update, and delete warehouses
- Manage warehouse information
- Assign ADMIN or MANAGER users as warehouse managers
- Role-based access restrictions

### Inventory Management
- Product management
- Warehouse stock tracking
- Stock-in operations
- Stock-out operations
- Stock adjustments
- Inventory movement history
- Stock-related filtering and pagination
- Database transactions for stock operations
- Stock quantity validation

### Supplier Management
- Supplier registration and management
- Supplier contact information
- Supplier-related product associations
- Role-based access restrictions

### Purchase Order Management
- Create and manage purchase orders
- Add products to purchase orders
- Submit purchase orders
- Cancel purchase orders
- Receive purchase order items
- Track partially and fully received orders
- Automatically update inventory when purchase order items are received
- Automatically create stock movement records
- Transaction-based receiving operations

### Additional Features
- RESTful API architecture
- PostgreSQL database
- Dockerized application
- Nginx reverse proxy
- Gunicorn application server
- Static file collection
- Health check endpoint
- Automated testing with pytest
- GitHub Actions CI/CD
- AWS EC2 deployment using a self-hosted runner

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| Backend | Django 5.2, Django REST Framework |
| Database | PostgreSQL 16 |
| Authentication | JWT, Simple JWT |
| Filtering | Django Filter |
| Testing | pytest, pytest-django |
| Application Server | Gunicorn |
| Containerization | Docker, Docker Compose |
| Reverse Proxy | Nginx |
| Static Files | WhiteNoise / Nginx configuration |
| CI/CD | GitHub Actions |
| Cloud Deployment | AWS EC2 |
| Version Control | Git, GitHub |

## Project Structure

```text
inventory-warehouse-api/
│
├── accounts/
│   ├── tests/
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
│
├── common/
│   └── permissions/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── inventory/
│   ├── tests/
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
│
├── purchasing/
│   ├── tests/
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
│
├── suppliers/
│   ├── tests/
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
│
├── warehouses/
│   ├── tests/
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
│
├── nginx/
│   └── nginx.conf
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── deploy.yml
│
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── manage.py
├── pytest.ini
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

Install the following:

- Git
- Docker
- Docker Compose

### 1. Clone the Repository

```bash
git clone https://github.com/MKdir75/inventory-warehouse-api.git
cd inventory-warehouse-api
```

### 2. Configure Environment Variables

Create a local `.env` file from the example configuration.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Configure the environment variables:

```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=inventory_db
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=db
DB_PORT=5432

JWT_ACCESS_TOKEN_LIFETIME_MINUTES=30
JWT_REFRESH_TOKEN_LIFETIME_DAYS=7

TIME_ZONE=Asia/Dhaka
```

Generate a secure Django secret key and use your own local database credentials.

Never commit your actual `.env` file or production secrets to GitHub.

### 3. Build and Start Containers

```bash
docker compose up -d --build
```

This starts the configured application services, including Django, PostgreSQL, and Nginx.

### 4. Check Running Containers

```bash
docker compose ps
```

### 5. Check API Health

```bash
curl http://localhost:8080/api/health/
```

Expected response:

```json
{
    "status": "healthy",
    "service": "Inventory & Warehouse Management API"
}
```

The local API is available at:

```text
http://localhost:8080/
```

## API Endpoints

All protected endpoints require JWT authentication unless otherwise specified.

### Authentication

Base URL: `/api/auth/`

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/api/auth/register/` | Register a user | Public |
| POST | `/api/auth/login/` | Obtain JWT tokens | Public |
| POST | `/api/auth/token/refresh/` | Refresh access token | Public |
| GET | `/api/auth/profile/` | Retrieve user profile | Authenticated |
| PUT/PATCH | `/api/auth/profile/` | Update user profile | Authenticated |

### Health Check

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health/` | Check API health |

### Warehouses

Base URL: `/api/warehouses/warehouses/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/warehouses/warehouses/` | List warehouses |
| POST | `/api/warehouses/warehouses/` | Create warehouse |
| GET | `/api/warehouses/warehouses/{id}/` | Retrieve warehouse |
| PUT/PATCH | `/api/warehouses/warehouses/{id}/` | Update warehouse |
| DELETE | `/api/warehouses/warehouses/{id}/` | Delete warehouse |

### Suppliers

Base URL: `/api/suppliers/suppliers/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/suppliers/suppliers/` | List suppliers |
| POST | `/api/suppliers/suppliers/` | Create supplier |
| GET | `/api/suppliers/suppliers/{id}/` | Retrieve supplier |
| PUT/PATCH | `/api/suppliers/suppliers/{id}/` | Update supplier |
| DELETE | `/api/suppliers/suppliers/{id}/` | Delete supplier |

### Inventory

Base URL: `/api/inventory/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/inventory/products/` | List products |
| POST | `/api/inventory/products/` | Create product |
| GET | `/api/inventory/products/{id}/` | Retrieve product |
| PUT/PATCH | `/api/inventory/products/{id}/` | Update product |
| DELETE | `/api/inventory/products/{id}/` | Delete product |
| GET | `/api/inventory/stocks/` | List stock records |
| GET | `/api/inventory/stock-movements/` | List stock movements |
| POST | `/api/inventory/stocks/stock-in/` | Add stock |
| POST | `/api/inventory/stocks/stock-out/` | Remove stock |
| POST | `/api/inventory/stocks/adjust/` | Adjust stock |

### Purchasing

Base URL: `/api/purchasing/purchase-orders/`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/purchasing/purchase-orders/` | List purchase orders |
| POST | `/api/purchasing/purchase-orders/` | Create purchase order |
| GET | `/api/purchasing/purchase-orders/{id}/` | Retrieve purchase order |
| PUT/PATCH | `/api/purchasing/purchase-orders/{id}/` | Update purchase order |
| DELETE | `/api/purchasing/purchase-orders/{id}/` | Delete draft purchase order |
| POST | `/api/purchasing/purchase-orders/{id}/submit/` | Submit purchase order |
| POST | `/api/purchasing/purchase-orders/{id}/receive/` | Receive purchase order items |
| POST | `/api/purchasing/purchase-orders/{id}/cancel/` | Cancel purchase order |

## Role-Based Permission Matrix

The following matrix summarizes the implemented role permissions.

| Resource / Operation | ADMIN | MANAGER | STAFF | VIEWER |
|---|---|---|---|---|
| View warehouses | Yes | Yes | Yes | Yes |
| Manage warehouses | Yes | Yes | No | No |
| View suppliers | Yes | Yes | Yes | Yes |
| Manage suppliers | Yes | Yes | No | No |
| View products | Yes | Yes | Yes | Yes |
| Manage products | Yes | Yes | No | No |
| View stocks | Yes | Yes | Yes | Yes |
| Stock-in / Stock-out / Adjust | Yes | Yes | Yes | No |
| View stock movements | Yes | Yes | Yes | Yes |
| View purchase orders | Yes | Yes | Yes | Yes |
| Create / Update purchase orders | Yes | Yes | No | No |
| Delete draft purchase orders | Yes | Yes | No | No |
| Submit / Cancel purchase orders | Yes | Yes | No | No |
| Receive purchase order items | Yes | Yes | Yes | No |

All these operations require authentication except the public authentication endpoints and health check.

## Authentication

The API uses JSON Web Tokens (JWT) for authentication.

### Authentication Workflow

1. Register a user.
2. Log in to obtain access and refresh tokens.
3. Use the access token for protected API requests.
4. Refresh the access token when it expires.

Example login endpoint:

```http
POST /api/auth/login/
Content-Type: application/json
```

Example authorization header:

```http
Authorization: Bearer <your_access_token>
```

Newly registered users receive the default `VIEWER` role. Elevated roles cannot be assigned through the registration endpoint or user profile update endpoint.

## Running Tests

Run the automated test suite inside the Docker container:

```bash
docker compose exec web pytest -v
```

Run Django system checks:

```bash
docker compose exec web python manage.py check
```

Check for missing migrations:

```bash
docker compose exec web python manage.py makemigrations --check --dry-run
```

### Test Coverage

The project currently includes **43 automated tests**, covering:

- User registration and authentication
- JWT token handling
- User profile access and role protection
- Product management
- Role-based permissions
- Stock operations
- Stock validation
- Supplier operations
- Warehouse operations
- Purchase order workflows

**Latest verified local test result: 43 passed.**

## Docker Services

The Docker Compose configuration includes:

| Service | Purpose |
|---|---|
| `web` | Django application served by Gunicorn |
| `db` | PostgreSQL database |
| `nginx` | Reverse proxy and static file serving |

Docker Compose manages the application services and their configuration.

## CI/CD Pipeline

The project uses GitHub Actions for automated testing and deployment.

### Continuous Integration (CI)

Workflow: `.github/workflows/ci.yml`

Triggered by:
- Push to `main`
- Push to `develop`
- Pull requests targeting `main` or `develop`
- Manual workflow execution

CI pipeline steps:

1. Checkout repository
2. Set up Python 3.12
3. Start PostgreSQL 16 service
4. Install Python dependencies
5. Run Django system checks
6. Check for missing migrations
7. Execute automated tests with pytest

### Continuous Deployment (CD)

Workflow: `.github/workflows/deploy.yml`

Triggered by:
- Push to `main`
- Manual workflow execution

Deployment pipeline:

1. Checkout latest repository code
2. Generate production environment file using GitHub Secrets
3. Verify Docker and Docker Compose
4. Build and start application containers
5. Apply database migrations
6. Collect static files
7. Verify running containers

The application is deployed to AWS EC2 using a self-hosted GitHub Actions runner.

Production configuration uses `DEBUG=False` and environment-based secrets.

## Production Deployment Architecture

The application uses the following deployment architecture:

```text
             Client
                |
                v
             Nginx
                |
                v
          Gunicorn Server
                |
                v
          Django REST API
                |
                v
           PostgreSQL
```

Deployment technologies:

- AWS EC2 – Application hosting
- Docker – Application containerization
- Docker Compose – Service orchestration
- Nginx – Reverse proxy
- Gunicorn – Python application server
- PostgreSQL – Relational database
- GitHub Actions – Automated CI/CD
- Self-hosted runner – EC2 deployment execution

## Security Considerations

- JWT-based authentication
- Role-Based Access Control
- Protected API endpoints
- Server-side permission enforcement
- Password validation
- User role protection
- Environment-based configuration
- Production deployment with `DEBUG=False`
- Production secrets stored in GitHub Secrets
- Database transactions for critical stock operations
- Input validation through serializers

For public production deployments, configure HTTPS/TLS, secure cookie and proxy settings where applicable, and appropriate network access restrictions.

Never expose production credentials, private keys, or secret environment files in the repository.

## Future Improvements

Potential future enhancements include:

- API documentation with Swagger / OpenAPI
- Expanded automated permission and integration tests
- Production monitoring and centralized logging
- HTTPS/TLS configuration
- Automated deployment health checks and rollback strategy
- Performance optimization and caching

## License

This project is currently available for learning and portfolio demonstration. Add a formal license before granting others permission to reuse or distribute the code.
