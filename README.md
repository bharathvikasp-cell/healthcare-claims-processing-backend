# Healthcare Claims Processing Backend

![CI](https://github.com/bharathvikasp-cell/healthcare-claims-processing-backend/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-production-green)
![Coverage](https://img.shields.io/badge/coverage-90%25%2B-brightgreen)
![License](https://img.shields.io/badge/license-MIT-black)

Production-style healthcare backend for claims intake, validation, adjudication, appeals, payments, exception queues, audit trails, and operational monitoring.

This project connects healthcare operations experience with Python backend engineering: it models provider data, member coverage, claim validation rules, prior authorization checks, denial codes, appeal handling, background processing, and audit controls.

## Architecture

```mermaid
flowchart LR
  Client[Client / Swagger UI] --> API[FastAPI /api/v1]
  API --> Auth[JWT Auth + RBAC]
  API --> Claims[Claims Service]
  Claims --> Rules[Validation + Prior Auth Rules]
  Claims --> DB[(PostgreSQL)]
  Claims --> Redis[(Redis Cache)]
  Claims --> Queue[Celery Queue]
  Queue --> Worker[Claims Processing Worker]
  Worker --> DB
  API --> Metrics[Prometheus /metrics]
```

## Core Features

- Provider and member management
- JWT authentication and RBAC roles: `admin`, `claims_processor`, `auditor`, `viewer`
- Claims intake API with validation rules
- Prior authorization checks and denial reason codes
- Claim status workflow from received to approved, denied, paid, or appealed
- Adjudication and payment simulation
- Appeals workflow
- Exception queue for operational review
- Audit trail search
- Celery background processing with Redis broker
- Redis caching helper with graceful local fallback
- Health/readiness endpoints and Prometheus `/metrics`
- API versioning under `/api/v1`
- SQLAlchemy models, Alembic migrations, PostgreSQL indexes
- Pytest coverage gate at 90%+
- Docker Compose with API, PostgreSQL, Redis, and worker
- GitHub Actions CI

## Database Design

```mermaid
erDiagram
  USERS ||--o{ AUDIT_LOGS : performs
  PROVIDERS ||--o{ CLAIMS : submits
  MEMBERS ||--o{ CLAIMS : owns
  CLAIMS ||--o{ CLAIM_LINES : contains
  CLAIMS ||--o{ CLAIM_PAYMENTS : pays
  CLAIMS ||--o{ APPEALS : appealed_by
  CLAIMS ||--o{ CLAIM_EXCEPTIONS : routes_to
```

## Claim Submission Sequence

```mermaid
sequenceDiagram
  participant C as Client
  participant A as FastAPI
  participant S as ClaimService
  participant R as Rules Engine
  participant D as PostgreSQL
  participant W as Celery Worker
  C->>A: POST /api/v1/claims
  A->>S: intake claim
  S->>R: validate provider/member/auth rules
  R-->>S: errors or clean claim
  S->>D: persist claim + audit + exceptions
  C->>A: POST /claims/{id}/process-job
  A->>W: enqueue adjudication
  W->>S: adjudicate claim
  S->>D: update status, allowed amount, audit trail
```

## Quick Start

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.seed.demo_data
uvicorn app.main:app --reload
```

Swagger UI: http://localhost:8000/docs  
Health: http://localhost:8000/api/v1/health  
Metrics: http://localhost:8000/metrics

Demo users:

| Role | Email | Password |
|---|---|---|
| Admin | admin@claims.demo | StrongPass123! |
| Claims Processor | processor@claims.demo | StrongPass123! |
| Auditor | auditor@claims.demo | StrongPass123! |

## Docker Compose

```bash
docker compose up --build
```

The API container runs migrations and seed data before starting Uvicorn.

## API Examples

Login:

```bash
curl -X POST http://localhost:8000/api/v1/auth/login   -H "Content-Type: application/json"   -d '{"email":"processor@claims.demo","password":"StrongPass123!"}'
```

Submit a claim:

```bash
curl -X POST http://localhost:8000/api/v1/claims   -H "Authorization: Bearer $TOKEN"   -H "Content-Type: application/json"   -d '{
    "provider_id":"<provider_id>",
    "member_id":"<member_id>",
    "service_date":"2026-06-30",
    "diagnosis_code":"M54.50",
    "procedure_code":"97110",
    "billed_amount":"500.00",
    "lines":[{"line_number":1,"procedure_code":"97110","units":2,"charge_amount":"500.00"}]
  }'
```

Adjudicate and pay:

```bash
curl -X POST http://localhost:8000/api/v1/claims/$CLAIM_ID/adjudicate -H "Authorization: Bearer $TOKEN"
curl -X POST http://localhost:8000/api/v1/claims/$CLAIM_ID/payments -H "Authorization: Bearer $TOKEN"
```

## Testing

```bash
pytest
```

Coverage is enforced with `--cov-fail-under=90`.

## Project Structure

```text
app/
  api/v1/           Versioned routers
  core/             Config, security, logging, metrics, cache
  db/               SQLAlchemy engine/session
  models/           ORM entities
  repositories/     Data access layer
  schemas/          Pydantic request/response models
  services/         Business workflow logic
  tasks/            Celery application and jobs
  seed/             Demo data loader
  tests/            API and workflow tests
alembic/            Database migrations
docs/diagrams/      Architecture, ER, and sequence diagrams
```

## Recruiter-Facing Summary

This project demonstrates backend skills recruiters expect for healthcare/platform roles: FastAPI API design, PostgreSQL modeling, SQLAlchemy/Alembic, JWT/RBAC, claims workflow logic, Redis/Celery background processing, audit logging, exception handling, Prometheus metrics, Docker Compose, CI, and high-coverage tests.

## Resume Bullets

- Built a production-style healthcare claims backend using FastAPI, PostgreSQL, SQLAlchemy, Alembic, JWT/RBAC, Redis, Celery, Docker, and Pytest.
- Implemented claims intake, validation rules, prior authorization checks, adjudication, denial codes, appeals, payment simulation, exception queue, and audit trail search.
- Added Prometheus metrics, structured logging, health/readiness checks, Docker Compose, GitHub Actions CI, and 90%+ test coverage.

## Future Enhancements

- Real EDI 837/835 parsing
- FHIR-compatible provider/member resources
- Real payer integration webhooks
- Grafana dashboard for claim throughput and denial trends
- Kubernetes deployment manifests
