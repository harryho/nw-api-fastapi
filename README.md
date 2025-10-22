# Northwind FastAPI Service

FastAPI microservices that expose CRUD APIs for Northwind categories, products, and suppliers with JWT-based authentication, CI/CD automation, and AWS-ready deployment artifacts.

## Architecture Overview

- **FastAPI application** structured by feature modules (`app/api`, `app/services`, `app/models`, `app/schemas`).
- **Database**: PostgreSQL `northwind` schema accessed asynchronously via SQLAlchemy 2.0 + `asyncpg` with Alembic migrations and seed routines.
- **Auth**: OAuth2 password flow issuing JWTs with role-based scopes (`viewer`, `manager`, `admin`).
- **Observability**: Structured JSON logging with correlation IDs, Prometheus-style metrics endpoint, and health/readiness probes.
- **Pipeline**: GitHub Actions for linting, testing, security scanning, build, and AWS ECS Fargate deployment via AWS CDK.

## Prerequisites

- Python 3.12
- Poetry 1.8+
- Docker & Docker Compose (for local orchestration)
- Access to PostgreSQL `northwind` database (`localhost:5432`, `postgres/YourStrong@Passw0rd`)
- AWS CLI & CDK v2 configured for deployment

## Configuration

Environment variables are loaded via `.env` files or runtime configuration.

| Variable | Description |
| --- | --- |
| `PROJECT_NAME` | Display name for API |
| `ENVIRONMENT` | `local`, `staging`, or `prod` |
| `DATABASE_URL` | Async connection string to PostgreSQL |
| `JWT_SECRET_KEY` | Secret for signing JWTs |
| `JWT_ALGORITHM` | Signing algorithm (default `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token lifetime |
| `LOG_LEVEL` | Logging level |
| `AWS_REGION` | Deployment region |
| `ECR_REPOSITORY` | Target ECR repo for Docker images |
| `CDK_STACK_NAME` | Name of ECS stack |

Copy `.env.example` to `.env` and adjust values.

> Note: URL-encode special characters in the database password (e.g. `YourStrong@Passw0rd` → `YourStrong%40Passw0rd`) when setting `DATABASE_URL`.

## Local Development

```bash
poetry install
poetry run alembic upgrade head
poetry run python -m app.db.seed --environment local
poetry run uvicorn app.main:app --reload
```

Check OpenAPI docs at `http://localhost:8000/docs` or `http://localhost:8000/redoc`.

### Smoke Tests

- Use VS Code Rest Client with `local-test.http` to run curated flows.
- Alternatively run: `make smoke` to hit the primary endpoints.

## Testing

```bash
poetry run make lint
poetry run make format
poetry run pytest -m unit
poetry run pytest -m integration
poetry run pytest -m e2e --docker-compose-file infrastructure/docker-compose.yml
```

Coverage report: `poetry run pytest --cov=app tests`

## Deployment

1. Authenticate to ECR and bootstrap CDK:

   ```bash
   aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $ECR_REPOSITORY
   cdk bootstrap aws://ACCOUNT_ID/$AWS_REGION
   ```

2. Trigger GitHub Actions workflow on `main` push or run manually. Pipeline stages:
   - Lint & static analysis (Black, isort, Flake8, MyPy, Bandit)
   - Unit, integration, and e2e tests
   - Docker build, scan, and push to ECR
   - CDK deploy to ECS Fargate (service, task definition, autoscaling, CloudWatch logs, AWS Secrets Manager secret refs)

3. Monitor CloudWatch alarms and metrics dashboard post-deployment.

## Troubleshooting

- **Database connectivity**: verify `DATABASE_URL`, ensure tunnel/port is reachable, run `make db-check`.
- **Migrations**: `alembic heads` to inspect, `alembic downgrade -1` for rollback.
- **Authentication**: regenerate `JWT_SECRET_KEY` using `openssl rand -hex 32`.
- **Local testing**: ensure Docker service `pgsql-infra` is running and accessible.
- **CDK errors**: run `cdk diff` locally to validate changes before pipeline execution.

## Project Structure

```
app/
  api/
  core/
  db/
  models/
  schemas/
  services/
  utils/
  main.py
infrastructure/
  cdk/
  docker-compose.yml
  ecs_task_definition.json
alembic/
  versions/
  env.py
local-test.http
Makefile
pyproject.toml
README.md
```

Refer to `docs/` for additional architecture diagrams and ADRs once generated.
