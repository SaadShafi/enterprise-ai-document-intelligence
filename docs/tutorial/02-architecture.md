# 2. Architecture walkthrough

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

## Why two languages?

Python owns what it is best at: oCR (PaddleOCR / docTR), layout-aware extraction (LayoutLMv3 / Donut), field validation and confidence scoring.
Java owns the enterprise side: document intake workflow (upload, queue, review, approve), object storage, audit trail and human-review API.
The boundary is a versioned HTTP contract (`POST /v1/predict`), recorded in
[ADR 0001](../adr/0001-polyglot-java-python.md).

## Hexagonal architecture in the Java service

| Package | Role | May depend on |
| --- | --- | --- |
| `domain.model`, `domain.policy` | Business rules, immutable records | Nothing outside the JDK |
| `domain.port.in` / `domain.port.out` | Interfaces the core offers and needs | Domain only |
| `application` | Use cases (`DocumentService`) | Domain only |
| `adapter.in.web` | REST controller and DTOs | Application, domain, Spring |
| `adapter.out.ml`, `adapter.out.audit` | Python client, audit trail | Domain, Spring |
| `config` | Composition root and security | Everything |

`ArchitectureTest` (ArchUnit) fails the build if the domain or application layer imports
Spring or an adapter. The rule is enforced, not just documented.

## Design patterns used in this project

- Pipeline
- Strategy (OCR engine)
- Chain of Responsibility (validators)
- Human-in-the-Loop
- Saga (intake workflow)
- Outbox

In the starter code you can already see: **Adapter** (`PythonModelClient`), **Strategy**
(`RiskPolicy`, `ModelStrategy`), **Circuit Breaker** (Resilience4j), **Facade** (the use case),
**Dependency Injection** via the composition root, and **DTO** separation at the API edge.

## System design

Async: upload -> queue -> GPU worker -> extraction -> low-confidence fields to human review -> corrections become training data.

**Big data:** Not needed: volume handled by queue-based worker scaling.

Next: [the Python model service](03-python-model-service.md).
