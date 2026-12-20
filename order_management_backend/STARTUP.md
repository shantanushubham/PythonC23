# Order Management Backend — Startup Guide

This is a FastAPI backend for order management. Right now it covers user registration, login, and a health check. Data is stored in PostgreSQL.

This document explains:

1. How to start the project locally
2. What each file is for, in general backend terms

---

## Prerequisites

Install these before starting:

| Tool | Why you need it |
| --- | --- |
| Python 3.12+ | The application runtime. See `.python-version`. |
| [uv](https://docs.astral.sh/uv/) | Installs dependencies and manages the virtual environment. |
| Docker Desktop | Runs PostgreSQL from `docker-compose.yml`. |

---

## How to start the project

Run every command from the project root (the folder that contains `pyproject.toml` and `docker-compose.yml`).

### 1. Start PostgreSQL

The API cannot run without a database. Docker Compose starts Postgres with the same credentials the app uses by default.

```bash
docker compose up -d
```

Check that the container is healthy:

```bash
docker compose ps
```

You should see `order_management_postgres` with status `healthy`, listening on port `5432`.

Default database settings (from `docker-compose.yml` and `app/core/config.py`):

| Setting | Value |
| --- | --- |
| Host | `localhost` |
| Port | `5432` |
| User | `user` |
| Password | `password` |
| Database | `database` |
| URL | `postgresql://user:password@localhost:5432/database` |

### 2. Install Python dependencies

Create the virtual environment and install packages from `pyproject.toml` / `uv.lock`:

```bash
uv sync
```

This creates `.venv` if it does not already exist.

### 3. (Optional) Override configuration with `.env`

The app already has working local defaults. Create a `.env` file only if you want to change them:

```env
APP_NAME=Order Management Backend
DATABASE_URL=postgresql://user:password@localhost:5432/database
JWT_SECRET_KEY=change-me-when-you-deploy-to-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

`app/core/config.py` loads `.env` automatically. Never commit real secrets.

### 4. Start the API server

Activate the virtual environment, then start Uvicorn:

```bash
source .venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Or run it without activating:

```bash
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

`--reload` restarts the server when Python files change. Use it for local development.

In VS Code / Cursor you can also start the **FastAPI** debug configuration from `.vscode/launch.json`.

On startup, `app/main.py` creates database tables if they do not exist (`Base.metadata.create_all`).

### 5. Confirm the server is running

Open:

- Health check: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- Interactive API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Expected health response:

```json
{"status": "ok"}
```

You can also try the auth endpoints:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"jane.doe@example.com","full_name":"Jane Doe","password":"password123"}'

curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"jane.doe@example.com","password":"password123"}'
```

Login returns a JWT access token.

Postman files in `postman/` can be imported to run the same requests.

### 6. Stop the project

Stop the API with `Ctrl+C`.

Stop PostgreSQL (data is kept in the Docker volume):

```bash
docker compose down
```

To also delete the database volume:

```bash
docker compose down -v
```

---

## Request flow (how the layers work together)

A typical backend request moves through these layers:

```text
Client (browser / Postman / curl)
        │
        ▼
app/main.py                  ← application entry point, registers routers
        │
        ▼
controller.py                ← HTTP layer: routes, status codes, request/response
        │
        ▼
service.py                   ← business rules: register, login, validation
        │
        ▼
repository.py                ← data access: queries and writes
        │
        ▼
models.py + db/session.py    ← ORM models and database connection
        │
        ▼
PostgreSQL
```

Supporting files sit beside this flow:

- `schemas.py` defines the JSON shape of requests and responses
- `config.py` holds environment settings
- `utils/` holds reusable helpers such as password hashing and JWT tokens

This split keeps HTTP, business logic, and database code independent. That is the usual pattern in production backends.

---

## Purpose of each file

### Project root

#### `pyproject.toml`

**General backend role:** the project manifest. It names the app, sets the Python version, and lists runtime dependencies.

**In this project:** requires Python `>=3.12` and declares FastAPI, Uvicorn, SQLAlchemy, PostgreSQL driver (`psycopg`), JWT, password hashing, and settings libraries.

#### `uv.lock`

**General backend role:** a lockfile. It pins exact versions of every dependency so every machine installs the same packages.

**In this project:** generated by `uv`. Commit it. Do not edit it by hand.

#### `.python-version`

**General backend role:** tells version managers (pyenv, uv, asdf) which Python version to use.

**In this project:** `3.12`.

#### `docker-compose.yml`

**General backend role:** defines local infrastructure that the app depends on, usually databases, caches, or message brokers. Developers start those services without installing them on the host.

**In this project:** starts a PostgreSQL container (`postgres:latest`) named `order_management_postgres`, with a persistent volume and a health check.

#### `README.md`

**General backend role:** the first document a new developer reads. It usually covers purpose, setup, and how to run the app.

**In this project:** currently empty. Use this `STARTUP.md` file for setup until the README is filled in.

#### `.vscode/launch.json`

**General backend role:** editor debug configuration. It tells the IDE how to launch the server with breakpoints.

**In this project:** two FastAPI configs — one with `--reload` for development, one without reload for cleaner debugging.

#### `postman/order-management-backend.postman_collection.json`

**General backend role:** a saved set of HTTP requests used to exercise the API during development and testing.

**In this project:** Register and Login requests for `/auth`.

#### `postman/local.postman_environment.json`

**General backend role:** environment variables for API clients (`base_url`, credentials, tokens) so the same collection can run against local, staging, or production.

**In this project:** points at `http://localhost:8000` and holds sample user credentials.

#### `x.py`

**General backend role:** not part of the application. Scratch files are sometimes used for language experiments.

**In this project:** a Python `yield` / generator demo. The API does not import it.

#### `.venv/`

**General backend role:** the isolated Python environment. It keeps this project's packages separate from the system Python and from other projects.

**In this project:** created by `uv sync`. Do not edit files inside it.

---

### Application package: `app/`

#### `app/main.py`

**General backend role:** the application entry point. It creates the web app, loads configuration, registers routers, and often runs startup work such as creating tables or connecting to the database.

**In this project:**

- Creates SQLAlchemy tables on startup
- Builds the FastAPI app
- Includes the auth router
- Exposes `GET /health`

Uvicorn loads this file with `app.main:app`.

#### `app/core/`

**General backend role:** cross-cutting application setup used by every module: configuration, security helpers, logging, and shared constants.

#### `app/core/config.py`

**General backend role:** central configuration. Backends read secrets and environment-specific values from the environment instead of hard-coding them in business logic.

**In this project:** a Pydantic `Settings` class that loads `.env` and provides:

- `APP_NAME`
- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `JWT_ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`

Other modules import the shared `settings` object.

#### `app/core/security.py`

**General backend role:** authentication and authorization helpers used by protected routes, for example “get the current user from the JWT” or “require admin role”.

**In this project:** currently empty. Password hashing and token creation live in `app/utils/` for now. This file is the natural place for request-level security dependencies later.

#### `app/db/`

**General backend role:** database infrastructure. Connection setup, session lifecycle, and the ORM base class live here so feature modules do not each open their own connections.

#### `app/db/session.py`

**General backend role:**

- Creates the SQLAlchemy **engine** (the connection pool to PostgreSQL)
- Creates a **session factory** (one unit of work per request)
- Defines the declarative **Base** that all ORM models inherit from
- Provides `get_db()`, a FastAPI dependency that opens a session, yields it to the route, and always closes it

**In this project:** this is the only place that talks to `DATABASE_URL`. Controllers receive a session through `Depends(get_db)`.

#### `app/modules/`

**General backend role:** feature folders. Each business area (auth, orders, products, payments) gets its own module so the codebase can grow without turning into one giant file.

#### `app/modules/auth/`

**General backend role:** the authentication module. It owns users, registration, and login.

A module in this layered style usually contains:

| File | Layer | Responsibility |
| --- | --- | --- |
| `controller.py` | HTTP / API | Routes, status codes, dependency injection |
| `schemas.py` | Contract | Request and response JSON shapes |
| `service.py` | Business logic | Rules such as “email must be unique” |
| `repository.py` | Persistence | Database queries and writes |
| `models.py` | Domain / ORM | Table structure |

#### `app/modules/auth/controller.py`

**General backend role:** the controller (also called a router or view). It maps HTTP methods and paths to functions. It should stay thin: parse input, call a service, return a response. It should not contain SQL or password-hashing details.

**In this project:**

- `POST /auth/register` → create a user, return `201`
- `POST /auth/login` → authenticate, return a JWT

Each route injects a database session, builds `AuthService`, and delegates.

#### `app/modules/auth/schemas.py`

**General backend role:** API contracts, usually Pydantic models. They validate incoming JSON and shape outgoing JSON. They are separate from database models so the public API can hide internal fields such as `hashed_password`.

**In this project:**

- `UserRegisterRequest` — email, full name, password
- `UserLoginRequest` — email, password
- `TokenResponse` — access token
- `UserResponse` — public user fields returned after register
- `UserRoleUpdateRequest` — prepared for a future role-update endpoint

#### `app/modules/auth/service.py`

**General backend role:** the service layer. This is where business rules live. Services orchestrate repositories and utilities. They decide what should happen; they do not know about HTTP paths or SQL syntax.

**In this project:**

- Register: reject duplicate emails, hash the password, save a `CUSTOMER` user
- Login: verify credentials, reject inactive users, issue a JWT

#### `app/modules/auth/repository.py`

**General backend role:** the repository pattern. It is the only layer that should query or write a given table. Services call repository methods such as `get_by_email` instead of writing SQLAlchemy queries themselves. That makes business logic easier to test and keeps persistence details in one place.

**In this project:** `UserRepository` can get a user by id or email, list users, create a user, and update a role.

#### `app/modules/auth/models.py`

**General backend role:** ORM models. Each class maps to a database table. These describe stored data: columns, types, uniqueness, defaults, and relationships. They are not the same as API schemas.

**In this project:**

- `UserRole` enum: `admin`, `customer`
- `User` table: id, email, full name, hashed password, role, active flag, timestamps

#### `app/utils/`

**General backend role:** small, reusable helpers that are not tied to one HTTP route. Hashing, token encoding, date formatting, and similar utilities belong here so services stay readable.

#### `app/utils/password.py`

**General backend role:** password security. Backends never store plain-text passwords. They hash on register and verify the hash on login.

**In this project:** `PasswordManagerUtil` hashes and verifies passwords with bcrypt via `pwdlib`.

#### `app/utils/tokens.py`

**General backend role:** token helpers. After login, the server issues a signed JWT. Later requests send that token so the server can identify the user without storing a session cookie (stateless auth).

**In this project:** `TokenManagerUtil` creates, signs, and decodes JWTs using the secret and algorithm from settings. The payload includes `user_id` and an expiry time.

---

## Layer cheat sheet

Use this when adding a new feature, for example orders:

1. **`models.py`** — define the table
2. **`schemas.py`** — define request/response JSON
3. **`repository.py`** — add database reads and writes
4. **`service.py`** — add business rules
5. **`controller.py`** — expose HTTP routes
6. **`main.py`** — include the new router

Keep each concern in its own file. Controllers talk to services, services talk to repositories, repositories talk to models and the database session.
