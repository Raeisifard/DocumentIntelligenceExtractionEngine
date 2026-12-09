"""Typed, evidence-preserving Canonical Document Model (CDM)."""

from __future__ import annotations

from enum import StrEnum
from pathlib import PureWindowsPath
from typing import Annotated, Any, Literal

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)

CDM_SCHEMA_VERSION = "1.0.0-draft"

ASSET_PATH_PATTERN = (
    r"^(?!/)(?![A-Za-z]:)(?!.*\\)"
    r"(?!.*(?:^|/)\.{1,2}(?:/|$))(?!.*//)(?!.*\/$).+$"
)

JsonScalar = str | int | float | bool | None


class CDMModel(BaseModel):
    """Base configuration shared by all CDM models."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True, allow_inf_nan=False)


class ElementType(StrEnum):
    DOCUMENT_SECTION = "document_section"
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    TEXT_BLOCK = "text_block"
    LINE = "line"
    SPAN = "span"
    TABLE = "table"
    TABLE_ROW = "table_row"
    TABLE_CELL = "table_cell"
    LIST = "list"
    LIST_ITEM = "list_item"
    IMAGE = "image"
    FIGURE = "figure"
    CAPTION = "caption"
    CHART = "chart"
    DIAGRAM = "diagram"
    SHAPE = "shape"
    NODE = "node"
    CONNECTOR = "connector"
    EDGE = "edge"
    LINK = "link"
    REFERENCE = "reference"
    ATTACHMENT = "attachment"
    ANNOTATION = "annotation"
    WARNING = "warning"
    EVIDENCE = "evidence"


class ElementStatus(StrEnum):
    OBSERVED = "observed"
    NORMALIZED = "normalized"
    INTERPRETED = "interpreted"
    UNCERTAIN = "uncertain"
    UNREADABLE = "unreadable"


class ExtractionMethod(StrEnum):
    NATIVE = "native"
    OCR = "ocr"
    LAYOUT = "layout"
    VISION = "vision"
    MODEL_INTERPRETATION = "model_interpretation"
    MANUAL = "manual"


class RelationshipDirection(StrEnum):
    FORWARD = "forward"
    REVERSE = "reverse"
    BIDIRECTIONAL = "bidirectional"
    UNKNOWN = "unknown"
    NOT_APPLICABLE = "not_applicable"


class RelationshipStatus(StrEnum):
    OBSERVED = "observed"
    INFERRED = "inferred"
    UNCERTAIN = "uncertain"


class AssetRole(StrEnum):
    SOURCE_IMAGE = "source_image"
    PAGE_RENDER = "page_render"
    TABLE_RENDER = "table_render"
    DIAGRAM_CROP = "diagram_crop"
    EXTRACTED_IMAGE = "extracted_image"
    OTHER = "other"


class WarningSeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"


class CellState(StrEnum):
    PRESENT = "present"
    EMPTY = "empty"
    UNREADABLE = "unreadable"
    VALUE_UNAVAILABLE = "value_unavailable"


class Source(CDMModel):
    source_id: str | None = None
    file_name: str = Field(min_length=1)
    media_type: str | None = None
    detected_format: str = Field(min_length=1)
    size_bytes: int = Field(ge=0)
    sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")


class BoundingBox(CDMModel):
    x: float
    y: float
    width: float = Field(ge=0)
    height: float = Field(ge=0)
    coordinate_system: str = Field(min_length=1)


class Provenance(CDMModel):
    source_id: str | None = None
    page_number: int | None = Field(default=None, ge=1)
    slide_number: int | None = Field(default=None, ge=1)
    sheet_name: str | None = None
    message_id: str | None = None
    object_id: str | None = None
    bounding_box: BoundingBox | None = None
    engine: str | None = None
    engine_version: str | None = None
    model_id: str | None = None
    extracted_at: AwareDatetime | None = None
    method: ExtractionMethod | None = None
    source_asset_id: str | None = None


class Confidence(CDMModel):
    score: float = Field(ge=0, le=1)
    method: str = Field(min_length=1)
    calibrated: bool | None = None


class ObservedValue(CDMModel):
    id: str = Field(min_length=1)
    value: JsonScalar
    evidence_ids: list[str] = Field(default_factory=list)
    provenance: list[Provenance] = Field(default_factory=list)


class NormalizedValue(CDMModel):
    id: str = Field(min_length=1)
    value: JsonScalar
    method: str = Field(min_length=1)
    derived_from: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    provenance: list[Provenance] = Field(default_factory=list)


class Interpretation(CDMModel):
    id: str = Field(min_length=1)
    value: JsonScalar
    method: str = Field(min_length=1)
    engine: str | None = None
    model_id: str | None = None
    confidence: Confidence | None = None
    derived_from: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)
    provenance: list[Provenance] = Field(default_factory=list)


class ValueRecord(CDMModel):
    """Independent observations, transformations and interpretations."""

    observed: list[ObservedValue] = Field(default_factory=list)
    normalized: list[NormalizedValue] = Field(default_factory=list)
    interpretations: list[Interpretation] = Field(default_factory=list)


class TextSegment(CDMModel):
    order: int = Field(ge=0)
    value: ValueRecord
    provenance: list[Provenance] = Field(default_factory=list)


class TextPayload(CDMModel):
    kind: Literal["text"]
    value: ValueRecord
    segments: list[TextSegment] = Field(default_factory=list)
    language: str | None = None
    direction: Literal["ltr", "rtl", "unknown"] | None = None
    reading_order: int | None = Field(default=None, ge=0)


class ListPayload(CDMModel):
    kind: Literal["list"]
    ordered: bool | None = None
    item_ids: list[str] = Field(default_factory=list)


class ListItemPayload(CDMModel):
    kind: Literal["list_item"]
    value: ValueRecord
    ordinal: int | None = Field(default=None, ge=1)
    child_item_ids: list[str] = Field(default_factory=list)


class TablePayload(CDMModel):
    kind: Literal["table"]
    row_ids: list[str] = Field(default_factory=list)
    row_count: int | None = Field(default=None, ge=0)
    column_count: int | None = Field(default=None, ge=0)
    title: ValueRecord | None = None


class TableRowPayload(CDMModel):
    kind: Literal["table_row"]
    row_index: int = Field(ge=0)
    cell_ids: list[str] = Field(default_factory=list)


class TableCellPayload(CDMModel):
    kind: Literal["table_cell"]
    row_index: int = Field(ge=0)
    column_index: int = Field(ge=0)
    row_span: int = Field(default=1, ge=1)
    column_span: int = Field(default=1, ge=1)
    is_header: bool | None = None
    state: CellState = CellState.PRESENT
    value: ValueRecord | None = None

    @model_validator(mode="after")
    def validate_cell_state(self) -> TableCellPayload:
        if self.state == CellState.PRESENT and self.value is None:
            raise ValueError("A present table cell requires a value record")

        if self.state in {CellState.UNREADABLE, CellState.VALUE_UNAVAILABLE}:
            if self.value is not None:
                raise ValueError("Unreadable or unavailable cells must not contain a value")

        if self.state == CellState.EMPTY and self.value is not None:
            values = [item.value for item in self.value.observed]
            if any(value != "" for value in values):
                raise ValueError("An empty cell can only contain empty observations")

        return self


class ImagePayload(CDMModel):
    kind: Literal["image"]
    asset_id: str = Field(min_length=1)
    width: int | None = Field(default=None, ge=0)
    height: int | None = Field(default=None, ge=0)
    alt_text: ValueRecord | None = None
    caption_element_ids: list[str] = Field(default_factory=list)


class EvidencePayload(CDMModel):
    kind: Literal["evidence"]
    evidence_type: str = Field(min_length=1)
    raw_value: JsonScalar = None
    asset_id: str | None = None

    @model_validator(mode="after")
    def validate_evidence_source(self) -> EvidencePayload:
        if self.raw_value is None and self.asset_id is None:
            raise ValueError("Evidence requires raw_value or asset_id")
        return self


class ChartAxis(CDMModel):
    id: str = Field(min_length=1)
    dimension: Literal["x", "y", "z", "category", "value", "other"]
    label: ValueRecord | None = None
    unit: ValueRecord | None = None
    scale: Literal["linear", "logarithmic", "category", "time", "unknown"] = "unknown"
    minimum: ValueRecord | None = None
    maximum: ValueRecord | None = None


class ChartDataPoint(CDMModel):
    id: str = Field(min_length=1)
    order: int = Field(ge=0)
    label: ValueRecord | None = None
    value: ValueRecord
    source_object_id: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)
    provenance: list[Provenance] = Field(default_factory=list)


class ChartSeries(CDMModel):
    id: str = Field(min_length=1)
    order: int = Field(ge=0)
    label: ValueRecord | None = None
    legend: ValueRecord | None = None
    source_object_id: str | None = None
    x_axis_id: str | None = None
    y_axis_id: str | None = None
    data_points: list[ChartDataPoint] = Field(default_factory=list)


class ChartPayload(CDMModel):
    kind: Literal["chart"]
    chart_type: str = Field(min_length=1)
    title: ValueRecord | None = None
    axes: list[ChartAxis] = Field(default_factory=list)
    series: list[ChartSeries] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)


class CoordinatePoint(CDMModel):
    x: float
    y: float
    coordinate_system: str = Field(min_length=1)


class DiagramPayload(CDMModel):
    kind: Literal["diagram"]
    diagram_type: str = Field(min_length=1)
    title: ValueRecord | None = None
    coordinate_system: str = Field(min_length=1)
    canvas_width: float | None = Field(default=None, ge=0)
    canvas_height: float | None = Field(default=None, ge=0)
    child_element_ids: list[str] = Field(default_factory=list)
    evidence_ids: list[str] = Field(default_factory=list)


class ShapePayload(CDMModel):
    kind: Literal["shape"]
    shape_type: str = Field(min_length=1)
    geometry: BoundingBox | None = None
    rotation_degrees: float | None = None
    fill_color: str | None = None
    border_color: str | None = None
    border_width: float | None = Field(default=None, ge=0)
    border_style: str | None = None
    text: ValueRecord | None = None
    source_object_id: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)


class NodePayload(CDMModel):
    kind: Literal["node"]
    label: ValueRecord | None = None
    geometry: BoundingBox | None = None
    source_order: int | None = Field(default=None, ge=0)
    shape_element_id: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)


class VisualConnectionBase(CDMModel):
    points: list[CoordinatePoint] = Field(default_factory=list)
    start_element_id: str | None = None
    end_element_id: str | None = None
    start_arrowhead: str | None = None
    end_arrowhead: str | None = None
    line_style: str | None = None
    visual_direction: Literal["forward", "reverse", "bidirectional", "unknown"] = "unknown"
    source_object_id: str | None = None
    evidence_ids: list[str] = Field(default_factory=list)
    provenance: list[Provenance] = Field(default_factory=list)


class ConnectorPayload(VisualConnectionBase):
    kind: Literal["connector"]


class EdgePayload(VisualConnectionBase):
    kind: Literal["edge"]


class GenericPayload(CDMModel):
    """Constrained extension payload for not-yet-specialized element types."""

    kind: Literal["generic"]
    extension_id: str = Field(min_length=1)
    data: dict[str, Any] = Field(default_factory=dict)
    evidence_ids: list[str] = Field(default_factory=list)


ContentPayload = Annotated[
    TextPayload
    | ListPayload
    | ListItemPayload
    | TablePayload
    | TableRowPayload
    | TableCellPayload
    | ImagePayload
    | EvidencePayload
    | ChartPayload
    | DiagramPayload
    | ShapePayload
    | NodePayload
    | ConnectorPayload
    | EdgePayload
    | GenericPayload,
    Field(discriminator="kind"),
]


_ELEMENT_CONTENT_KIND: dict[ElementType, str] = {
    ElementType.HEADING: "text",
    ElementType.PARAGRAPH: "text",
    ElementType.TEXT_BLOCK: "text",
    ElementType.LINE: "text",
    ElementType.SPAN: "text",
    ElementType.CAPTION: "text",
    ElementType.LIST: "list",
    ElementType.LIST_ITEM: "list_item",
    ElementType.TABLE: "table",
    ElementType.TABLE_ROW: "table_row",
    ElementType.TABLE_CELL: "table_cell",
    ElementType.IMAGE: "image",
    ElementType.FIGURE: "image",
    ElementType.EVIDENCE: "evidence",
    ElementType.CHART: "chart",
    ElementType.DIAGRAM: "diagram",
    ElementType.SHAPE: "shape",
    ElementType.NODE: "node",
    ElementType.CONNECTOR: "connector",
    ElementType.EDGE: "edge",
    ElementType.DOCUMENT_SECTION: "generic",
    ElementType.LINK: "generic",
    ElementType.REFERENCE: "generic",
    ElementType.ATTACHMENT: "generic",
    ElementType.ANNOTATION: "generic",
    ElementType.WARNING: "generic",
}


class Element(CDMModel):
    id: str = Field(min_length=1)
    type: ElementType
    order: int = Field(ge=0)
    parent_id: str | None = None
    status: ElementStatus
    content: ContentPayload
    provenance: list[Provenance]
    confidence: Confidence | None = None
    evidence_ids: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_content_kind(self) -> Element:
        expected = _ELEMENT_CONTENT_KIND[self.type]
        if self.content.kind != expected:
            raise ValueError(
                f"Element type '{self.type.value}' requires content kind "
                f"'{expected}', not '{self.content.kind}'"
            )
        return self


class Relationship(CDMModel):
    id: str = Field(min_length=1)
    type: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    target_id: str = Field(min_length=1)
    direction: RelationshipDirection
    status: RelationshipStatus
    provenance: list[Provenance] = Field(default_factory=list)
    confidence: float | None = Field(default=None, ge=0, le=1)


class Asset(CDMModel):
    id: str = Field(min_length=1)
    relative_path: str = Field(min_length=1, json_schema_extra={"pattern": ASSET_PATH_PATTERN})
    media_type: str = Field(min_length=1)
    sha256: str = Field(pattern=r"^[a-fA-F0-9]{64}$")
    role: AssetRole

    @model_validator(mode="after")
    def validate_relative_path(self) -> Asset:
        """Require a canonical, safe, relative POSIX asset path."""
        path = self.relative_path
        windows_path = PureWindowsPath(path)
        segments = path.split("/")

        if (
            path.startswith("/")
            or windows_path.is_absolute()
            or bool(windows_path.drive)
            or "\\" in path
            or any(segment in {"", ".", ".."} for segment in segments)
        ):
            raise ValueError("Asset relative_path must be a safe relative POSIX path")

        return self


class CDMWarning(CDMModel):
    code: str = Field(min_length=1)
    message: str = Field(min_length=1)
    severity: WarningSeverity
    element_id: str | None = None
    provenance: Provenance | None = None


class Processing(CDMModel):
    pipeline_version: str = Field(min_length=1)
    started_at: AwareDatetime
    completed_at: AwareDatetime | None = None
    engine_versions: dict[str, str] = Field(default_factory=dict)
    model_versions: dict[str, str] = Field(default_factory=dict)
    runtime: dict[str, Any] = Field(default_factory=dict)


def _ensure_unique(values: list[str], label: str) -> None:
    if len(values) != len(set(values)):
        raise ValueError(f"Duplicate {label} identifiers are not allowed")


def _iter_value_records(payload: ContentPayload) -> list[ValueRecord]:
    records: list[ValueRecord] = []

    if isinstance(payload, TextPayload):
        records.extend([payload.value, *(segment.value for segment in payload.segments)])
    elif isinstance(payload, ListItemPayload):
        records.append(payload.value)
    elif isinstance(payload, TablePayload):
        if payload.title is not None:
            records.append(payload.title)
    elif isinstance(payload, TableCellPayload):
        if payload.value is not None:
            records.append(payload.value)
    elif isinstance(payload, ImagePayload):
        if payload.alt_text is not None:
            records.append(payload.alt_text)
    elif isinstance(payload, ChartPayload):
        if payload.title is not None:
            records.append(payload.title)
        for axis in payload.axes:
            records.extend(
                value
                for value in (axis.label, axis.unit, axis.minimum, axis.maximum)
                if value is not None
            )
        for series in payload.series:
            if series.label is not None:
                records.append(series.label)
            if series.legend is not None:
                records.append(series.legend)
            for point in series.data_points:
                if point.label is not None:
                    records.append(point.label)
                records.append(point.value)
    elif isinstance(payload, DiagramPayload):
        if payload.title is not None:
            records.append(payload.title)
    elif isinstance(payload, ShapePayload):
        if payload.text is not None:
            records.append(payload.text)
    elif isinstance(payload, NodePayload):
        if payload.label is not None:
            records.append(payload.label)

    return records


def _iter_record_items(
    record: ValueRecord,
) -> list[ObservedValue | NormalizedValue | Interpretation]:
    return [*record.observed, *record.normalized, *record.interpretations]


class CanonicalDocument(CDMModel):
    """Complete CDM document with cross-reference integrity validation."""

    schema_version: Literal["1.0.0-draft"]
    document_id: str = Field(min_length=1)
    source: Source
    metadata: dict[str, Any] = Field(default_factory=dict)
    elements: list[Element]
    relationships: list[Relationship]
    assets: list[Asset]
    warnings: list[CDMWarning]
    processing: Processing

    @model_validator(mode="after")
    def validate_document_integrity(self) -> CanonicalDocument:
        element_ids = [element.id for element in self.elements]
        relationship_ids = [item.id for item in self.relationships]
        asset_ids = [item.id for item in self.assets]

        _ensure_unique(element_ids, "element")
        _ensure_unique(relationship_ids, "relationship")
        _ensure_unique(asset_ids, "asset")

        elements_by_id = {element.id: element for element in self.elements}
        element_id_set = set(element_ids)
        asset_id_set = set(asset_ids)
        evidence_id_set = {item.id for item in self.elements if item.type == ElementType.EVIDENCE}

        record_ids: set[str] = set()
        records: list[ValueRecord] = []

        for element in self.elements:
            if element.parent_id is not None:
                if element.parent_id not in element_id_set:
                    raise ValueError(
                        f"Element '{element.id}' references unknown parent '{element.parent_id}'"
                    )
                if element.parent_id == element.id:
                    raise ValueError(f"Element '{element.id}' cannot be its own parent")

            for evidence_id in element.evidence_ids:
                if evidence_id not in evidence_id_set:
                    raise ValueError(
                        f"Element '{element.id}' references invalid evidence '{evidence_id}'"
                    )

            payload = element.content

            for record in _iter_value_records(payload):
                records.append(record)
                for item in _iter_record_items(record):
                    if item.id in record_ids:
                        raise ValueError(f"Duplicate value record identifier '{item.id}'")
                    record_ids.add(item.id)
                    for evidence_id in item.evidence_ids:
                        if evidence_id not in evidence_id_set:
                            raise ValueError(
                                f"Value record '{item.id}' references invalid "
                                f"evidence '{evidence_id}'"
                            )
                    for provenance in item.provenance:
                        self._validate_provenance(provenance, asset_id_set)

            for provenance in element.provenance:
                self._validate_provenance(provenance, asset_id_set)

            if isinstance(payload, TextPayload):
                for segment in payload.segments:
                    for provenance in segment.provenance:
                        self._validate_provenance(provenance, asset_id_set)

            if isinstance(payload, GenericPayload):
                for evidence_id in payload.evidence_ids:
                    if evidence_id not in evidence_id_set:
                        raise ValueError(
                            f"Generic payload references invalid evidence '{evidence_id}'"
                        )

            if isinstance(payload, EvidencePayload):
                if payload.asset_id is not None and payload.asset_id not in asset_id_set:
                    raise ValueError(
                        f"Evidence element '{element.id}' references unknown "
                        f"asset '{payload.asset_id}'"
                    )

            if isinstance(payload, ImagePayload):
                _ensure_unique(
                    payload.caption_element_ids,
                    f"image '{element.id}' caption",
                )
                if payload.asset_id not in asset_id_set:
                    raise ValueError(
                        f"Image element '{element.id}' references unknown "
                        f"asset '{payload.asset_id}'"
                    )
                for caption_id in payload.caption_element_ids:
                    caption = elements_by_id.get(caption_id)
                    if caption is None or caption.type != ElementType.CAPTION:
                        raise ValueError(
                            f"Image element '{element.id}' references invalid "
                            f"caption '{caption_id}'"
                        )

            if isinstance(payload, ListPayload):
                _ensure_unique(
                    payload.item_ids,
                    f"list '{element.id}' item",
                )
                for item_id in payload.item_ids:
                    item = elements_by_id.get(item_id)
                    if item is None or item.type != ElementType.LIST_ITEM:
                        raise ValueError(
                            f"List element '{element.id}' references invalid list item '{item_id}'"
                        )

            if isinstance(payload, ListItemPayload):
                _ensure_unique(
                    payload.child_item_ids,
                    f"list item '{element.id}' child item",
                )
                for child_id in payload.child_item_ids:
                    child = elements_by_id.get(child_id)
                    if child is None or child.type != ElementType.LIST_ITEM:
                        raise ValueError(
                            f"List item '{element.id}' references invalid child item '{child_id}'"
                        )

            if isinstance(payload, TablePayload):
                _ensure_unique(
                    payload.row_ids,
                    f"table '{element.id}' row",
                )
                for row_id in payload.row_ids:
                    row = elements_by_id.get(row_id)
                    if row is None or row.type != ElementType.TABLE_ROW:
                        raise ValueError(f"Table '{element.id}' references invalid row '{row_id}'")

            if isinstance(payload, TableRowPayload):
                _ensure_unique(
                    payload.cell_ids,
                    f"table row '{element.id}' cell",
                )
                for cell_id in payload.cell_ids:
                    cell = elements_by_id.get(cell_id)
                    if cell is None or cell.type != ElementType.TABLE_CELL:
                        raise ValueError(
                            f"Table row '{element.id}' references invalid cell '{cell_id}'"
                        )

        # Validate table coordinates against declared table dimensions.
        # This is document-level validation because table, row and cell
        # payloads are separate elements connected by explicit references.
        for table_element in self.elements:
            table_payload = table_element.content
            if not isinstance(table_payload, TablePayload):
                continue

            for row_id in table_payload.row_ids:
                row_element = elements_by_id[row_id]
                row_payload = row_element.content

                if (
                    table_payload.row_count is not None
                    and row_payload.row_index >= table_payload.row_count
                ):
                    raise ValueError(
                        f"Table row index exceeds declared row_count "
                        f"for table '{table_element.id}'"
                    )

                for cell_id in row_payload.cell_ids:
                    cell_element = elements_by_id[cell_id]
                    cell_payload = cell_element.content

                    if cell_payload.row_index != row_payload.row_index:
                        raise ValueError(
                            f"Table cell '{cell_id}' row_index does not match "
                            f"owning row '{row_id}'"
                        )

                    if (
                        table_payload.row_count is not None
                        and cell_payload.row_index + cell_payload.row_span
                        > table_payload.row_count
                    ):
                        raise ValueError(
                            f"Table cell '{cell_id}' exceeds declared row_count "
                            f"for table '{table_element.id}'"
                        )

                    if (
                        table_payload.column_count is not None
                        and cell_payload.column_index + cell_payload.column_span
                        > table_payload.column_count
                    ):
                        raise ValueError(
                            f"Table cell '{cell_id}' exceeds declared column_count "
                            f"for table '{table_element.id}'"
                        )
        # Diagram membership is an explicit relation, independent of parent_id.
        # A visual element may belong to at most one diagram.
        diagram_membership: dict[str, str] = {}
        diagrams_by_id: dict[str, DiagramPayload] = {}

        visual_types = {
            ElementType.SHAPE,
            ElementType.NODE,
            ElementType.CONNECTOR,
            ElementType.EDGE,
        }

        for diagram_element in self.elements:
            diagram_payload = diagram_element.content
            if not isinstance(diagram_payload, DiagramPayload):
                continue

            diagrams_by_id[diagram_element.id] = diagram_payload

            for child_id in diagram_payload.child_element_ids:
                child = elements_by_id.get(child_id)
                if child is None or child.type not in visual_types:
                    raise ValueError(
                        f"Diagram '{diagram_element.id}' references invalid "
                        f"visual child '{child_id}'"
                    )

                previous_diagram_id = diagram_membership.get(child_id)
                if previous_diagram_id is not None and previous_diagram_id != diagram_element.id:
                    raise ValueError(
                        f"Visual element '{child_id}' cannot belong to both "
                        f"diagram '{previous_diagram_id}' and diagram "
                        f"'{diagram_element.id}'"
                    )

                diagram_membership[child_id] = diagram_element.id

        # Geometry and connector points use the local coordinate system
        # declared by their containing diagram. Provenance coordinates are
        # source-document coordinates and are deliberately not compared here.
        for visual_element_id, diagram_id in diagram_membership.items():
            visual_element = elements_by_id[visual_element_id]
            diagram_payload = diagrams_by_id[diagram_id]
            visual_payload = visual_element.content

            geometries = []
            if isinstance(visual_payload, (ShapePayload, NodePayload)):
                if visual_payload.geometry is not None:
                    geometries.append(visual_payload.geometry)

            for geometry in geometries:
                if geometry.coordinate_system != diagram_payload.coordinate_system:
                    raise ValueError(
                        f"Visual element '{visual_element_id}' geometry uses "
                        f"coordinate system '{geometry.coordinate_system}', "
                        f"but diagram '{diagram_id}' uses "
                        f"'{diagram_payload.coordinate_system}'"
                    )

            if isinstance(visual_payload, (ConnectorPayload, EdgePayload)):
                for point in visual_payload.points:
                    if point.coordinate_system != diagram_payload.coordinate_system:
                        raise ValueError(
                            f"Visual connection '{visual_element_id}' point "
                            f"uses coordinate system '{point.coordinate_system}', "
                            f"but diagram '{diagram_id}' uses "
                            f"'{diagram_payload.coordinate_system}'"
                        )

        for element in self.elements:
            payload = element.content

            def validate_payload_evidence(
                evidence_ids: list[str],
                element_id: str = element.id,
            ) -> None:
                for evidence_id in evidence_ids:
                    if evidence_id not in evidence_id_set:
                        raise ValueError(
                            f"Element '{element_id}' references invalid evidence '{evidence_id}'"
                        )

            if isinstance(payload, ChartPayload):
                axis_ids = [axis.id for axis in payload.axes]
                series_ids = [series.id for series in payload.series]
                _ensure_unique(axis_ids, f"chart '{element.id}' axis")
                _ensure_unique(series_ids, f"chart '{element.id}' series")
                axis_id_set = set(axis_ids)
                axes_by_id = {axis.id: axis for axis in payload.axes}

                validate_payload_evidence(payload.evidence_ids)

                x_axis_dimensions = {"x", "category"}
                y_axis_dimensions = {"y", "value"}

                for series in payload.series:
                    for axis_id in (series.x_axis_id, series.y_axis_id):
                        if axis_id is not None and axis_id not in axis_id_set:
                            raise ValueError(
                                f"Chart series '{series.id}' references unknown axis '{axis_id}'"
                            )

                    if series.x_axis_id is not None:
                        x_axis = axes_by_id[series.x_axis_id]
                        if x_axis.dimension not in x_axis_dimensions:
                            raise ValueError(
                                f"Chart series '{series.id}' references axis "
                                f"'{x_axis.id}' with invalid X dimension "
                                f"'{x_axis.dimension}'"
                            )

                    if series.y_axis_id is not None:
                        y_axis = axes_by_id[series.y_axis_id]
                        if y_axis.dimension not in y_axis_dimensions:
                            raise ValueError(
                                f"Chart series '{series.id}' references axis "
                                f"'{y_axis.id}' with invalid Y dimension "
                                f"'{y_axis.dimension}'"
                            )

                    point_ids = [point.id for point in series.data_points]
                    _ensure_unique(point_ids, f"chart series '{series.id}' data point")

                    for point in series.data_points:
                        validate_payload_evidence(point.evidence_ids)
                        for provenance in point.provenance:
                            self._validate_provenance(provenance, asset_id_set)

            if isinstance(payload, DiagramPayload):
                _ensure_unique(
                    payload.child_element_ids,
                    f"diagram '{element.id}' child element",
                )
                validate_payload_evidence(payload.evidence_ids)

                allowed_types = {
                    ElementType.SHAPE,
                    ElementType.NODE,
                    ElementType.CONNECTOR,
                    ElementType.EDGE,
                }
                for child_id in payload.child_element_ids:
                    child = elements_by_id.get(child_id)
                    if child is None or child.type not in allowed_types:
                        raise ValueError(
                            f"Diagram '{element.id}' references invalid visual child '{child_id}'"
                        )

            if isinstance(payload, ShapePayload):
                validate_payload_evidence(payload.evidence_ids)

            if isinstance(payload, NodePayload):
                validate_payload_evidence(payload.evidence_ids)
                if payload.shape_element_id is not None:
                    shape = elements_by_id.get(payload.shape_element_id)
                    if shape is None or shape.type != ElementType.SHAPE:
                        raise ValueError(
                            f"Node '{element.id}' references invalid shape "
                            f"'{payload.shape_element_id}'"
                        )

                    node_diagram_id = diagram_membership.get(element.id)
                    if node_diagram_id is not None:
                        shape_diagram_id = diagram_membership.get(shape.id)
                        if shape_diagram_id != node_diagram_id:
                            raise ValueError(
                                f"Node '{element.id}' and its referenced shape "
                                f"'{shape.id}' must belong to the same diagram"
                            )

            if isinstance(payload, (ConnectorPayload, EdgePayload)):
                validate_payload_evidence(payload.evidence_ids)

                start_id = payload.start_element_id
                end_id = payload.end_element_id

                if start_id is not None and start_id == end_id:
                    raise ValueError(
                        f"Visual connection '{element.id}' cannot connect an element to itself"
                    )

                for endpoint_id in (start_id, end_id):
                    if endpoint_id is None:
                        continue
                    endpoint = elements_by_id.get(endpoint_id)
                    if endpoint is None or endpoint.type not in {
                        ElementType.NODE,
                        ElementType.SHAPE,
                    }:
                        raise ValueError(
                            f"Visual connection '{element.id}' references invalid endpoint "
                            f"'{endpoint_id}'"
                        )

                    connection_diagram_id = diagram_membership.get(element.id)
                    if connection_diagram_id is not None:
                        endpoint_diagram_id = diagram_membership.get(endpoint_id)
                        if endpoint_diagram_id != connection_diagram_id:
                            raise ValueError(
                                f"Visual connection '{element.id}' and endpoint "
                                f"'{endpoint_id}' must belong to the same diagram"
                            )

                for provenance in payload.provenance:
                    self._validate_provenance(provenance, asset_id_set)

        # Validate derivation references globally, then detect cycles.
        # Record identifiers share one document-wide namespace across all
        # observed, normalized and interpreted values.
        derivation_graph: dict[str, list[str]] = {
            record_id: [] for record_id in record_ids
        }

        for record in records:
            for item in _iter_record_items(record):
                for parent_record_id in getattr(item, "derived_from", []):
                    if parent_record_id not in record_ids:
                        raise ValueError(
                            f"Value record '{item.id}' references unknown "
                            f"derived record '{parent_record_id}'"
                        )
                    if parent_record_id == item.id:
                        raise ValueError(
                            f"Value record '{item.id}' cannot derive from itself"
                        )

                    derivation_graph[item.id].append(parent_record_id)

        incoming_counts = dict.fromkeys(record_ids, 0)
        for dependencies in derivation_graph.values():
            for dependency_id in dependencies:
                incoming_counts[dependency_id] += 1

        ready = [
            record_id
            for record_id, incoming_count in incoming_counts.items()
            if incoming_count == 0
        ]
        processed_count = 0

        while ready:
            record_id = ready.pop()
            processed_count += 1

            for dependency_id in derivation_graph[record_id]:
                incoming_counts[dependency_id] -= 1
                if incoming_counts[dependency_id] == 0:
                    ready.append(dependency_id)

        if processed_count != len(record_ids):
            cyclic_ids = sorted(
                record_id
                for record_id, incoming_count in incoming_counts.items()
                if incoming_count > 0
            )
            raise ValueError(
                "Value derivation graph contains a cycle involving: "
                + ", ".join(cyclic_ids)
            )

        for element in self.elements:
            if element.parent_id is None:
                continue

            visited: set[str] = set()
            current = element
            while current.parent_id is not None:
                if current.id in visited:
                    raise ValueError("Element parent hierarchy contains a cycle")
                visited.add(current.id)
                current = elements_by_id[current.parent_id]

        for relationship in self.relationships:
            for endpoint in (relationship.source_id, relationship.target_id):
                if endpoint not in element_id_set:
                    raise ValueError(
                        f"Relationship '{relationship.id}' references unknown element '{endpoint}'"
                    )

            for provenance in relationship.provenance:
                self._validate_provenance(provenance, asset_id_set)

        for warning in self.warnings:
            if warning.element_id is not None and warning.element_id not in element_id_set:
                raise ValueError(f"Warning references unknown element '{warning.element_id}'")
            if warning.provenance is not None:
                self._validate_provenance(warning.provenance, asset_id_set)

        return self

    @staticmethod
    def _validate_provenance(
        provenance: Provenance,
        asset_ids: set[str],
    ) -> None:
        if provenance.source_asset_id is not None and provenance.source_asset_id not in asset_ids:
            raise ValueError(f"Provenance references unknown asset '{provenance.source_asset_id}'")


CDMDocument = CanonicalDocument
