# Next steps: Document AI for Bank Forms (OCR + Extraction)

The core of this project is implemented and tested (see [Features and API](features.md)).
These are the production upgrades planned next:

- [ ] Train on the full public dataset (FUNSD, CORD (receipts), SROIE) and publish metrics in the model card
- [ ] Target architecture at scale: Async: upload -> queue -> GPU worker -> extraction -> low-confidence fields to human review -> corrections become training data.
- [ ] Observability: OpenTelemetry traces, Grafana dashboards, load-test results
- [ ] Hardening: rate limiting, signed model artifacts, SBOM and signed releases
- [ ] Demo video and a hosted live demo

## Target stack

- PyTorch
- Hugging Face Transformers
- FastAPI
- MinIO / S3
- PostgreSQL
- Kafka / RabbitMQ
- Label Studio
