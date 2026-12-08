# Canonical Document Model (CDM) — Draft

**Schema version:** 1.0.0-draft  
**Status:** Phase 0 design baseline  
**Date:** 2026-12-08

## 1. Design goals

The CDM is a format-neutral, versioned representation of document structure and extraction evidence. It must preserve source-specific coordinates and identifiers, distinguish observed content from normalized values and model interpretations, and allow multiple extraction hypotheses to coexist.

The CDM schema version is independent of the HTTP API version and Markdown export profile.

## 2. Top-level document

A CDM document contains:

- `schema_version`: CDM schema identifier.
- `document_id`: stable identifier for this extraction result.
- `source`: source-file identity, name, media type, detected format, byte size, SHA-256.
- `metadata`: title and source metadata with provenance.
- `elements`: ordered content elements.
- `relationships`: explicit references between elements.
- `assets`: extracted or rendered evidence assets.
- `warnings`: incomplete, uncertain, unsupported, or anomalous content.
- `processing`: timestamps, pipeline version, adapter/model/runtime versions.

## 3. Common element envelope

Every element has:

- `id`: stable within the document.
- `type`: discriminated element type.
- `order`: source reading order when established.
- `parent_id`: optional structural parent.
- `content`: type-specific data.
- `provenance`: source locations and extraction method.
- `confidence`: optional calibrated score and method; absence is not 100%.
- `status`: observed, normalized, interpreted, uncertain, or unreadable.

## 4. Provenance

A provenance record may include:

- source file hash and source identifier;
- page, slide, sheet, message, paragraph, or source object;
- bounding box plus coordinate-system declaration;
- original and normalized text;
- engine name/version and model identifier/revision;
- extraction timestamp;
- language/script estimate;
- related source image or asset;
- extraction method: native, OCR, layout, vision, or model interpretation.

Coordinates must declare their origin and units. Do not mix pixel, point, and normalized coordinate values without an explicit coordinate-system field.

## 5. Initial element types

- document_section, heading, paragraph, text_block, line, span
- table, table_row, table_cell
- list, list_item
- image, figure, caption
- chart, diagram, shape, node, connector, edge
- link, reference, attachment
- annotation, warning, evidence

Type-specific payloads are validated by schema definitions. Unknown future element types must be preserved or rejected explicitly according to compatibility mode; they must never be silently coerced to plain text.

## 6. Evidence and interpretation

Extraction evidence is append-only within a processing run. When two engines disagree, retain both observations with engine provenance and allow a later reconciliation step to select or combine them. Never overwrite original extracted text with normalized or model-generated text.

Each interpretation must identify:
- the evidence elements it relies on;
- the model/engine that produced it;
- whether it is inferred or directly observed;
- uncertainty or unresolved alternatives.

## 7. Relationships

Relationships are first-class objects with stable IDs, relation type, source element, target element, provenance, and confidence. Diagram edges may have unknown direction when arrow direction is not supported by evidence. An unknown endpoint or direction must not be guessed.

## 8. Versioning and compatibility

- Draft schema changes may be breaking before 1.0.0.
- After 1.0.0, use semantic versioning.
- Readers must validate schema version and fail with an actionable compatibility error for unsupported major versions.
- Migrations must be explicit, tested, and loss-aware.
- Exporters declare supported CDM schema versions.

## 9. Next step

Convert this conceptual draft into a machine-validated JSON Schema and typed Python domain models before the first extraction adapter is accepted.
