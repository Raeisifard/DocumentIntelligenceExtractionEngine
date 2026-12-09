# Persian and English PDF Benchmark Plan

**Status:** Phase 0 methodology plan; benchmark execution pending
**Date:** 2026-12-08

## 1. Purpose

Select PDF parsing, layout, and OCR engines using reproducible evidence on representative Persian, English, and mixed-language documents. Vendor claims and generic Arabic support are not acceptance evidence.

## 2. Corpus strata

Maintain separate strata and report each independently:

1. Native Persian PDFs.
2. Native English PDFs.
3. Mixed Persian-English PDFs with Latin identifiers and numbers.
4. Scanned Persian PDFs at multiple resolutions and compression levels.
5. Scanned English PDFs.
6. Hybrid PDFs containing native text and scanned/image regions.
7. Multi-column pages and complex reading order.
8. Tables, merged cells, multi-page tables, forms, headers, footers, footnotes.
9. Stamps, skew, noise, faint text, and rotated pages.
10. Charts, screenshots, and technical diagrams.

Handwriting is a separately reported scope decision and must not be mixed into printed-text scores.

## 3. Ground truth

- Use documents for which evaluation and retention are authorized.
- Keep source files immutable and identify them by SHA-256.
- Annotate page-level text, reading order, block types, bounding boxes, and table structure.
- Record script/language, scan quality, and document category.
- Separate development/tuning and held-out test sets by source document, not by page alone.
- Double-annotate a subset and adjudicate disagreements.
- Keep personal/confidential content out of public fixtures unless explicit authorization exists.

## 4. Candidate comparison

Run all candidates on the same corpus and hardware profile. Candidate pool is defined in the technical specification (MinerU, Docling, PaddleOCR document components, PyMuPDF, pdfplumber, pypdfium2, OCR model families, and local commercial engines where available).

Measure:
- Persian and English CER/WER.
- Reading-order accuracy.
- Heading and block detection precision/recall.
- Table cell content accuracy and TEDS where applicable.
- Page and region completeness.
- Bounding-box/provenance coverage.
- Failure rate and reproducibility.
- Resource use as diagnostic metadata, not as the primary ranking criterion.

## 5. Initial engineering targets

For a clearly defined controlled printed-text test set:
- Persian OCR CER ≤ 2%.
- English OCR CER ≤ 1.5%.

These are targets, not claims. Report results separately by script, document class, scan quality, and engine. Never hide poor performance in an aggregate average.

## 6. Evaluation protocol

1. Pin exact library/model/runtime versions and configuration.
2. Run offline after all assets are provisioned.
3. Store raw engine outputs and normalized outputs separately.
4. Compute metrics with a versioned evaluation script.
5. Manually review high-impact failures and a random sample.
6. Publish per-stratum results, confidence intervals where practical, and known limitations.
7. Promote an engine only after repeatable improvement without unacceptable regressions.

## 7. Deliverables

- Corpus manifest (no source documents committed to Git).
- Annotation schema and guidelines.
- Engine/model manifest with provenance.
- Reproducible benchmark runner.
- Machine-readable metrics and human review report.
- ADR recording the selected engine combination and rejected alternatives.
