# Features and API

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
