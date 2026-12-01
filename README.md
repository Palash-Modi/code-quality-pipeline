# Automated Code Quality & Microservices Deployment Pipeline

[![CI/CD & Automated Code Review](https://github.com/Palash-Modi/code-quality-pipeline/actions/workflows/ci-cd.yml/badge.svg?branch=main)](https://github.com/Palash-Modi/code-quality-pipeline/actions/workflows/ci-cd.yml)

A backend evaluation-ingestion service built with **FastAPI**, **SQLAlchemy**, **Pydantic**, and **PostgreSQL** (`psycopg` connection pooling), paired with automated static analysis and security checks (`ruff`, `mypy`, `bandit`), database-backed integration tests (`pytest`), a multi-stage **Docker** runtime, and **GitHub Actions CI/CD** (including automated pull-request review comments and gated container publishing to `ghcr.io`).

## Tech Stack

* **Backend API & Validation:** Python, FastAPI, Uvicorn, Pydantic, `pydantic-settings`
* **Database & ORM:** PostgreSQL (`postgres:16-alpine`), SQLAlchemy 2.0, `psycopg` (`QueuePool`), `psycopg-pool`
* **Testing & Code Quality:** `pytest`, `pytest-cov`, `httpx`, `ruff`, `mypy`, `bandit`
* **Containers & Automation:** Docker (multi-stage build), Docker Compose, Bash (`scripts/deploy.sh`), GitHub Actions

## Architecture & Key Components

* **Application & Routing (`app/main.py`, `app/api/`):**
  * `GET /health` executes `SELECT 1` through the database layer and returns HTTP `200` (`{"status": "ok", "database": "reachable"}`) or HTTP `503` if PostgreSQL is unreachable.
  * `POST /v1/evaluations` validates incoming CI/quality payloads with `EvaluationCreate` (enforcing enum status, non-negative counts, and `0.0–100.0` coverage; returning HTTP `422` on invalid schemas) and inserts rows into PostgreSQL.
  * `GET /v1/evaluations` supports filtering by `repository` and `status` (`passed`, `failed`, `warning`) along with `limit` and `offset` pagination, ordered newest-first (`id DESC`).
  * `GET /v1/evaluations/{evaluation_id}` retrieves a single evaluation by ID or returns HTTP `404` when not found.
* **Configuration & Lifecycle (`app/core/config.py`, `app/db/session.py`, `app/main.py`):**
  * `Settings` loads configuration from environment variables and `.env` (`APP_ENV`, `APP_NAME`, `DATABASE_URL`, `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `DB_POOL_TIMEOUT`, `LOG_LEVEL`).
  * `QueuePool` with `pool_pre_ping=True` manages pooled connections and detects stale connections before reuse; `lifespan` initializes tables on startup and calls `engine.dispose()` on shutdown.
* **Testing (`tests/conftest.py`, `tests/test_api.py`, `pyproject.toml`):**
  * Uses `NullPool` and dependency overrides (`get_db`) in tests, creates/drops schema per test session, and truncates `code_evaluations` (`RESTART IDENTITY CASCADE`) between tests to prevent cross-test state pollution.
  * Covers health checks, creation/retrieval, filtering, `404` missing records, and `422` validation errors.
* **Containerization & Linux Deployment (`Dockerfile`, `docker-compose.yaml`, `scripts/deploy.sh`):**
  * Multi-stage `Dockerfile` installs dependencies into `/opt/venv` in a `builder` stage and copies only the virtual environment and `app/` into a `python:3.11-slim` `runtime` image running as non-root `appuser` with a `HEALTHCHECK`.
  * `docker-compose.yaml` runs `postgres:16-alpine` with a `pg_isready` healthcheck and persistent `pgdata` volume, and gates `api` startup on `db` reaching `service_healthy`.
  * `scripts/deploy.sh` runs `docker compose up -d --build` and polls `/health` with bounded retries, printing container status on success or `ps` + last 50 `api` logs on failure.
* **CI/CD & Automated PR Review (`.github/workflows/ci-cd.yml`):**
  * On pull requests and pushes to `main`, spins up a PostgreSQL 16 service container and runs `ruff check .`, `mypy app`, `bandit -r app -ll`, and `pytest --cov=app --cov-report=term-missing --cov-fail-under=80`.
  * On pull requests, posts a Markdown table summarizing pass/fail status across all quality checks.
  * On pushes to `main` (`build-and-push`, gated by `needs: quality-and-tests`), builds and pushes lowercase-tagged Docker images (`:latest` and `:<sha>`) to `ghcr.io/<owner>/code-quality-pipeline`.

## Project Structure

```text
code-quality-pipeline/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── app/
│   ├── api/
│   │   ├── evaluations.py
│   │   └── health.py
│   ├── core/
│   │   └── config.py
│   ├── db/
│   │   └── session.py
│   ├── models/
│   │   └── evaluation.py
│   ├── schemas/
│   │   └── evaluation.py
│   └── main.py
├── scripts/
│   └── deploy.sh
├── tests/
│   ├── conftest.py
│   └── test_api.py
├── .env.example
├── .gitignore
├── docker-compose.yaml
├── Dockerfile
├── pyproject.toml
├── README.md
└── requirements.txt