# DIEE Detailed Architecture

**Status:** Phase 0 design baseline  
**Date:** 2026-12-08  
**Specification:** [Product and Technical Specification](../PRODUCT_AND_TECHNICAL_SPECIFICATION.md)

## 1. Architectural constraints

1. DIEE is a standalone application. It must not import DocumentIntelligence code, access its database, or write to its archive.
2. Runtime processing is fully local. Network access is not part of an extraction workflow.
3. The pipeline is evidence-first: every output element retains source provenance where available.
4. Parsers, OCR engines, layout engines, vision models, runtimes, and exporters are adapters, not domain dependencies.
5. The Canonical Document Model (CDM) and API contracts are versioned independently.
6. PDF is the first major quality milestone; no broad format expansion may weaken its acceptance criteria.

## 2. Logical components

```text
Local React UI                 External local client
       |                              |
       +----------- HTTP ------------+
                      |
                FastAPI /api/v1
                      |
                Application layer
          +-----------+-----------+
          |                       |
      Job service             Capability service
          |                       |
      Job repository          Engine registry
          |
      Job orchestrator
          |
     Ingestion boundary
          |
     Format strategy router
       /       |        \
  Native     OCR/Layout  Vision/Diagram
  adapters   adapters    adapters
       \       |        /
        Canonical Document Model
                    |
        Reconstruction / QA / Export
                    |
       Filesystem artifacts + SQLite metadata
```

## 3. Layer responsibilities

### API layer
- Owns HTTP routing, request/response validation, version prefixing, and OpenAPI.
- Does not contain parser logic or SQL.
- Must return stable error codes and avoid leaking internal paths or document contents.

### Application layer
- Coordinates use cases and transaction boundaries.
- Owns job lifecycle transitions, cancellation requests, and stage progress.
- Depends on domain contracts and storage interfaces, not on FastAPI.

### Domain layer
- Defines job states, stage names, invariants, extraction evidence, confidence, and CDM contracts.
- Must not depend on infrastructure frameworks.

### Ingestion and format adapters
- Accept only staged, validated files.
- Detect actual file type using content signatures in addition to extension/MIME.
- Never execute macros, scripts, or embedded active content.
- Expose explicit capabilities and unsupported-format outcomes.

### PDF intelligence
- Profiles each page as text-native, scanned, or hybrid.
- Combines native text extraction, rendering, OCR, layout, table analysis, and reading-order reconstruction.
- Retains page coordinates and engine provenance.
- Engine selection remains open until the controlled benchmark is run.

### OCR/layout, vision, and diagram adapters
- Implement replaceable protocols.
- Return observations and evidence, not final archival or classification decisions.
- Model-generated interpretation is explicitly labeled and linked to source regions.

### Canonicalization, QA, and export
- Merge evidence without losing alternatives or provenance.
- Run completeness and consistency checks.
- Export Markdown, CDM JSON, metadata, report, manifest, and assets as a portable package.

## 4. Runtime and storage

- Backend: Python + FastAPI.
- Local job metadata: SQLite.
- Large source and result artifacts: filesystem, isolated per job.
- Configuration: safe defaults, an application configuration file, environment-variable overrides, and explicit deployment overrides are resolved through a single validated settings model with deterministic precedence, as defined by the [Configuration-First Policy](CONFIGURATION_POLICY.md).
- Logging: structured application events; never log full source text by default.
- Inference runtime: selected per model after hardware benchmarks; no runtime network calls.
- Initial API bind address: loopback only.

SQLite is an implementation detail behind repository interfaces. A future storage replacement must not change extraction domain contracts.

## 5. Job lifecycle

The persisted job state vocabulary follows the specification:

`queued → validating → profiling → extracting → OCR/layout → vision/diagram → reconstructing → quality_check → exporting → completed | completed_with_warnings`

Terminal alternatives: `failed`, `cancelled`.

Transitions must be validated centrally. A terminal job cannot transition back to a running state. Progress is monotonic within a job. Cancellation is a request and is acknowledged at a safe stage boundary.

## 6. Failure model

- Invalid or unsupported input: explicit validation/unsupported-format error.
- Missing model asset: `model_unavailable`, not a generic extraction failure.
- Parser/OCR engine failure: record engine, stage, safe diagnostic, and preserved evidence.
- Partial extraction: return `completed_with_warnings` only when usable outputs exist and missing content is explicitly reported.
- Internal exception: stable public error identifier plus correlation/job ID; private stack trace remains in local logs.

## 7. Security and offline boundaries

- Upload endpoints remain disabled until phase 2 implements safe staging and resource limits.
- Do not fetch external HTML resources.
- Do not expose arbitrary filesystem paths through the API.
- No telemetry, cloud model fallback, or external document transmission.
- Package/model installation may require prior provisioning; extraction runtime must work with network access blocked.

## 8. Deferred decisions

The following are intentionally not guessed in phase 0: final PDF parser/OCR combination, Persian OCR model, VLM/runtime/quantization, exact diagram graph schema, retention defaults, API authentication profile, handwriting scope, and final benchmark corpus size. Each requires a recorded experiment or product decision.
