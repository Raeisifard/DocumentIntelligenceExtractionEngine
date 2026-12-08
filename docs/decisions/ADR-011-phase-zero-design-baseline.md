# ADR-011: Phase 0 Detailed Design Baseline

- **Status:** Accepted as initial design baseline
- **Date:** 2026-12-08
- **Decision owners:** Product owner / DIEE engineering

## Context

The approved DIEE specification requires an independent, offline-first, quality-first extraction product. Several implementation choices remain open and must be resolved through experiments rather than assumptions.

## Decisions

1. Use a layered Python backend with FastAPI at the HTTP boundary.
2. Use SQLite for initial local job metadata and filesystem storage for source/intermediate/result artifacts.
3. Keep extraction adapters independent from API, persistence, and CDM internals.
4. Define a versioned CDM independently from API versioning and Markdown export.
5. Preserve raw extraction evidence separately from normalization and AI interpretation.
6. Keep upload endpoints disabled until safe ingestion is implemented and tested.
7. Treat model assets as externally provisioned local resources; never commit weights or caches.
8. Select PDF/OCR/VLM components only after benchmark comparison on Persian, English, and mixed-language data.

## Consequences

- Phase 1 can deliver service configuration, logging, health/capability discovery, and job lifecycle infrastructure without prematurely selecting an OCR engine.
- Phase 2 must establish file safety before exposing upload.
- Phase 3 must satisfy the PDF benchmark plan before expanding format scope.
- The initial API listens on loopback by default.
