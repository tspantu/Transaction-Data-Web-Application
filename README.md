# Group 24 — Transaction Data Web Application

## Project Overview

This repository contains a small web application built around a REST API for transaction data.

The system is split into three parts:

- **Backend:** Flask REST API (CRUD + analytics)
- **Frontend:** Flask/Jinja UI that consumes only the API
- **Database:** PostgreSQL (preloaded from a SQL dump)

Everything is packaged with Docker Compose to make running and deployment reproducible.

## Project Deadlines

- D2: at the latest by 02/12/2025 at 23:59
- D3: at the latest by 12/12/2025 at 23:59
- D4: at the latest by 06/01/2026 at 23:59
- D5 at the latest by 13/01/2026 at 23:59

## Repository Contents

- `docker-compose.yml`: starts the full stack (`db`, `backend`, `frontend`)
- `database_dump.sql`: database dump used to initialize Postgres
- `backend/`: Flask API implementation
- `frontend/`: Flask UI + proxy to the backend
- `specification/specification.yaml`: OpenAPI specification

## Dataset Notes

- The application uses the database created from `database_dump.sql`.
- CSV files are ignored by git (see `.gitignore`: `*.csv`, `transactions_data*.csv`, `backend/app/dataset/*.csv`).
- API validation restricts `year` to **2017–2019** where applicable.

---

## Project Report

### Design Decisions

#### Technology & Architecture

We chose **Flask** over Django for its lightweight nature and flexibility, allowing us to build a focused REST API without unnecessary overhead. The frontend was deliberately separated into its own Flask application to enforce **true API-first architecture** - the frontend can only access data through the backend API, never directly querying the database. This separation mimics real-world microservices architecture and makes the system more maintainable and scalable.

PostgreSQL was chosen over SQLite for production-readiness and support for concurrent connections. We added **strategic indexes** on `client_id`, `merchant_city`, and `merchant_state` after profiling query performance - these columns are frequently used in filtering and aggregation operations. The decision to exclude "ONLINE" transactions from city-based analytics was a business logic choice to focus on physical location trends.

#### Content Negotiation

Implementing both JSON and CSV export formats demonstrates understanding of REST principles. The `accept` query parameter approach was chosen over HTTP `Accept` headers for simplicity in testing and frontend implementation, though both are valid approaches.

### Project Management

#### Timeline & Deliverables

- **D2 (02/12/2025):** Initial API design and OpenAPI specification
- **D3 (12/12/2025):** Backend implementation with core CRUD operations
- **D4 (06/01/2026):** Frontend integration and analytics endpoints
- **D5 (13/01/2026):** Deployment, CI/CD pipeline, bug fixes, documentation

#### Development Workflow

We used **feature branches** with merge requests for code review. The D5 branch served as our production branch with automated deployment. Git commits show iterative development with clear commit messages tracking progress (e.g., "Fix DELETE transactions failing", "Add frontend logs check").

#### Challenges & Solutions

1. **Warpgate Cookie Issues:** Initially encountered 404 errors due to session cookie routing - resolved by documenting the need for incognito mode or cookie clearing
2. **Firefox Compatibility:** DOM timing issues in Firefox required adding `setTimeout(100ms)` delay for event handlers
3. **Database Reload Errors:** Pipeline showed errors on subsequent deployments - identified as harmless since data persists in Docker volumes
4. **Container Conflicts:** Early deployments failed due to name conflicts - solved by adding explicit container removal and `--force-recreate` flag

### API Maturity Level

#### Richardson Maturity Model - Level 2

Our API implements **Level 2** of the Richardson Maturity Model, demonstrating:

**Level 2:** Fully implemented with:

- **GET** for retrieval operations (safe, idempotent)
- **POST** for creating new resources (non-idempotent, returns 201 Created)
- **PUT** for updating existing resources (idempotent)
- **DELETE** for removing resources (idempotent)
- **Proper status codes:** 200 OK, 201 Created, 404 Not Found, 422 Unprocessable Entity, 400 Bad Request
- **Error responses:** Structured JSON with meaningful messages

**Additional REST Principles:**

- **Statelessness:** Each request contains all necessary information
- **Content Negotiation:** JSON (default) and CSV formats
- **Uniform Interface:** Consistent URL patterns and response structures
- **Resource Identification:** Clear URIs like `/transactions/{id}`, `/clients/{client_id}`

### Deployment

#### CI/CD Pipeline Implementation

We implemented a **fully automated deployment pipeline** using GitLab CI/CD:

**Pipeline Features:**

- **Automated Trigger:** Deploys on every push to D5 branch
- **SSH-based Deployment:** Uses GitLab CI variables for secure VM access
- **Environment Management:** Automatically generates `.env` file with 12 variables
- **Container Orchestration:** Handles stopping, building, and starting all services
- **Health Verification:** Checks container status and logs after deployment
- **Database Management:** Loads database dump automatically on first run
- **Zero Downtime:** Old containers backed up before new deployment

**Production Infrastructure:**

- **Hosting:** webeng.digital-lab.dev
- **Reverse Proxy:** Warpgate for routing and access control
- **Ports:** Frontend (80), Backend (8080), Database (5432)

**Deployment Workflow:**

1. Push to D5 branch or main branch
2. GitLab CI runner activates
3. Files transferred via SCP to VM
4. Environment configured
5. Containers rebuilt and restarted
6. Health checks verify successful deployment
7. Application accessible at production URLs

**Key Achievements:**

- Automated pipeline eliminates manual deployment errors
- Reproducible deployments ensure consistency
- Rolling deployment strategy (backup old, deploy new)

#### Production Readiness

- **Security:** Environment variables not hardcoded, SSH keys managed securely
- **Reliability:** Health checks ensure services are running before marking deployment successful
- **Maintainability:** Clear pipeline stages make troubleshooting straightforward
- **Scalability:** Docker-based approach allows easy horizontal scaling if needed

---

## Tech Stack

### Backend

- **Python 3.11** with Flask framework
- **Flask-SQLAlchemy** for ORM and database interaction
- **Flask-CORS** for cross-origin resource sharing
- **Gunicorn** WSGI server for production deployment
- **psycopg2-binary** for PostgreSQL connectivity
- Routes registered under `/api/v1`

### Frontend

- **Python 3.13** with Flask for server-side rendering
- **Jinja2** templating engine for dynamic HTML generation
- **Bootstrap 5.3.3** for responsive UI design
- **jQuery 3.7.1** for DOM manipulation and AJAX requests
- **Gunicorn** WSGI server for production deployment
- UI does not connect to the database directly

### Database

- **PostgreSQL 15** with persistent volume storage
- Database dump: 1,880,269 transactions (2017-2019)
- Optimized indexes for client_id, merchant_city, merchant_state queries
- Initialized from `database_dump.sql` (only when the volume is created)

### Deployment & Infrastructure

- **Docker & Docker Compose** for containerization
- **GitLab CI/CD** pipeline for automated deployment on branch `D5`
- **Warpgate** reverse proxy for production access
- 3-tier container architecture: frontend (port 80), backend (port 8080), database (port 5432)

---

## Architecture Overview

### System Design

The project implements a **3-tier web application architecture** with clear separation of concerns:

```
                 Frontend                Backend                 Database
              (Flask UI)               (Flask API)            (PostgreSQL)
                Port 80                 Port 8080               Port 5432
                   |                        |                       |
                   |<------- HTTP --------->|                       |
                   |                        |<------ SQL ---------->|
                   |                        |                       |
                   +------------------------+------------------------+
                                            |
                                   Docker Compose
                                      Network
                                            |
                                    Warpgate Proxy
                                            |
                          https://webeng.digital-lab.dev/
```

### Frontend Layer

- Server-side rendered HTML with Jinja2 templates
- Bootstrap-based responsive design
- jQuery AJAX for async API calls to backend
- Pages: Dashboard, Transactions CRUD, Client Search, Analytics
- Proxies `/api/v1/*` requests to backend inside Docker network

### Backend Layer (RESTful API)

- Flask application implementing Level 2 Richardson Maturity Model
- SQLAlchemy ORM for database abstraction
- 7 API endpoints for transaction and analytics operations
- JSON response format (default) with structured error handling
- CSV export capability via content negotiation
- CORS-enabled for cross-origin requests
- Connects only to database service

### Database Layer

- PostgreSQL 15 container with persistent volume storage
- Single `transactions` table with 1.88M records
- Indexes on `client_id`, `merchant_city`, `merchant_state` for query optimization
- Automatic initialization from `database_dump.sql` on first run

### Deployment Architecture

- **Containerization**: Docker Compose orchestrates 3 services (frontend, backend, db)
- **CI/CD Pipeline**: GitLab automation on D5 and main branch pushes (see `.gitlab-ci.yml`)
- **Production Access**: Warpgate reverse proxy routes traffic to containers
- **Environment Configuration**: `.env` file with 12 environment variables

---

## REST API

### Base URLs

- **Local Development (Direct API):** `http://localhost:8080/api/v1`
- **Local Development (Via UI Proxy):** `http://localhost:80/api/v1`
- **Production (Backend):** `https://webeng.digital-lab.dev/?warpgate-target=Group%2024%20HTTP%20Backend`

### Representation Formats

- `application/json` (default)
- `text/csv`

Format selection is done with the `accept` query parameter.

### Implemented Endpoints

#### 1. Transactions (CRUD)

- **GET** `/transactions?id=<id>&accept=...` - Retrieve all transactions or by ID
- **POST** `/transactions?accept=...` - Create new transaction
- **PUT** `/transactions?id=<id>&accept=...` - Update transaction
- **DELETE** `/transactions?id=<id>&accept=...` - Delete transaction

#### 2. Client-based Operations

- **GET** `/transactions/clients?client_id=<id>&month=&year=&accept=...` - Get client transactions
- **DELETE** `/transactions/clients?client_id=<id>&month=&year=&accept=...` - Delete client transactions

#### 3. Analytics Endpoints

- **GET** `/transactions/cities/average?city=&month=&year=&accept=...`
  Average transaction amount per city per month/year (excludes `ONLINE` transactions)

- **GET** `/transactions/states/daily?state=&month=&batch_size=&accept=...`
  Total daily transaction amounts per US state (batched results)

- **GET** `/transactions/ranking?limit=&order=&year=&years_back=&accept=...`
  Top/bottom N transactions by amount for specific year or past M years

#### 4. Dashboard Support

- **GET** `/stats` - Comprehensive dashboard statistics (excludes `ONLINE` from city rankings)
- **GET** `/clients?accept=...` - List all unique clients

### Validation Rules

- `year`: **2017–2019** (for endpoints that accept `year` parameter)
- `month`: **1–12**
- `city=ONLINE` is **rejected** on `/transactions/cities/average` endpoint
- Transaction IDs must be ≤ 2,147,483,647 (PostgreSQL INTEGER limit)

### HTTP Status Codes

- **200 OK** - Successful GET/PUT/DELETE
- **201 Created** - Successful POST
- **404 Not Found** - Resource not found
- **422 Unprocessable Entity** - Validation errors
- **400 Bad Request** - Invalid parameters

---

## Frontend UI

**Base URL:** `http://localhost:80` (local) or `https://webeng.digital-lab.dev/` (production)

### Pages

- `/` — Dashboard with statistics cards
- `/transactions` — CRUD operations by transaction ID
- `/transactions/clients` — Client overview and search
- `/transactions/clients/view` — Client transaction history
- `/transactions/cities/average` — City-based analytics
- `/transactions/states/daily` — State-based daily totals
- `/transactions/ranking` — Transaction rankings

---

## Getting Started

### Prerequisites

- Docker (version 20.10+)
- Docker Compose (version 2.0+)
- Git

### How to Run Locally

1. **Clone the repository:**

   ```bash
   git clone <repository-url>
   cd group-24-project
   ```

2. **Configure environment variables:**

   Create a `.env` file in the project root with the following variables:

   ```env
   # PostgreSQL
   POSTGRES_USER=postgres
   POSTGRES_PASSWORD=postgres
   POSTGRES_DB=postgres
   DATABASE_PORT=5432

   # Flask
   FLASK_APP=main.py
   FLASK_ENV=development
   FLASK_DEBUG=1
   SECRET_KEY=your-secret-key-change-this-in-production
   DATABASE_URL=postgresql://postgres:postgres@db:5432/postgres

   # Backend
   BACKEND_PORT=8080

   # Frontend
   FRONTEND_PORT=80
   ```

3. **Start the application:**

   ```bash
   docker compose up --build
   ```

   This will:

   - Build frontend, backend, and database containers
   - Automatically load 1.88M transactions from `database_dump.sql`
   - Start all services with health checks

4. **Access the application:**

   - **Frontend:** http://localhost:80
   - **Backend API:** http://localhost:8080/api/v1
   - **Database:** localhost:5432 (PostgreSQL)

5. **Stop the application:**
   ```bash
   docker compose down
   ```

### Verify Installation

Test the backend API:

```bash
curl http://localhost:8080/api/v1/stats
```

You should receive JSON with transaction statistics (1,880,269 total transactions).

### Useful Commands

```bash
docker compose ps                    # Check container status
docker compose logs -f backend       # Follow backend logs
docker compose logs -f frontend      # Follow frontend logs
docker compose down                  # Stop all containers
docker compose down -v               # Stop and remove volumes (resets database)
```

---

## Database Setup

### Automatic Setup (Recommended)

The database is **automatically initialized** when you run `docker compose up`:

- PostgreSQL container loads `database_dump.sql` from `/docker-entrypoint-initdb.d/`
- 1,880,269 transactions inserted on first run only
- Persistent volume (`postgres_data`) preserves data across restarts

### Reset the Database

To re-import the SQL dump:

```bash
docker compose down -v              # Remove volumes
docker compose up --build           # Recreate and re-import
```

### Manual Database Loading

If you need to manually reload the database:

```bash
# With containers running:
docker exec -i db psql -U postgres -d postgres < database_dump.sql

# Or connect to database directly:
docker exec -it db psql -U postgres -d postgres
```

### Database Schema

The `transactions` table contains:

- `id` (INTEGER, PRIMARY KEY) - Unique transaction identifier
- `datetime` (TIMESTAMP) - Transaction date and time
- `client_id` (INTEGER, indexed) - Client identifier
- `card_id` (INTEGER) - Card identifier
- `amount` (NUMERIC) - Transaction amount
- `use_chip` (VARCHAR) - Transaction type (Chip Transaction, Swipe Transaction, Online Transaction)
- `merchant_id` (INTEGER) - Merchant identifier
- `merchant_city` (VARCHAR, indexed) - City or "ONLINE"
- `merchant_state` (VARCHAR, indexed) - State code or empty for online

**Important:** ID values must be ≤ 2,147,483,647 (PostgreSQL INTEGER limit).

---

## Deployment

### Production Environment

The project is deployed on a university VM using **GitLab CI/CD** with automated deployments.

**Production URLs:**

- **Frontend:** https://webeng.digital-lab.dev/
- **Backend API:** https://webeng.digital-lab.dev/?warpgate-target=Group%2024%20HTTP%20Backend

### CI/CD Pipeline

The project uses GitLab CI/CD for automated deployment on the **D5 branch** (see `.gitlab-ci.yml`).

**Pipeline Stages:**

1. **SSH Connection** - Connects to VM using `$CI_SSH_HOST` variable
2. **File Transfer** - Copies project files via SCP to `~/group-24-project/`
3. **Environment Setup** - Generates `.env` file with 12 environment variables
4. **Container Management** - Stops old containers, removes orphans, prunes unused resources
5. **Build & Deploy** - Runs `docker compose up --build -d --force-recreate`
6. **Health Checks** - Verifies container status and logs
7. **Database Loading** - Executes `database_dump.sql` (skipped if data exists)

**Triggering Deployment:**

```bash
git push origin D5
```

The pipeline automatically deploys within ~2-3 minutes. Monitor progress in GitLab CI/CD interface.

---

## Known Issues / Troubleshooting

### 1. Frontend Returns 404 After Backend Access

**Symptom:** After accessing the backend API via Warpgate target URL, the frontend at `https://webeng.digital-lab.dev/` returns 404 errors.

**Cause:** Warpgate uses session cookies to route requests to specific group targets. Once authenticated to the backend target, your browser may cache routing information.

**Solutions:**

- **Incognito/Private Mode:** Open the frontend URL in a new incognito window
- **Clear Cookies:** Clear cookies for `webeng.digital-lab.dev` domain
- **Direct Access:** Access frontend URL first before testing backend API

### 2. Firefox Browser Compatibility Issues **SOLVED**

**Issue:** Client search functionality did not work properly in Firefox due to timing issues with DOM rendering.

**Solution:** Implemented `setTimeout(100ms)` delay in client search page to ensure DOM is ready before attaching event handlers, and changed `form.dispatchEvent` with a synthetic submit event to the more modern `form.requestSubmit()`. This issue has been resolved.

**Affected File:** `frontend/app/templates/transactions_by_client.html`

### 3. Integer Out of Range Error

**Symptom:** Creating transactions fails with `psycopg2.errors.NumericValueOutOfRange: integer out of range`.

**Cause:** PostgreSQL `INTEGER` type has a maximum value of **2,147,483,647**. Transaction IDs or client IDs exceeding this limit will fail.

**Solution:** Use values within the INTEGER range (< 2.1 billion) when creating transactions.

---

## API Documentation

OpenAPI specification: `specification/specification.yaml`

**Note:** The backend also exposes `/stats` and `/clients` endpoints, which may not be fully documented in the OpenAPI file.
