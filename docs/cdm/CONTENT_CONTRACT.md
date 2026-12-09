# CDM Content Contract

**Status:** Draft\
**Contract version:** 1.0.0-draft\
**Applies to:** Canonical Document Model (CDM)\
**Schema:** [CDM JSON Schema](cdm.schema.json)\
**Python models:** `src/diee/domain/cdm.py`

The semantic contract version and the CDM schema version are coordinated
for each CDM release. They describe different aspects of the same model:
this document defines semantic requirements, while the JSON Schema defines
machine-checkable structural constraints. Neither replaces the other.

---

## 1. Purpose

This document defines the semantic contract for the `content` field
of CDM elements.

The contract ensures that extracted document information remains
traceable, structured, and distinguishable from normalized values
and machine-generated interpretations.

The contract is format-neutral. PDF, Word, Excel, PowerPoint,
images, email, HTML, and other adapters must map their extracted
content into these common structures without discarding source evidence.

## 2. Core principles

1. Raw observations must never be silently overwritten.
2. Normalization must preserve a traceable link to its input.
3. AI interpretations must remain distinguishable from observations.
4. Every derived value should identify its supporting evidence.
5. Missing information must not be fabricated.
6. Unknown relationships must remain unknown.
7. Coordinates must declare their coordinate system.
8. Unsupported element types must not weaken validation of core types.
9. Extraction uncertainty must be represented explicitly.
10. Source-specific identifiers and locations must be preserved whenever available.

## 3. Observation, normalization, and interpretation

CDM distinguishes three semantic layers.

### 3.1 Observed

An observed value is directly obtained from a source or extraction engine.

Examples:

- OCR output from a scanned page.
- Text extracted from a PDF text layer.
- A cell value read from an Excel worksheet.
- A visible label detected in a diagram.
- A chart axis label read from an image.

Observed values represent what the extraction process actually found.
They do not necessarily represent the correct semantic meaning.

Observed values must not be replaced by normalized or interpreted values.

### 3.2 Normalized

A normalized value is derived through a documented transformation
that does not intentionally add semantic information.

Examples:

- Persian digits converted to their standard numeric representation.
- Whitespace normalization.
- Date representation converted to ISO 8601.
- A numeric value parsed from a textual representation.
- A normalized unit representation.

A normalized value must identify:

- Its transformation method.
- The observation or observations from which it was derived.
- Relevant evidence references.
- Any uncertainty introduced by the transformation.

Normalization must not silently correct uncertain OCR output.

### 3.3 Interpreted

An interpretation is a semantic conclusion or hypothesis.

Examples:

- Identifying the likely purpose of a chart.
- Describing a trend in a graph.
- Inferring the role of a diagram shape.
- Classifying a paragraph as a warning or recommendation.
- Suggesting a semantic relationship between two diagram nodes.

An interpretation must identify, when applicable:

- The producing model or engine.
- Its version.
- The interpretation method.
- Supporting evidence.
- Confidence or uncertainty.
- Whether the result is inferred or directly observed.

An interpretation must never be represented as a source observation.

## 4. Reusable value record

Fields that carry meaningful extracted values should use a reusable
value-record concept.

Conceptually:

```json
{
  "observed": [
    {
      "id": "observed-1",
      "value": "۱٬۲۵۰",
      "evidence_ids": ["evidence-12"]
    }
  ],
  "normalized": [
    {
      "id": "normalized-1",
      "value": 1250,
      "method": "persian_digit_normalization",
      "derived_from": ["evidence-12"]
    }
  ],
  "interpretations": []
}
```

This example illustrates the current Draft field names and collection
shapes. The JSON Schema and Python model remain authoritative for exact
field constraints and validation behavior.

### 4.1 Value constraints

- Values may be JSON scalar values: string, number, boolean, or null.
- Structured objects must use the appropriate type-specific payload.
- An absent value is different from an explicitly observed null.
- An empty string is not equivalent to a missing observation.
- Multiple observations may exist for the same logical field.
- Multiple interpretations may coexist.
- A normalized value must not erase its source observation.

### 4.2 Provenance and evidence

Evidence references identify the source material supporting a value.

Field-level evidence is important for structures such as:

- Individual table cells.
- Chart data points.
- Diagram labels.
- Individual shape properties.
- OCR-recognized text segments.

Element-level provenance remains useful for the overall element.
Field-level provenance should be used where a field has a distinct source
location or extraction history.

The implementation must avoid duplicating identical provenance records
without a semantic reason.

## 5. Content discriminator

The `content` object must contain a discriminator named `kind`.

Initial supported values:

- `text`
- `list`
- `list_item`
- `table`
- `table_row`
- `table_cell`
- `image`
- `chart`
- `diagram`
- `shape`
- `node`
- `connector`
- `edge`
- `evidence`
- `generic`

The discriminator identifies the payload structure, not necessarily
the exact `ElementType` value.

### 5.1 Element type mapping

| ElementType | Content kind |
|---|---|
| heading | text |
| paragraph | text |
| text_block | text |
| line | text |
| span | text |
| caption | text |
| list | list |
| list_item | list_item |
| table | table |
| table_row | table_row |
| table_cell | table_cell |
| image | image |
| figure | image |
| chart | chart |
| diagram | diagram |
| shape | shape |
| node | node |
| connector | connector |
| edge | edge |
| evidence | evidence |
| document_section | generic |
| link | generic |
| reference | generic |
| attachment | generic |
| annotation | generic |
| warning | generic |

The mapping must be enforced by model validation.
A mismatch between `ElementType` and `content.kind` is invalid.

## 6. Text payload

Text elements use `kind: text`.

The payload should support:

- Observed text.
- Normalized text.
- Multiple text segments.
- Language and script metadata when available.
- Reading order.
- Text direction when known.
- Evidence references.
- Field-level provenance where necessary.

A text segment may represent a line, span, word, or other meaningful
subdivision, depending on the extraction adapter.

The system must preserve the distinction between:

- Original source text.
- OCR output.
- Normalized text.
- Model-generated descriptions or corrections.

A model-generated correction must never be substituted for OCR output.

## 7. List payloads

A list element uses `kind: list`.

It should represent:

- Ordered or unordered list semantics when known.
- Child list-item references or a consistent nested representation.
- Source order.
- Evidence supporting detected list structure.

A list item uses `kind: list_item`.

It should support:

- Its textual value.
- Its ordinal or source order where available.
- Nested list references where applicable.
- Evidence and provenance.

The extraction engine must not invent list numbering or hierarchy
when the source does not support it.

## 8. Table payloads

A table uses `kind: table`.

The table structure must preserve:

- Row and column dimensions where known.
- Source order.
- Header information.
- Row and column references.
- Merged-cell information.
- Table-level provenance.
- Evidence supporting detected structure.

The preferred canonical hierarchy is:

`table -> table_row -> table_cell`

A table row uses `kind: table_row`.

A table cell uses `kind: table_cell`.

Each cell's `row_index` must match the `row_index` of its owning
`TableRowPayload`. When table dimensions are declared, row indexes and
merged-cell extents must remain within the declared `row_count` and
`column_count`.

A cell should support:

- Row index.
- Column index.
- Row span.
- Column span.
- Header designation where known.
- Observed value.
- Normalized value.
- Evidence references.
- Cell-level provenance.
- Missing or unreadable state where appropriate.

### 8.1 Missing and empty cells

The model must distinguish:

- A cell that exists and is empty.
- A cell that exists but could not be read.
- A cell whose location is known but whose value is unavailable.
- A cell that is absent from the source structure.

Missing cells must not be filled with inferred values.

### 8.2 Merged cells

Merged cells must preserve their original span information.

The engine must not duplicate a merged-cell value into every covered
grid position as if those positions contained independent source values.

Any derived grid representation must remain traceable to the original cell.

### 8.3 Table interpretation

Header inference and semantic column interpretation are interpretations,
not observations.

For example, identifying a column as "account balance" based on its
values must be represented as an interpretation unless the source
explicitly identifies it.

## 9. Chart payload

A chart uses `kind: chart`.

The payload should support:

- Chart type.
- Observed title.
- Axis definitions.
- Axis labels.
- Units.
- Series.
- Data points.
- Raw labels.
- Parsed or normalized values.
- Legend information.
- Evidence references.
- Uncertainty and extraction warnings.

A series should preserve its source identity and order where available.

A data point should preserve:

- Its observed label.
- Its observed value.
- Its normalized value, if safely derivable.
- Its series reference.
- Evidence and provenance.

### 9.1 Chart extraction rules

- A visually estimated value must not be represented as an exact observed value.
- An unreadable label must remain unreadable or uncertain.
- Missing data points must not be fabricated.
- A trend description is an interpretation.
- Unit conversion must identify the conversion method.
- Axis scale and coordinate interpretation must be preserved when known.

### 9.2 Structural reference uniqueness and identifier scope

References stored in a single structural collection must be unique within
that collection. Duplicate references are invalid and must be rejected.

This rule applies to:

- `ListPayload.item_ids`
- `ListItemPayload.child_item_ids`
- `TablePayload.row_ids`
- `TableRowPayload.cell_ids`
- `ImagePayload.caption_element_ids`
- `DiagramPayload.child_element_ids`

This is a per-collection rule, not a global ownership restriction.
The same element may be referenced by more than one independent structure
unless a specific payload contract explicitly prohibits that reuse.

The general `Element.parent_id` hierarchy is independent of payload-specific
membership references. Implementations must not infer one relationship from
the other or require them to be identical.

Chart identifier scopes are local:

- Axis identifiers are unique within one chart.
- Series identifiers are unique within one chart.
- Data-point identifiers are unique within one series.

Chart-local identifiers must not be treated as document-wide element IDs.
References to chart axes and series are resolved within their owning chart.

Value-record identifiers and document element identifiers retain their
separate document-level uniqueness rules.

## 10. Diagram payload

A diagram uses `kind: diagram`.

The diagram is a container for visually detected structures.

It should support:

- Diagram type when identifiable.
- Title and labels.
- Coordinate system.
- Canvas dimensions when available.
- Child shape, node, connector, and edge references.
- Evidence and provenance.

### 10.1 Shapes

A shape uses `kind: shape`.

It should preserve:

- Shape type when recognized.
- Bounding geometry.
- Rotation when available.
- Fill and border properties when useful.
- Text contained in the shape.
- Source object identifiers.
- Evidence and provenance.

### 10.2 Nodes

A node uses `kind: node`.

It represents a detected diagram node or logical visual object.

It should preserve:

- Visible label.
- Geometry.
- Source order.
- Shape reference where applicable.
- Evidence supporting node detection.

### 10.3 Connectors and edges

A connector or edge represents a visually detected connection.

It should preserve:

- Start and end coordinates when available.
- Arrowhead information.
- Line style.
- Direction as visually observed.
- Endpoint references when confidently detected.
- Evidence and uncertainty.

A visual connector is not automatically a semantic relationship.

## 11. Visual connections versus semantic relationships

CDM must distinguish two concepts.

### Visual connection

A connector or edge represents a visible line, arrow, or connection
in the source document.

It records what is visually present.

### Semantic relationship

A CDM `Relationship` represents a meaningful relation between elements.

Examples:

- Depends on.
- Contains.
- References.
- Leads to.
- Is a version of.
- Is associated with.

A visual arrow may support a semantic relationship, but it does not
prove the relationship's meaning.

Semantic relationships must preserve:

- Source element.
- Target element.
- Relationship type.
- Direction.
- Observed, inferred, or uncertain status.
- Supporting evidence.
- Provenance.
- Confidence where available.

If direction or meaning cannot be established, it must remain unknown.

## 12. Image payload

An image uses `kind: image`.

It should preserve:

- Source asset reference.
- Image dimensions when available.
- Bounding box in the source document.
- Alternative or extracted text when present.
- Caption references.
- Evidence and provenance.

A generated visual description must be represented as an interpretation,
not as observed text from the image.

## 13. Evidence payload

An evidence element uses `kind: evidence`.

Evidence is a first-class CDM element and must not be treated as disposable
debug information.

It should preserve:

- Evidence type.
- Raw observed content or reference to an asset.
- Source location.
- Extraction engine and method.
- Timestamp when available.
- Relevant source identifiers.
- Integrity information when applicable.

Evidence references must resolve to valid evidence elements.

Evidence should remain immutable within a processing result.
Corrections or new extraction hypotheses should be represented as new
records rather than destructive edits to prior observations.

## 14. Generic payload

`kind: generic` is reserved for element types that do not yet have
a specialized content contract.

The current GenericPayload envelope contains:

- A non-empty extension identifier (`extension_id`).
- An extension data object (`data`).
- Evidence references (`evidence_ids`).

The envelope rejects unknown sibling properties. However, `data` is
currently a free-form JSON object. Its internal keys and values are not
validated against an extension-specific schema, and the current
implementation does not resolve `extension_id` through an extension
registry.

Consumers must not treat this free-form extension data as equivalent
to a specialized, strongly typed CDM payload.

Generic payloads must not be used as a shortcut for core structures
such as text, tables, charts, diagrams, or evidence.

Future extension contracts should define their own schemas and
validation rules without weakening validation of the core payloads.
## 15. Confidence and uncertainty

Confidence is optional.

The absence of confidence must not be interpreted as a score of 1.0.

Confidence values, when supplied, must be within the range 0 to 1.

A confidence score must identify its method or calibration context
where available.

Uncertainty may apply independently to:

- Text recognition.
- Layout detection.
- Table structure.
- Cell value extraction.
- Chart data extraction.
- Diagram shape detection.
- Connector endpoint detection.
- Semantic interpretation.

A single element-level confidence value must not conceal materially
different confidence levels for its individual fields.

## 16. Coordinate systems

Any bounding geometry must identify its coordinate system.

The contract must not mix:

- Page coordinates.
- Image pixel coordinates.
- Normalized coordinates.
- Slide coordinates.
- Spreadsheet cell coordinates.

A coordinate conversion must be explicit and traceable.

Coordinate origin, units, page dimensions, and orientation should be
preserved whenever available.

## 17. Validation requirements

The Python models and JSON Schema jointly enforce the CDM validation
contract. Their responsibilities must be distinguished according to
the constraints each validator can express.

JSON Schema enforces structural and local constraints, including:

1. Required fields and discriminators.
2. Valid discriminator values and ElementType-to-kind compatibility.
3. Type-specific payload structure.
4. Required fields, nullability, enums and local field constraints.
5. Numeric bounds, non-negative table indexes and positive cell spans.
6. Safe relative asset-path syntax.
7. Unknown-property restrictions for typed payloads, except where
   extension data is explicitly permitted.

The current schema does not compare table row and column indexes against
the dimensions declared by a TablePayload, nor does it validate merged
cell extents against those dimensions.

Cross-element and document-level constraints are enforced by the
Python CanonicalDocument model. These include:

- Parent, list, table and image-caption references.
- Existence and type of referenced document elements.
- Evidence references and asset references.
- Provenance asset references.
- Table row indexes, cell-to-row ownership, and merged-cell extents
  against declared table dimensions when those dimensions are available.
- Chart axis references and chart-local identifier uniqueness.
- Chart X/Y axis dimension compatibility.
- Diagram membership, visual-child references and endpoint integrity.
- Node-to-shape references and diagram membership consistency.
- Coordinate-system consistency for diagram-local geometry.
- Value-record identifier uniqueness and derivation references.
- Value derivation cycle detection and document hierarchy integrity.
- Relationship endpoints and warning element references.

A successful JSON Schema validation alone is not sufficient to establish
full CDM document integrity. Consumers requiring a fully validated CDM
document must also run Python document-level validation.

Pydantic and JSON Schema must agree on required fields, nullability,
enums and equivalent local field constraints. The current tests provide
targeted parity checks; they should not be interpreted as exhaustive,
automatic proof of parity for every field.
## 18. Schema evolution

The content contract is versioned with CDM.

Changes must be classified as:

- Additive and backward-compatible.
- Restrictive and potentially breaking.
- Semantic changes requiring migration.
- Deprecated fields retained for compatibility.

A schema change must include:

- Updated JSON Schema.
- Updated Pydantic models.
- Positive and negative tests.
- Schema validation tests.
- Compatibility or migration notes where necessary.

No silent reinterpretation of previously stored observations is allowed.

## 19. Implementation order

Implementation should proceed in this order:

1. Reusable value and evidence references.
2. Text and list payloads.
3. Table, row, and cell payloads.
4. Image and evidence payloads.
5. Chart payloads.
6. Diagram, shape, node, connector, and edge payloads.
7. Generic payload and extension rules.
8. Cross-element validation.
9. Full Pydantic and JSON Schema parity tests.
10. Adapter integration tests.

The implementation must preserve existing CDM document-level invariants.

## 20. Acceptance criteria

The content contract is ready for adapter integration only when:

- Every core element type has a defined payload.
- Observed, normalized, and interpreted values are distinguishable.
- Evidence is traceable at the appropriate field level.
- Tables preserve cell structure and merged-cell semantics.
- Charts preserve observed data separately from inferred descriptions.
- Diagrams preserve visual geometry separately from semantic relations.
- Invalid type/kind combinations are rejected.
- Pydantic and JSON Schema validation agree on supported constraints.
- Tests cover both valid and invalid payloads.
- Existing document-level CDM tests continue to pass.

## Implementation status (CDM model/schema snapshot — 2026-12-09)

The current Python CDM model and versioned JSON Schema implement
specialized payload models for:

- Text: `heading`, `paragraph`, `text_block`, `line`, `span`, `caption`.
- Lists: `list`, `list_item`.
- Tables: `table`, `table_row`, `table_cell`.
- Images: `image`, `figure`.
- Evidence: `evidence`.
- Charts: typed axes, series, data points and value records.
- Diagrams: diagram containers and typed child references.
- Visual components: `shape`, `node`, `connector`, `edge`.

The following element types currently use GenericPayload:

`document_section`, `link`, `reference`, `attachment`, `annotation`,
`warning`.

GenericPayload currently has a constrained outer envelope but free-form
extension data. It is not yet an extension-specific typed contract.

The Python model enforces ElementType-to-content-kind compatibility.
The JSON Schema independently enforces the corresponding compatibility
rules and supported structural constraints.

The Python document model additionally validates cross-element integrity,
including:

- Parent, list, table and image-caption references.
- Chart axis references and chart-local identifier uniqueness.
- Chart X/Y axis dimension compatibility.
- Diagram visual-child references and membership constraints.
- Node-to-shape references.
- Connector and edge endpoints.
- Evidence and asset references.
- Value-record identifiers and derivation references.
- Provenance asset references.
- Document hierarchy integrity and cycle detection.

Visual connectors and edges remain distinct from semantic relationships.
Unknown endpoints and directions are preserved as unknown rather than inferred.

Table row indexes are checked against declared `row_count` when present.
Each cell's row index must match its owning row. Cell row and column extents
are checked against declared `row_count` and `column_count` when those
dimensions are present. These cross-element constraints are enforced by the
Python `CanonicalDocument` validator; JSON Schema continues to enforce
local scalar constraints.

The schema generator is `scripts/generate_cdm_schema.py`. In addition to
generating the Pydantic-derived schema, it adds explicit JSON Schema
constraints for TableCell and Evidence payload rules that mirror the
corresponding Pydantic validators.

The current test suite provides broad unit coverage and targeted
Pydantic/JSON Schema parity checks. Full adapter-level validation against
real document formats remains future work.

The overall contract remains Draft. This status records implemented
scope and known limitations; it does not declare CDM 1.0 final.

## Collection nullability

All collection-valued fields in the CDM are non-nullable. This rule
applies to both arrays and mappings (objects).

- An empty array (`[]`) means that no members are recorded in that collection.
- An empty mapping (`{}`) means that no key/value entries are recorded.
- A non-empty array or mapping contains the members or entries recorded.
- `null` is not valid for a collection-valued field.
- A collection-valued property may be omitted when its schema definition
  does not mark it as required. If present, it must be a non-null array or
  mapping of the declared type.
- A required collection-valued property must be present; use an empty
  collection when it contains no recorded members or entries.
- Optional single values may use `null` when unavailable, unknown, or not
  applicable, as defined by that field's semantics.

An empty collection does not prove that the source document contains no
corresponding information. It means only that no members or entries were
recorded in the current CDM output.

This rule applies consistently to evidence references, provenance records,
relationships, chart and diagram collections, processing version maps,
runtime metadata, document metadata, and all future collection fields.
Implementations must use empty arrays or mappings for absent collection
members and must not use `null` as an alternative representation.

The rule does not remove nullability from optional scalar or object fields.



## Diagram membership and coordinate integrity

Diagram membership is represented explicitly by `DiagramPayload.child_element_ids`.
It is independent of the general element `parent_id` hierarchy. Implementations
must not infer diagram membership from `parent_id`, or infer parent-child
hierarchy from diagram membership.

A visual element (`shape`, `node`, `connector`, or `edge`) may be listed as a
child of at most one diagram. Visual elements not assigned to a diagram remain
valid; incomplete extraction must not be repaired by inventing membership.

When a node references a shape and the node belongs to a diagram, the referenced
shape must belong to that same diagram. When a connector or edge belongs to a
diagram, every known endpoint must be a member of that diagram. Unknown
endpoints remain unknown and are represented as `null`; they must not be
inferred from proximity or visual appearance alone.

The coordinate system declared by a diagram is the local coordinate system for
its child geometry: shape and node bounding boxes, and connector and edge
points. When present, these coordinates must use the diagram's declared
coordinate-system identifier. No implicit coordinate conversion is permitted.
A future explicit transform model may describe conversions, but until then a
mismatch is invalid.

Provenance bounding boxes describe locations in the source document and are
independent of diagram-local geometry. They may therefore use a different
coordinate system and must not be compared to the diagram coordinate system.

Visual connectors and edges remain separate from semantic `Relationship`
records. Diagram membership, endpoint references, and visual direction do not
automatically establish a semantic relationship.
