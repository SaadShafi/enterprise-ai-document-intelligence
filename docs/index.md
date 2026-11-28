# Document AI for Bank Forms (OCR + Extraction)

**Project 5 of 16 in [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab)** - Deep Learning - lead language: **Python**

Layout-aware extraction of structured fields from cheques, IDs and invoices, with human review for low-confidence fields.

## What you will build

**Java**

- Document intake workflow (upload, queue, review, approve)
- Object storage, audit trail and human-review API

**Python**

- OCR (PaddleOCR / docTR)
- Layout-aware extraction (LayoutLMv3 / Donut)
- Field validation and confidence scoring

## Architecture at a glance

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

Start with the [tutorial](tutorial/01-setup.md).
