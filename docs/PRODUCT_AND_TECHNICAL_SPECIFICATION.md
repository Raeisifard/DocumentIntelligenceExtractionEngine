# Document Intelligence Extraction Engine (DIEE) — Product and Technical Specification
## Technical Implementation Specification

- **Document version:** 1.0
- **Date:** 2026-12-07
- **Status:** Approved for implementation by the product owner on 2026-12-08
- **Repository:** `Raeisifard/DocumentIntelligenceExtractionEngine`
- **Planned local workspace:** `F:\\behnam\\ai\\DocumentIntelligenceExtractionEngine`
- **Primary deliverable:** An independent, fully local document extraction engine that converts heterogeneous source files into faithful, structured Markdown and a machine-readable representation.

---

## 1. Executive summary

Document Intelligence Extraction Engine (DIEE) is an offline-first document understanding and extraction product. It ingests common business and technical document formats, extracts text and structure, recognizes scanned content, interprets visual material, reconstructs diagrams where possible, and exports a coherent Markdown document together with structured data, metadata, evidence, and extracted assets.

The product is designed around **fidelity, completeness, traceability, and local execution**. It must not silently invent missing text, relationships, values, or diagram semantics. Where recognition is uncertain, it should preserve the source evidence, expose uncertainty, and request review rather than fabricate a confident interpretation.

PDF is the first and most important vertical, including digitally generated PDFs, scanned PDFs, and mixed documents. Other Office, email, image, web, and text formats are included in the product scope.

DIEE is a standalone product. A future DocumentIntelligence integration must use a stable, versioned API and must not create a runtime dependency on the DocumentIntelligence application.

## 2. Product objectives

### 2.1 Primary objectives

1. Convert supported input files into readable, semantically organized Markdown.
2. Achieve high extraction accuracy for Persian, English, and mixed Persian-English documents.
3. Preserve document structure: page order, headings, paragraphs, lists, tables, headers, footers, captions, footnotes, and reading order.
4. Handle text-native, scanned, and hybrid documents in one consistent pipeline.
5. Detect and describe meaningful visual content, including screenshots, photographs, charts, and technical illustrations.
6. Reconstruct diagrams and charts into structured objects and relationships, not merely image descriptions, whenever evidence permits.
7. Keep all inference and processing local. Runtime operation must not require internet access, cloud APIs, or telemetry.
8. Provide a usable standalone UI, processing status, preview, review tools, and downloadable output.
9. Expose a stable API for future integration with DocumentIntelligence.
10. Measure quality with reproducible datasets, metrics, and human review.

### 2.2 Non-goals for the initial product

- Replacing a general-purpose office editor.
- Automatically deciding business classification, retention, or archival policy.
- Automatically merging documents or declaring version relationships as fact.
- Executing macros, embedded scripts, or active content from uploaded files.
- Requiring an LLM to reinterpret every extracted sentence. Deterministic parsers and OCR should be preferred where they provide stronger evidence.
- Cloud processing or mandatory online model services.

## 3. Non-negotiable engineering principles

### 3.1 Quality over speed

Extraction quality and structural fidelity take precedence over throughput, low memory usage, or minimal model size. Multi-pass processing, multiple engines, large local models, and GPU-intensive analysis are acceptable when they improve measurable quality.

### 3.2 Fully local execution

The application must be usable in an offline environment after installation and model acquisition. Runtime code must not send documents, derived text, images, prompts, metrics, or metadata to external services. Model files and required packages must be provisioned before offline operation.

### 3.3 Technology selection is quality-driven

Model and library selection must be based on measured extraction quality, Persian and English performance, layout understanding, visual reasoning, diagram reconstruction, reliability, and local execution capability. Whether a component is open-source or commercial must not influence its technical score. Required licensing and commercial permissions will be addressed separately before distribution or deployment. Keep a component provenance and license inventory for that later review.

### 3.4 Separate extraction from interpretation

Keep source-grounded extraction distinct from semantic interpretation. Every extracted element should retain provenance such as source file, page, bounding box, sheet, slide, paragraph, or source object when available. Model-generated descriptions and inferred relationships must be explicitly identified as interpretations.

### 3.5 Never fabricate

- Do not silently fill unreadable text.
- Do not infer a table value when it is absent or illegible.
- Do not invent diagram nodes, edge directions, labels, or system roles.
- Represent uncertainty explicitly and preserve the original visual region.
- Distinguish observed facts, normalized values, and model-generated interpretations.

### 3.6 Modular and replaceable engines

OCR, layout analysis, parsing, vision, diagram reconstruction, model runtime, and exporters must be replaceable behind stable internal interfaces. No single vendor or model should be hard-wired into the document model or API.

## 4. Supported input formats

The engine should use a capability-based format registry. Unsupported or partially supported formats must be reported accurately instead of being treated as successfully extracted.

| Format family | Examples | Required handling |
|---|---|---|
| PDF | Digital, scanned, hybrid, multi-column, forms | Text extraction, rendering, OCR, layout, tables, images, reading order |
| Word | DOCX, DOC | Paragraphs, headings, tables, lists, images, captions, headers, footers, footnotes where feasible |
| Excel | XLSX, XLS, CSV | Sheets, ranges, formulas, displayed values, tables, merged cells, charts, hidden rows/columns and workbook metadata |
| PowerPoint | PPTX, PPT | Slides, text boxes, reading order, tables, charts, shapes, images, notes where feasible |
| Visio | VSDX and supported exports | Shapes, connectors, labels, groups, page structure, graph reconstruction |
| Email | EML, MSG, MIME | Headers, sender/recipients, date, subject, body, inline images, attachments and attachment relationships |
| Images | PNG, JPEG, TIFF, BMP, WebP and common formats | OCR, orientation, regions, visual descriptions, tables and diagrams |
| Web | HTML, MHTML where feasible | Main content, headings, lists, tables, links, images and metadata; no external resource fetching by default |
| Text | TXT, Markdown, RTF and common text encodings | Encoding detection, normalization, structural preservation |
| Vector graphics | SVG and supported vector exports | Text, shapes, groups, paths and relationships where possible |
| Other | Additional formats through adapters | Explicit capability declaration and test coverage |

PDF receives implementation priority. Format coverage must be validated by representative files rather than inferred from a library's marketing claims.

## 5. High-level architecture

The system is a modular pipeline with explicit intermediate representations.

```text
Standalone UI / External API
          |
     API Gateway
          |
   Job Orchestrator
          |
   Input Validation
          |
   Format Detection
          |
  Extraction Strategy Router
    /       |        \
Parser    OCR/Layout  Vision/Diagram
    \       |        /
     Canonical Document Model
                |
      Semantic Reconstruction
                |
       Quality & Consistency QA
                |
        Markdown / JSON Export
                |
       Result Package + Assets
```

### 5.1 Main modules

- **UI:** upload, job tracking, document preview, review, configuration, downloads.
- **API gateway:** versioned HTTP endpoints, validation, authorization boundary, response schemas.
- **Job orchestrator:** pipeline scheduling, retries, stage status, cancellation, progress and resource coordination.
- **Ingestion:** file identification, safe staging, hashing, metadata collection.
- **Format adapters:** native parsing for Office, email, HTML, text, and vector formats.
- **PDF intelligence:** PDF inspection, page rendering, text extraction, OCR, layout, tables and reading order.
- **OCR and layout:** text recognition, script/language handling, regions, line and block geometry.
- **Vision intelligence:** image classification and detailed source-grounded visual descriptions.
- **Diagram intelligence:** shape, label, connector, arrow, graph, chart and relationship extraction.
- **Canonical document model (CDM):** normalized representation independent of input format.
- **Semantic reconstruction:** cautious normalization of sections, tables, captions, references and diagram semantics.
- **Quality assurance:** confidence, consistency checks, missing-content checks and measurable quality signals.
- **Exporters:** Markdown, structured JSON, metadata, reports and portable result bundles.
- **Model runtime:** local model discovery, loading, inference, GPU/CPU placement and resource lifecycle.

## 6. Candidate technology landscape

The following are candidates, not final commitments. Final choices must follow comparative testing on the same evaluation corpus and hardware. Multiple engines may coexist, with routing based on document characteristics.

### 6.1 PDF parsing and layout

Candidates:
- MinerU
- Docling
- PaddleOCR and its document parsing/layout components
- PyMuPDF
- pdfplumber
- pypdfium2
- Commercial local document/OCR engines, including ABBYY FineReader Engine where technically suitable

Evaluation dimensions:
- Persian and English text fidelity
- Multi-column reading order
- Table structure and cell associations
- Header/footer and footnote detection
- Image and caption association
- Scanned/hybrid PDF handling
- Bounding-box and page provenance
- Offline reliability and batch stability

### 6.2 OCR

Candidates:
- PaddleOCR model families
- Transformer-based OCR models
- Tesseract as a baseline or fallback
- docTR
- Surya
- Kraken
- Commercial local OCR engines

Persian OCR must be benchmarked directly. Arabic-script support is not sufficient evidence of Persian quality. Tests must include Persian-specific characters, numerals, punctuation, joined and separated glyphs, mixed Latin identifiers, low-resolution scans, skew, stamps, handwriting (if included in scope), and complex page layouts.

### 6.3 Visual understanding

Candidates:
- Qwen-VL / Qwen3-VL families
- InternVL
- PaddleOCR-VL
- dots.ocr
- olmOCR
- MiniCPM-V
- Commercial vision-language models that can run locally

Use vision models to describe meaningful visual regions, interpret screenshots and technical illustrations, and support chart/diagram extraction. Vision output must be linked to the source image or page region and must distinguish visible evidence from inferred context.

### 6.4 Office and email parsing

Potential libraries and tools:
- python-docx
- openpyxl
- pandas
- python-pptx
- LibreOffice headless for controlled conversion where required
- VSDX package/XML inspection and dedicated adapters
- Python standard email package
- extract-msg for Outlook MSG
- BeautifulSoup and lxml
- trafilatura for HTML main-content extraction
- Pillow and OpenCV for image processing

Native parsing should be preferred when it preserves richer structure than conversion to PDF.

### 6.5 Model runtime

Candidates:
- PyTorch and Transformers
- vLLM
- SGLang
- llama.cpp
- Ollama
- ONNX Runtime
- TensorRT

The runtime abstraction should permit more than one backend. Select the backend per model and workload after measuring output quality, compatibility, memory behavior, and reliability. Speed is a secondary optimization criterion.

## 7. Hardware and resource strategy

The initial development baseline is a Windows 11 Enterprise workstation with Intel Core i9-14900K, approximately 64 GB RAM, NVIDIA RTX 4070 Ti SUPER with 16 GB VRAM, and NVMe storage. This is a development reference, not a hard product ceiling.

Requirements:
- Support GPU acceleration when available.
- Support CPU fallback for compatible components.
- Allow model-specific device and memory configuration.
- Permit sequential or staged model loading to avoid unnecessary VRAM contention.
- Record model, runtime, precision, device, and relevant configuration in each extraction report.
- Do not reduce quality merely to fit a small resource profile; instead expose clear resource requirements and configurable processing profiles.
- Do not require a cloud GPU or online inference endpoint.

## 8. Canonical Document Model (CDM)

All format adapters must emit a common, versioned internal representation. The CDM should preserve both normalized content and source-specific provenance.

### 8.1 Core entities

- Document
- SourceFile
- Page / Slide / Sheet / Message
- Section / Heading
- Paragraph / TextBlock / Line / Span
- Table / Row / Cell
- List / ListItem
- Image / Figure / Caption
- Chart
- Diagram
- Shape / Node
- Connector / Edge
- Link / Reference
- Attachment
- Annotation / Warning
- ExtractionEvidence
- ConfidenceRecord

### 8.2 Provenance fields

Where applicable, elements should retain:
- Source file identifier and cryptographic hash
- Source format and parser/engine
- Page, slide, sheet, message or object identifier
- Bounding box and coordinate system
- Original text and normalized text
- OCR or parser confidence
- Language/script estimate
- Extraction timestamp and engine/model versions
- Relationship to source image or asset
- Whether content is directly extracted, normalized, or model-interpreted

### 8.3 CDM versioning

The CDM schema must be versioned independently from the HTTP API and Markdown export profile. Migrations and compatibility rules must be documented. Exporters must declare the CDM version they consume.

## 9. Processing pipeline

### Stage 1 — Ingestion and safety checks
1. Receive the file into a job-scoped temporary workspace.
2. Enforce configured size and resource limits.
3. Verify file signature and actual format; do not trust filename extensions or client MIME alone.
4. Calculate SHA-256.
5. Inspect archive/container structure safely.
6. Collect source metadata without executing active content.

### Stage 2 — Document profiling
- Identify format, page count, dimensions, text density, image density, likely language/script, orientation and layout complexity.
- For PDFs, classify pages individually as text-native, scanned, or hybrid.
- Identify likely tables, multi-column regions, charts and diagrams.
- Record routing decisions and their evidence.

### Stage 3 — Native extraction
Use native format parsers where they preserve source structure reliably. Extract text, styles, tables, formulas, slide objects, shapes, metadata and embedded assets.

### Stage 4 — OCR and layout
For image-based or incomplete regions:
- Render at appropriate resolution.
- Correct orientation and skew when justified.
- Detect regions, blocks, lines and reading order.
- Run one or more OCR engines when required.
- Preserve alternative OCR hypotheses for low-confidence regions where supported.
- Associate recognized text with page coordinates and language/script.

### Stage 5 — Visual understanding
Analyze meaningful images and figures. For example, a screenshot showing a computer with Excel open should be described as a screenshot of a computer display with a spreadsheet application visible, including legible content and relevant layout. A technical architecture image should be described in terms of visible components, labels, boundaries, and connections. Do not infer hidden system behavior from appearance alone.

### Stage 6 — Diagram and chart reconstruction
Attempt to reconstruct diagrams as structured data:
- Nodes/shapes with identifiers, labels, types and positions
- Edges/connectors with source, target, direction and label
- Arrowheads and line styles when detectable
- Grouping, containment and swimlanes
- Chart type, axes, series, legends, labels and data points where recoverable

If a relationship or arrow direction is ambiguous, mark it unknown and retain the image crop. A visual description is still required when graph reconstruction is incomplete.

### Stage 7 — Canonicalization and semantic reconstruction
- Merge parser and OCR evidence without losing source provenance.
- Normalize whitespace and encoding carefully.
- Associate captions with figures and headings with sections.
- Reconstruct tables and reading order.
- Preserve original and normalized values when normalization changes representation.
- Distinguish exact extraction from model-generated semantic interpretation.

### Stage 8 — Quality assurance
Run checks for:
- Missing pages, slides, sheets or message parts
- Unusually empty or duplicated regions
- OCR uncertainty and suspicious text corruption
- Table row/column consistency
- Reading-order anomalies
- Orphan images and captions
- Diagram edges referencing missing nodes
- Markdown structural validity
- Asset references and package completeness

### Stage 9 — Export
Generate Markdown, structured JSON, metadata, quality report, and assets. Package outputs deterministically and include a manifest.

## 10. Markdown output specification

Markdown is the primary human-readable output. It should be structured, faithful, navigable, and suitable for downstream semantic search and LLM analysis.

### 10.1 General rules

- Preserve document title, hierarchy, section ordering and page/slide/sheet boundaries when useful.
- Use Markdown headings, lists, blockquotes, code blocks and tables appropriately.
- Do not flatten complex documents into one unstructured text string.
- Preserve meaningful identifiers, dates, numbers, units and references exactly.
- Preserve Persian text and RTL content without corrupting Latin identifiers or numeric values.
- Use explicit placeholders for unreadable regions, with page/region references.
- Mark AI-generated descriptions and reconstructed interpretations as such.
- Avoid inserting unsupported conclusions or summaries into the extracted source content.

### 10.2 Tables

Use Markdown tables for simple tables. For complex, merged, nested, or very wide tables, preserve the complete table in structured JSON and provide a readable Markdown representation or a clearly linked table asset. Do not silently discard merged-cell relationships or formulas.

### 10.3 Images and figures

Store extracted images under `assets/` with stable relative paths. Reference them from Markdown. Include concise but informative captions and visual descriptions when relevant. Retain source page/region references and distinguish original captions from generated descriptions.

### 10.4 Diagrams

Where possible, include:
- A visual asset reference
- A human-readable description
- A structured node/edge representation
- A Mermaid representation when the graph is sufficiently reliable

Mermaid is an additional representation, not a replacement for the source image or structured graph. Mark uncertain relationships explicitly.

## 11. Output package

A completed job should produce a portable package with at least:

```text
result/
├── document.md
├── structured_content.json
├── metadata.json
├── extraction_report.json
├── manifest.json
└── assets/
    ├── images/
    ├── page_renders/
    ├── table_renders/
    └── diagram_crops/
```

- `document.md`: main structured Markdown.
- `structured_content.json`: versioned CDM export.
- `metadata.json`: source and processing metadata.
- `extraction_report.json`: engines, models, warnings, confidence and QA findings.
- `manifest.json`: file inventory, hashes, sizes, media types and package version.
- `assets/`: extracted images and review evidence referenced by the outputs.

The UI must allow downloading the Markdown alone and the complete package. Asset paths must remain valid after extraction of the package to another directory.

## 12. Quality measurement and benchmark

Quality must be demonstrated through a repeatable evaluation corpus. A model's general benchmark score or claimed language support is not a substitute for testing on representative Persian and English business documents.

### 12.1 Evaluation corpus

Build a controlled corpus containing:
- Native and scanned Persian PDFs
- English PDFs
- Mixed Persian-English documents
- Multi-column and complex-layout PDFs
- Low-quality scans, skew, stamps and noisy backgrounds
- Tables with merged cells and multi-page continuation
- Forms and reports
- Office documents with tables, charts, images and notes
- Email with inline images and attachments
- Screenshots and technical diagrams
- Visio-like diagrams and architecture drawings

Keep ground-truth annotations and test/train separation. Include realistic documents while ensuring the corpus can be used lawfully.

### 12.2 Metrics

- OCR Character Error Rate (CER)
- OCR Word Error Rate (WER)
- Reading-order accuracy
- Table structure metrics, including TEDS where applicable
- Table cell content accuracy
- Heading/section detection precision and recall
- Figure and caption association accuracy
- Diagram node precision/recall
- Diagram edge precision/recall
- Edge direction accuracy
- Chart data extraction accuracy
- Human evaluation of visual descriptions
- Completeness and provenance coverage
- End-to-end task success rate

### 12.3 Initial target thresholds

Initial engineering targets for a controlled, clearly defined printed-text test set:
- Persian OCR CER: at most 2%
- English OCR CER: at most 1.5%

These are targets, not claims of current capability or universal guarantees. Report results by document category, scan quality, script, engine and model. Handwriting and severely degraded sources require separate targets and must not be hidden inside aggregate scores.

### 12.4 Human review

Provide a review path for uncertain OCR, table structures, visual descriptions and diagram edges. Human corrections should be exportable as evaluation data, with explicit user consent and controlled retention. Never silently treat a model's confidence as verified correctness.

## 13. Standalone user interface

Recommended initial stack:
- Backend: Python with FastAPI
- Frontend: React + TypeScript
- Styling: responsive component system with RTL support
- Local job metadata: SQLite initially
- Large artifacts and temporary files: filesystem storage

### 13.1 Main UI capabilities

1. Drag-and-drop and file-picker upload for all supported formats.
2. Configurable upload limit and clear validation feedback.
3. Job queue and per-stage progress/status.
4. Document list and job history.
5. Markdown preview with table and image rendering.
6. Structured-content inspection.
7. Original page/image view alongside extracted text.
8. Review and correction of uncertain regions.
9. Diagram preview with node/edge details.
10. Extraction report and warnings.
11. Model/engine configuration and availability view.
12. Download Markdown and full result package.
13. Cancel/retry/reprocess controls.
14. Persian RTL and English LTR presentation.

### 13.2 Processing states

At minimum:
- queued
- validating
- profiling
- extracting
- OCR/layout
- vision/diagram
- reconstructing
- quality_check
- exporting
- completed
- completed_with_warnings
- failed
- cancelled

The UI must show meaningful failure messages and retain diagnostic details without exposing sensitive server internals.

## 14. Versioned API and future DocumentIntelligence integration

The API is a product boundary. DocumentIntelligence must interact through this contract rather than importing DIEE internals or sharing its database.

Proposed base path: `/api/v1`

| Endpoint | Purpose |
|---|---|
| `POST /api/v1/jobs` | Upload a file and create an extraction job |
| `GET /api/v1/jobs/{job_id}` | Retrieve job state and progress |
| `POST /api/v1/jobs/{job_id}/cancel` | Request cancellation |
| `POST /api/v1/jobs/{job_id}/reprocess` | Reprocess with selected options |
| `GET /api/v1/jobs/{job_id}/result` | Retrieve result metadata and available artifacts |
| `GET /api/v1/jobs/{job_id}/markdown` | Retrieve Markdown output |
| `GET /api/v1/jobs/{job_id}/structured-content` | Retrieve CDM JSON |
| `GET /api/v1/jobs/{job_id}/report` | Retrieve extraction and QA report |
| `GET /api/v1/jobs/{job_id}/assets/{asset_id}` | Retrieve an output asset |
| `GET /api/v1/engines` | List installed extraction engines |
| `GET /api/v1/models` | List available local models |
| `GET /api/v1/health` | Basic service health |
| `GET /api/v1/capabilities` | Supported formats and capabilities |

API requirements:
- Versioned request/response schemas.
- OpenAPI specification generated and tested.
- Stable job identifiers.
- Explicit error codes and validation messages.
- Configurable authentication for deployment contexts.
- No direct access to internal database tables from clients.
- Result retrieval must be independent of the UI.
- API contract tests and compatibility tests.
- Idempotency support for upload/job creation where practical.

### 14.1 DocumentIntelligence workflow

The intended future workflow is:
1. DocumentIntelligence uploads a source document to DIEE.
2. DIEE processes it and returns Markdown, structured content, metadata, assets and a quality report.
3. DocumentIntelligence stores the result in its temporary processing area.
4. Its semantic models analyze the Markdown and propose title, tags, category and other metadata.
5. The user reviews and approves the extracted content and metadata.
6. Only after approval does DocumentIntelligence move the document and approved metadata into its final archive.

DIEE must not directly write into DocumentIntelligence's archive or make archival decisions.

## 15. Storage and job management

Initial design:
- SQLite for job metadata and local configuration.
- Filesystem for uploads, intermediate artifacts, model-independent results and packaged outputs.
- Per-job isolated working directories.
- Explicit lifecycle for temporary files and completed results.
- Configurable retention policy.
- Stable identifiers and SHA-256 hashes for source and output artifacts.

Storage interfaces should permit later replacement without changing the extraction pipeline. A distributed queue or external database is not required for the initial single-machine product, but the orchestration interface should avoid unnecessary coupling to SQLite.

## 16. Security, privacy and offline requirements

- Enforce a single configurable maximum upload size in backend validation and UI validation.
- Validate file signatures, MIME types and parser compatibility.
- Protect against path traversal, Zip Slip, archive bombs, decompression bombs and malformed container files.
- Never execute macros, scripts, embedded executables or active document content.
- Do not fetch external HTML resources by default.
- Isolate each job's temporary workspace and prevent arbitrary path access.
- Apply time, memory, page-count and decompression limits where appropriate.
- Avoid logging full document contents or sensitive extracted text by default.
- Do not transmit data to cloud services or external telemetry endpoints.
- Make offline operation testable, including with outbound network access blocked.
- Keep secrets out of source control and diagnostic output.
- Treat extracted content and embedded metadata as untrusted input.

## 17. Repository structure

Proposed initial structure (adjust as implementation decisions are validated):

```text
DocumentIntelligenceExtractionEngine/
├── docs/
│   ├── PRODUCT_AND_TECHNICAL_SPECIFICATION.md
│   ├── architecture/
│   ├── api/
│   ├── decisions/
│   └── benchmarks/
├── src/
│   └── diee/
│       ├── api/
│       ├── application/
│       ├── domain/
│       ├── ingestion/
│       ├── formats/
│       ├── pdf/
│       ├── ocr/
│       ├── layout/
│       ├── vision/
│       ├── diagrams/
│       ├── canonical/
│       ├── reconstruction/
│       ├── quality/
│       ├── exporters/
│       ├── model_runtime/
│       ├── storage/
│       └── config/
├── frontend/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── contract/
│   ├── fixtures/
│   └── evaluation/
├── scripts/
│   ├── install/
│   ├── download_models/
│   └── benchmark/
├── model-manifests/
├── packaging/
├── pyproject.toml
├── README.md
├── .gitignore
└── .env.example
```

Model weights, large binaries, model caches, and generated document datasets must not be committed to Git. Keep reproducible scripts and exact model manifests so required assets can be acquired into documented locations before offline use. The application must clearly distinguish missing model assets from extraction failures.

## 18. Implementation phases

The phase numbers in this section define the product roadmap and its
acceptance gates. They do not prescribe the numbering of internal
engineering work packages or task groups; those may be tracked separately
without changing the product roadmap phase definitions.

Phases should be delivered in order, with demonstrable acceptance evidence at each boundary.

| Phase | Scope | Exit evidence |
|---|---|---|
| 0 | Requirements and detailed design | Approved specification, architecture, CDM draft, benchmark plan |
| 1 | Independent application foundation | Runnable local service, configuration, logging, job lifecycle |
| 2 | Ingestion and safe file handling | Format detection, hashing, staging, security tests |
| 3 | PDF intelligence | Digital/scanned/hybrid PDF pipeline with Persian-English evaluation |
| 4 | Office and email | DOCX, XLSX, PPTX, EML/MSG adapters and fixtures |
| 5 | Vision intelligence | Image/figure descriptions with provenance and human review |
| 6 | Diagram intelligence | Structured nodes/edges, direction handling, visual fallback |
| 7 | CDM and semantic reconstruction | Versioned canonical model and source-grounded normalization |
| 8 | Markdown and package export | Valid Markdown, structured JSON, manifest and assets |
| 9 | QA and benchmark | Repeatable metrics, reports, regression corpus |
| 10 | Complete standalone UI | Upload, progress, preview, review and downloads |
| 11 | Security and offline acceptance | Offline test evidence and adversarial file tests |
| 12 | DocumentIntelligence integration | Versioned API contract and integration tests |
| 13 | Packaging and release | Reproducible installation, model provisioning and release documentation |

### 18.1 Development priority

The first quality milestone is a reliable PDF pipeline, especially for Persian and mixed-language documents. Do not broaden format coverage at the expense of a weak PDF foundation. Subsequent work should expand Office/email parsing, visual understanding and diagram reconstruction while preserving the same CDM and quality gates.

## 19. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Persian OCR underperforms despite claimed Arabic support | Dedicated Persian benchmark and model comparison |
| Multi-column reading order is incorrect | Layout-aware extraction, page-level QA and human review |
| Tables lose merged-cell or continuation semantics | Native parsing, structured table representation and visual comparison |
| Vision model hallucinates content | Source-region grounding, explicit uncertainty and evidence retention |
| Diagram edges/directions are ambiguous | Preserve coordinates and crops; allow unknown edges and review |
| Model/runtime compatibility changes | Adapter interfaces, pinned manifests and regression tests |
| Local hardware cannot load all models together | Sequential loading, configurable device placement and resource-aware orchestration |
| Offline setup is incomplete | Preflight checks and network-blocked acceptance tests |
| Malformed documents exploit parsers | Sandboxed workspaces, resource limits and adversarial test files |
| Output becomes difficult for downstream LLM analysis | Stable Markdown conventions, CDM JSON and provenance |
| Vendor/library lock-in | Pluggable engine interfaces and benchmark-based selection |

## 20. Initial Architectural Decisions (Summary)

The following items summarize the initial architectural decisions accepted
for the product baseline. They are summaries in this specification, not
individual ADR documents. The formal decision record is maintained separately
under `docs/decisions/`.

- **Standalone product:** DIEE is independent from DocumentIntelligence.
- **Offline-first:** runtime processing must not require internet or cloud services.
- **Quality-first:** quality and fidelity outrank speed and model compactness.
- **Python backend:** Python is the primary implementation language for extraction and AI workloads.
- **Versioned CDM:** all format adapters normalize into a versioned canonical model.
- **Evidence and provenance:** extracted and inferred content must remain distinguishable and traceable.
- **PDF-first delivery:** PDF quality is the first major product milestone.
- **API integration boundary:** future DocumentIntelligence integration uses a stable versioned API.
- **No model binaries in Git:** model assets are provisioned separately using reproducible manifests/scripts.
- **Human approval remains external:** DIEE extracts; DocumentIntelligence owns classification and final archival approval.

## 21. Definition of Done

A feature is not complete merely because a demo file produces output. Completion requires:
1. A documented capability and known limitations.
2. Unit and integration tests using representative fixtures.
3. Source provenance for extracted content where technically available.
4. Explicit handling of low-confidence or unsupported content.
5. No silent loss of pages, sheets, slides, tables, or assets.
6. Offline execution evidence for the relevant workflow.
7. Structured logs and actionable error reporting without leaking document contents.
8. API/schema compatibility tests where applicable.
9. Quality evaluation against the controlled corpus.
10. User-visible output and review behavior appropriate to the feature.

## 22. Open design items and future validation decisions

These items should be resolved through technical experiments and documented decisions rather than guessed:
- Final PDF parser and OCR engine combination.
- Persian OCR model selection and any specialized fine-tuning strategy.
- Vision-language model selection and quantization/runtime configuration.
- Diagram graph schema and Mermaid export rules.
- Finalize the CDM schema after adapter-level validation and define the migration policy for stable CDM releases.
- Retention and cleanup defaults for source files and job artifacts.
- Authentication and deployment security profile for the API.
- Windows packaging and model provisioning strategy.
- Whether handwriting recognition is part of the initial acceptance scope.
- Exact benchmark corpus composition and annotation protocol.

## 23. Final product rule

DIEE must produce the most faithful, structured, traceable local representation of the source document that the selected engines can support. When evidence is incomplete, it must preserve the evidence and disclose uncertainty. It must never trade correctness for a polished but invented result.

**Project status:** Approved for implementation by the product owner on 2026-12-08. Development proceeds through the defined phases and acceptance gates.
