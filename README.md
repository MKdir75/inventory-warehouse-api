# Inventory & Warehouse Management API

A backend REST API for managing warehouse operations, inventory levels, suppliers, and purchase orders. Built with Django REST Framework and PostgreSQL, with JWT authentication, role-based access control, Docker, Nginx, and GitHub Actions.

## Features

### Authentication & Authorization
- User registration and login
- JWT access and refresh tokens
- Role-Based Access Control (RBAC)
- Protected API endpoints

### User Roles
- **ADMIN** – Full system access
- **MANAGER** – Manage warehouse operations, suppliers, inventory, and purchasing
- **STAFF** – Perform assigned operational tasks
- **VIEWER** – Read-only access

### Warehouse Management
- Create, update, retrieve, and delete warehouses
- Manage warehouse information
- Role-based access restrictions

### Inventory Management
- Product management
- Warehouse stock tracking
- Stock-in and stock-out operations
- Stock adjustments
- Inventory movement history
- Stock-related filtering and pagination

### Supplier Management
- Supplier registration and management
- Supplier information and contact details
- Supplier-related operations

### Purchase Order Management
- Create and manage purchase orders
- Add products to purchase orders
- Submit and manage purchase order status
- Receive purchase orders
- Update inventory through receiving operations

### Additional Features
- RESTful API architecture
- PostgreSQL database
- Dockerized application
- Nginx reverse proxy
- Static file serving through Nginx
- Automated tests with pytest
- GitHub Actions CI/CD workflows
- Health check endpoint

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| Backend | Django 5.2, Django REST Framework |
| Database | PostgreSQL 16 |
| Authentication | JWT |
| Testing | pytest, pytest-django |
| Application Server | Gunicorn |
| Containerization | Docker, Docker Compose |
| Reverse Proxy | Nginx |
| CI/CD | GitHub Actions |

## Project Structure

```text
inventory-warehouse-api/
│
├── accounts/
├── common/
├── config/
├── inventory/
├── purchasing/
├── suppliers/
├── warehouses/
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

Make sure you have installed:

- Docker
- Docker Compose
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/MKdir75/inventory-warehouse-api.git
cd inventory-warehouse-api
```

### 2. Configure Environment Variables

Create your local `.env` file using the example configuration.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

Update `.env` with your local configuration:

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

Never commit your actual `.env` file or production secrets to GitHub.

### 3. Build and Run with Docker

```bash
docker compose up -d --build
```

This starts the application, PostgreSQL database, and Nginx.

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

The API is available through:

```text
http://localhost:8080/
```

## API Endpoints

| Module | Endpoint |
|---|---|
| Health Check | `/api/health/` |
| Authentication | `/api/auth/` |
| Warehouses | `/api/warehouses/warehouses/` |
| Products & Inventory | `/api/inventory/` |
| Suppliers | `/api/suppliers/suppliers/` |
| Purchase Orders | `/api/purchasing/purchase-orders/` |

The exact operations and permissions depend on the endpoint and authenticated user's role.

## Authentication

The API uses JSON Web Tokens (JWT).

Typical authentication workflow:

1. Register a user.
2. Log in to obtain access and refresh tokens.
3. Include the access token in protected requests.
4. Refresh the access token when necessary.

Example authorization header:

```http
Authorization: Bearer <your_access_token>
```

## Running Tests

Run the automated test suite inside the Docker container:

```bash
docker compose exec web pytest -v
```

Run Django system checks:

```bash
docker compose exec web python manage.py check
```

## Docker Services

The Docker Compose configuration includes:

| Service | Purpose |
|---|---|
| `web` | Django application running with Gunicorn |
| `db` | PostgreSQL database |
| `nginx` | Reverse proxy and static/media file serving |

Persistent Docker volumes are configured for PostgreSQL data, static files, and media files.

## CI/CD

GitHub Actions workflows are configured for:

- Automated Django system checks
- Migration consistency checks
- Automated pytest execution
- Docker-based deployment to a self-hosted Linux runner

The deployment workflow is intended for an appropriately configured Linux server with Docker and the required production environment variables.

## Security Considerations

- JWT-based authentication
- Role-based authorization
- Environment-based configuration
- Production deployment with `DEBUG=False`
- Secrets excluded from version control
- Nginx reverse proxy

## License

This project is currently available for learning and portfolio demonstration. Add a formal license before granting others permission to reuse or distribute the code.