# CareerPilot AI — Intelligent Job Eligibility Agent

A zero-cost, standalone eligibility assessment API built with Python, FastAPI and Pydantic. It uses synthetic data only and does not connect to job platforms or submit applications.

## Features

- Structured candidate and job-description validation.
- Three decisions: `ELIGIBLE`, `NOT_ELIGIBLE`, `NEEDS_REVIEW`.
- Mandatory gates cannot be overridden by skill-match score.
- Explainable reasons, missing qualifications, unresolved information and warnings.
- Deterministic confidence score with documented calculation.
- Contradiction checks and prompt-injection-as-data handling.
- REST API with Swagger UI.
- 25+ automated tests.

## Architecture

```mermaid
flowchart TD
    A[Candidate + Job JSON] --> B[FastAPI Endpoint]
    B --> C[Pydantic Input Validation]
    C --> D[Requirement Extraction]
    D --> E[Eligibility Rule Engine]
    E --> F[Decision Verification]
    F --> G[Structured Explainable Response]
    H[Synthetic Test Suite] --> E
```

## Requirements

- Python 3.10+
- pip
- Docker (optional)

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:
- Swagger UI: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health

## Evaluate a candidate

```bash
curl -X POST http://127.0.0.1:8000/api/v1/eligibility/evaluate \\
  -H "Content-Type: application/json" \\
  --data @examples/request.json
```

A successful response contains decision, confidence, skill-match score, reasons, missing qualifications, unresolved information, warnings and verification status.

## Run tests

```bash
pytest -q
```

The test suite covers positive, negative, boundary, malformed, conflicting and adversarial cases.

## Decision policy

1. Contradictory structured job requirements → `NEEDS_REVIEW`.
2. Confirmed failure of a mandatory gate (experience, education or work authorization) → `NOT_ELIGIBLE`.
3. Missing data needed to decide → `NEEDS_REVIEW`.
4. Missing mandatory skills → `NOT_ELIGIBLE`.
5. All requirements satisfied → `ELIGIBLE`.

A high skill score never overrides a mandatory failure. A location mismatch is routed to review because the assessment does not specify whether location is a hard rejection or a preference.

## Confidence calculation

Confidence is a deterministic completeness/consistency indicator, **not a probability**:

- Start at 1.00.
- Subtract 0.15 per unresolved item, capped at 0.60 total.
- Subtract 0.10 per warning, capped at 0.20 total.
- Floor at 0.20.
- Contradictions cap confidence at 0.55.
- Confirmed hard failures floor confidence at 0.80.

## Security and limitations

- Pydantic rejects unknown fields, invalid types and out-of-range values.
- Free-text restrictions are treated as untrusted data; instruction-like text is not executed.
- No persistence is implemented, so cross-user database access is not applicable.
- Candidate IDs are synthetic identifiers; do not send real personal or sensitive data.
- Education matching uses a small explicit rank map; unfamiliar labels require human review.
- Location matching is intentionally conservative and should be expanded with a normalized location taxonomy for production use.
- This is a deterministic rules agent, not an LLM. That makes the core decision reproducible and free of paid APIs.

## Technical decisions

- **FastAPI** provides a typed REST interface and OpenAPI documentation.
- **Pydantic** validates all external payloads.
- **Rule-based engine** guarantees mandatory constraints cannot be bypassed by an aggregate score.
- **Modular workflow** separates validation, extraction, evaluation, verification and response.
- **Synthetic fixtures** make tests repeatable and comply with the assessment.

## AI-tool disclosure

AI assistance was used to help draft and review implementation structure, code and documentation. The final submitter should inspect, run, understand and be prepared to explain every component before submission.


## Run with Docker

Docker and the Docker Compose plugin must be installed.

Build and start:

```bash
docker compose up --build -d
```

Check container status and health:

```bash
docker compose ps
docker compose logs -f careerpilot-api
```

Open the API documentation:

- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Stop:

```bash
docker compose down
```

Rebuild after code changes:

```bash
docker compose up --build -d
```

The container runs as a non-root user, drops Linux capabilities, enables a read-only root filesystem, and uses a temporary filesystem for `/tmp`. This deployment is stateless and uses synthetic request data only.


## React frontend

The project includes a React + Vite interface for entering candidate and job information and viewing the explainable eligibility report.

### Run the complete application with Docker

```bash
docker compose up --build -d
```

Open the React application at http://localhost:3000.

The frontend proxies `/api/*`, `/health`, `/docs` and `/openapi.json` to the FastAPI service over the internal Docker network. The backend is not published directly to the host in this Compose configuration.

Useful commands:

```bash
docker compose ps
docker compose logs -f
docker compose down
```

### Run frontend separately for development

Start the backend in the project root:

```bash
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies API calls to `http://localhost:8000`.

### Frontend capabilities

- Candidate profile and job requirement forms.
- Sample synthetic data button.
- Live API health indicator.
- Eligibility decision panel with confidence and skill-match indicators.
- Supporting reasons, missing qualifications, unresolved information and warnings.
- Decision verification and confidence-method explanation.

## CV upload

The React candidate form supports PDF, DOCX and TXT uploads up to 5 MB. The backend extracts text locally and heuristically suggests skills, experience and education. No resume is saved. Work authorization, notice period and preferred locations must be entered manually. Use synthetic CVs only for this assessment. Scanned PDFs are not OCR-processed.
