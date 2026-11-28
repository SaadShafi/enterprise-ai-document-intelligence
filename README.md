# Document AI for Bank Forms (OCR + Extraction)

[![Java CI](https://github.com/SaadShafi/enterprise-ai-document-intelligence/actions/workflows/java-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-document-intelligence/actions/workflows/java-ci.yml) [![Python CI](https://github.com/SaadShafi/enterprise-ai-document-intelligence/actions/workflows/python-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-document-intelligence/actions/workflows/python-ci.yml) [![CodeQL](https://github.com/SaadShafi/enterprise-ai-document-intelligence/actions/workflows/codeql.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-document-intelligence/actions/workflows/codeql.yml) ![License](https://img.shields.io/badge/license-Apache--2.0-blue) ![Java](https://img.shields.io/badge/Java-21-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue)

> **Project 5 of 16** in [**Enterprise AI Lab**](https://github.com/SaadShafi/enterprise-ai-lab): open-source, production-grade AI in Java + Python.
> Category: **Deep Learning** - Lead language: **Python**

Layout-aware extraction of structured fields from cheques, IDs and invoices, with human review for low-confidence fields.

## What's implemented

- **Layout-aware key-value extraction** (`extraction/`): takes OCR tokens with bounding boxes from any OCR engine (PaddleOCR, docTR, Tesseract or a cloud OCR, behind an `OcrPort`), finds field labels by fuzzy matching, and reads the value to the right on the same line or directly below
- **Document schemas** for bank cheques, Pakistani CNIC cards and invoices
- **Validators**: CNIC format (`12345-1234567-1`), IBAN with ISO 13616 mod-97 checksum, amounts and multi-format dates, plus a **cross-field check** that the cheque amount in words matches the figures (built-in English number parser)
- **Confidence scoring** per field (OCR confidence x label-match quality x validation). Fields below the threshold are **routed to human review**
- **PII redaction**: CNIC and account numbers are masked in the redacted view used for logs and non-privileged users
- **Plain-text adapter**: digital documents without OCR are converted to positioned tokens line by line
- **Java intake workflow** (state machine): RECEIVED, EXTRACTED or NEEDS_REVIEW, then APPROVED or REJECTED. Illegal transitions are rejected, every step is in the audit history, and maker-checker means the uploader cannot approve their own document

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/v1/documents/extract` | Python | Extract and validate fields from OCR tokens or plain text |
| POST | `/api/v1/documents` | Java | Register a document case |
| POST | `/api/v1/documents/{id}/extraction` | Java | Record the extraction result (auto-routes to review) |
| POST | `/api/v1/documents/{id}/review` | Java | Approve or reject (maker-checker enforced) |
| GET | `/api/v1/documents/{id}` | Java | Case status and audit history |


## Architecture

```mermaid
flowchart LR
    client["Client / upstream system"] -->|HTTPS + OAuth2 JWT| api
    subgraph java["Java 21 - Spring Boot (hexagonal)"]
        api["REST adapter<br/>/api/v1/documents"] --> uc["Use case<br/>DocumentService"]
        uc --> policy["RiskPolicy<br/>(domain)"]
        uc --> audit["Audit adapter<br/>(masked)"]
        uc --> mlc["ML client adapter<br/>circuit breaker"]
    end
    subgraph py["Python 3.12 - FastAPI (clean architecture)"]
        ep["/v1/predict<br/>service token"] --> svc["PredictionService"] --> strat["ModelStrategy<br/>baseline, then trained model"]
    end
    mlc -->|REST, X-Service-Token| ep
```

| | Java (enterprise) | Python (AI) |
| --- | --- | --- |
| Role | Document intake workflow (upload, queue, review, approve)<br/>Object storage, audit trail and human-review API | OCR (PaddleOCR / docTR)<br/>Layout-aware extraction (LayoutLMv3 / Donut)<br/>Field validation and confidence scoring |
| Framework | Spring Boot 3, Java 21 | FastAPI, Python 3.12 |
| Architecture | Hexagonal (ports and adapters), enforced by ArchUnit | Clean architecture |

**Target stack:** PyTorch, Hugging Face Transformers, FastAPI, MinIO / S3, PostgreSQL, Kafka / RabbitMQ, Label Studio

**Design patterns:** Pipeline, Strategy (OCR engine), Chain of Responsibility (validators), Human-in-the-Loop, Saga (intake workflow), Outbox

**System design:** Async: upload -> queue -> GPU worker -> extraction -> low-confidence fields to human review -> corrections become training data.

**Big data:** Not needed: volume handled by queue-based worker scaling.

## Quick start

```bash
git clone https://github.com/SaadShafi/enterprise-ai-document-intelligence.git && cd enterprise-ai-document-intelligence

# Python model service
cd python && uv sync && uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn docai.main:app --reload   # http://localhost:8000/docs

# Java enterprise service (new terminal)
cd java && ./gradlew test bootRun                                  # http://localhost:8080

# Or the whole stack
cp .env.example .env && docker compose up --build
```

## Security

Security is a prerequisite here, not an afterthought:

- OAuth2/OIDC JWT with the `ai.analyze` scope, deny-by-default authorisation
- Validation at every boundary, request size limits, no internal errors leaked
- Service-to-service token (constant-time check); the service refuses to start without secrets outside dev
- Fail-safe circuit breaker: a model outage routes cases to manual review, never auto-approves
- Masked identifiers in the audit trail; non-root, minimal container images
- CodeQL, Dependabot, dependency review and pip-audit on every change

Project focus: Encrypted document storage and retention policy; Redaction of CNIC / account numbers; Signed, expiring download URLs.
See the [threat model](docs/security/threat-model.md) and [SECURITY.md](SECURITY.md).

## Tutorial

A step-by-step tutorial lives in [`docs/`](docs/index.md) (MkDocs Material):
[setup](docs/tutorial/01-setup.md) - [architecture](docs/tutorial/02-architecture.md) -
[Python service](docs/tutorial/03-python-model-service.md) - [Java service](docs/tutorial/04-java-service.md) -
[security](docs/tutorial/05-security.md) - [deploy and extend](docs/tutorial/06-deploy-and-extend.md)

```bash
pip install mkdocs-material && mkdocs serve   # http://localhost:8000
```

## Repository layout

```text
java/      Spring Boot service (domain, application, adapter, config)
python/    FastAPI model service (domain, application, adapters)
docs/      Tutorial, system design, ADRs, threat model, model card, roadmap
.github/   CI (Java, Python, CodeQL, docs, dependency review), Dependabot, templates
```

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[Apache License 2.0](LICENSE). Built by [Muhammad Saad Shafi](https://saadshafi.com) as part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab).
