# Document Intelligence Extraction Engine (DIEE)

DIEE is an independent, offline-first document extraction engine. It converts heterogeneous documents into faithful, structured Markdown and a versioned machine-readable representation, with PDF and Persian/English extraction as the first quality milestone.

## Non-negotiable principles

- Local processing only at runtime; no cloud inference, telemetry, or external document transmission.
- Extraction fidelity and traceability take priority over speed.
- Native extraction, OCR, normalization, and model-generated interpretation remain distinguishable.
- Uncertain content is disclosed, never silently fabricated.
- Engines are replaceable behind stable interfaces.
- Model weights, caches, datasets, and large binaries are not stored in Git.

## Current development status

The product owner approved the technical specification on 2026-12-08. Development is proceeding in phase order.

| Phase | Status |
|---|---|
| 0 — Detailed design | Completed (baseline accepted) |
| 1 — Application foundation | In progress |
| 2 — Ingestion and safe file handling | Not started |
| 3 — PDF intelligence | Not started |

See [the technical specification](docs/TECHNICAL_IMPLEMENTATION_SPECIFICATION.md), [detailed architecture](docs/architecture/DETAILED_ARCHITECTURE.md), [CDM draft](docs/architecture/CDM_DRAFT.md), and [benchmark plan](docs/benchmarks/PERSIAN_PDF_BENCHMARK_PLAN.md).

## Development environment

- Python 3.11 or newer
- Windows 11 is the initial development platform; the backend is designed to remain portable.
- Install dependencies: `python -m pip install -e ".[dev]"`
- Run the API: `uvicorn diee.api.main:app --host 127.0.0.1 --port 8000`
- Run tests: `pytest`

The API binds to loopback by default. No document upload or extraction endpoint is enabled until the safe-ingestion phase is implemented.

## API

The versioned API base path is `/api/v1`. The initial foundation exposes health and capability discovery only. OpenAPI is available from the local service at `/docs`.

## Project layout

- `src/diee/`: backend application and replaceable extraction modules.
- `frontend/`: standalone UI (later phase).
- `tests/`: unit, integration, contract, and evaluation tests.
- `docs/`: specification, architecture, decisions, API and benchmark plans.
- `model-manifests/`: exact model provisioning metadata; no model binaries.
