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

See [the technical specification](docs/PRODUCT_AND_TECHNICAL_SPECIFICATION.md), [detailed architecture](docs/architecture/DETAILED_ARCHITECTURE.md), [CDM draft](docs/cdm/CDM_MODEL_SPECIFICATION.md), and [benchmark plan](docs/benchmarks/PERSIAN_PDF_BENCHMARK_PLAN.md).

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

---

## Documentation index

The table below identifies the purpose, intended readers, and authority of
each maintained project document. When documents overlap, the authority
column identifies the primary source of truth.

<!-- DOCUMENTATION-INDEX:START -->

| Document | Topic | Purpose | Primary audience | When to use it | Authority |
|---|---|---|---|---|---|
| [Product and Technical Specification](docs/PRODUCT_AND_TECHNICAL_SPECIFICATION.md) | Product and system requirements | Defines product goals, scope, capabilities, constraints, phases, interfaces, and acceptance criteria. | Product owner, architects, engineering team | Use for product scope, requirements, implementation priorities, and overall acceptance expectations. | Primary product and requirements baseline |
| [Detailed Architecture](docs/architecture/DETAILED_ARCHITECTURE.md) | Software architecture | Describes architectural layers, components, responsibilities, runtime, storage, job lifecycle, and failure boundaries. | Architects and developers | Use when designing modules, implementing services, or changing component boundaries. | Primary detailed architecture reference |
| [Configuration Policy](docs/architecture/CONFIGURATION_POLICY.md) | Configuration governance | Defines the mandatory Configuration-First policy and rules for configurable behavior, limits, resources, and integrations. | All developers and architects | Use when adding settings, limits, model choices, feature switches, or operational behavior. | Normative configuration policy |
| [CDM Model Specification](docs/cdm/CDM_MODEL_SPECIFICATION.md) | Canonical Document Model | Explains the conceptual CDM structure, element model, provenance, relationships, versioning, and implementation status. | Data architects, adapter developers, downstream integrators | Use to understand the CDM concepts and the role of its elements. | Conceptual model reference; detailed semantics are in Content Contract |
| [CDM Content Contract](docs/cdm/CONTENT_CONTRACT.md) | CDM semantic and integrity rules | Defines content semantics, evidence, normalization, interpretation, payload constraints, references, cross-element integrity, and the current implementation status. | CDM implementers, adapter developers, validators | Use when implementing or validating CDM payloads and adapter output; consult this document for the authoritative implementation snapshot. | Normative semantic contract and implementation-status reference; Draft |
| [CDM JSON Schema](docs/cdm/cdm.schema.json) | Machine-readable CDM structure | Provides machine-checkable structural validation for the versioned CDM representation. | Software validators and integration developers | Use for JSON validation and tooling that consumes the CDM schema. | Machine-readable structural contract; Draft |
| [Persian PDF Benchmark Plan](docs/benchmarks/PERSIAN_PDF_BENCHMARK_PLAN.md) | PDF extraction quality | Defines benchmark corpus, ground truth, evaluation methods, and comparison of parsing, layout, and OCR engines. | Evaluation engineers, researchers, product owner | Use when selecting or validating PDF extraction and OCR components. | Benchmark methodology |
| [ADR-011 — Phase Zero Design Baseline](docs/decisions/ADR-011-phase-zero-design-baseline.md) | Recorded architecture decision | Records the accepted Phase 0 architecture baseline and its consequences. | Architects and engineering leads | Use when reviewing why foundational architecture choices were made. | Formal architecture decision record |

<!-- DOCUMENTATION-INDEX:END -->
