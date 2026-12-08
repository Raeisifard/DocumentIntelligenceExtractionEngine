"""Tests for the typed Canonical Document Model."""

import json
import re
from copy import deepcopy
from datetime import UTC, datetime
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from pydantic import ValidationError

from diee.domain.cdm import (
    CDM_SCHEMA_VERSION,
    Asset,
    AssetRole,
    CanonicalDocument,
    ElementType,
)


def valid_document() -> dict:
    return {
        "schema_version": CDM_SCHEMA_VERSION,
        "document_id": "doc-001",
        "source": {
            "file_name": "sample.pdf",
            "detected_format": "pdf",
            "size_bytes": 1024,
            "sha256": "a" * 64,
            "source_id": "source-001",
        },
        "elements": [
            {
                "id": "heading-1",
                "type": "heading",
                "order": 0,
                "status": "observed",
                "content": {
                    "kind": "text",
                    "value": {
                        "observed": [
                            {
                                "id": "obs-heading-1",
                                "value": "Sample",
                                "evidence_ids": ["evidence-1"],
                            }
                        ]
                    },
                },
                "provenance": [
                    {
                        "source_id": "source-001",
                        "page_number": 1,
                        "method": "native",
                        "extracted_at": "2026-12-08T10:00:00Z",
                    }
                ],
            },
            {
                "id": "evidence-1",
                "type": "evidence",
                "order": 1,
                "status": "observed",
                "content": {"kind": "evidence", "evidence_type": "text", "raw_value": "Sample"},
                "provenance": [],
            },
        ],
        "relationships": [],
        "assets": [
            {
                "id": "asset-1",
                "relative_path": "assets/page-1.png",
                "media_type": "image/png",
                "sha256": "b" * 64,
                "role": "page_render",
            }
        ],
        "warnings": [],
        "processing": {
            "pipeline_version": "0.1.0",
            "started_at": "2026-12-08T10:00:00Z",
        },
    }


def test_valid_document_is_parsed_and_serialized() -> None:
    document = CanonicalDocument.model_validate(valid_document())

    assert document.document_id == "doc-001"
    assert document.schema_version == CDM_SCHEMA_VERSION
    assert document.elements[0].type == ElementType.HEADING
    assert document.model_dump(mode="json")["source"]["file_name"] == "sample.pdf"


def test_document_rejects_unsupported_schema_version() -> None:
    data = valid_document()
    data["schema_version"] = "2.0.0"

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("file_name", ""),
        ("detected_format", ""),
        ("size_bytes", -1),
        ("sha256", "invalid"),
    ],
)
def test_source_rejects_invalid_values(field: str, value: object) -> None:
    data = valid_document()
    data["source"][field] = value

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(data)


def test_rejects_naive_processing_timestamp() -> None:
    data = valid_document()
    data["processing"]["started_at"] = "2026-12-08T10:00:00"

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(data)


@pytest.mark.parametrize("score", [-0.01, 1.01])
def test_rejects_out_of_range_confidence(score: float) -> None:
    data = valid_document()
    data["elements"][0]["confidence"] = {"score": score, "method": "test"}

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(data)


def test_rejects_unknown_parent_reference() -> None:
    data = valid_document()
    data["elements"][0]["parent_id"] = "missing"

    with pytest.raises(ValidationError, match="unknown parent"):
        CanonicalDocument.model_validate(data)


def test_rejects_parent_cycle() -> None:
    data = valid_document()
    data["elements"][0]["parent_id"] = "evidence-1"
    data["elements"][1]["parent_id"] = "heading-1"

    with pytest.raises(ValidationError, match="cycle"):
        CanonicalDocument.model_validate(data)


def test_rejects_duplicate_element_ids() -> None:
    data = valid_document()
    duplicate = dict(data["elements"][0])
    data["elements"].append(duplicate)

    with pytest.raises(ValidationError, match="Duplicate element"):
        CanonicalDocument.model_validate(data)


def test_rejects_relationship_with_unknown_endpoint() -> None:
    data = valid_document()
    data["relationships"] = [
        {
            "id": "rel-1",
            "type": "references",
            "source_id": "heading-1",
            "target_id": "missing",
            "direction": "unknown",
            "status": "observed",
        }
    ]

    with pytest.raises(ValidationError, match="unknown element"):
        CanonicalDocument.model_validate(data)


def test_rejects_non_evidence_element_in_evidence_ids() -> None:
    data = valid_document()
    data["elements"][0]["evidence_ids"] = ["heading-1"]

    with pytest.raises(ValidationError, match="invalid evidence"):
        CanonicalDocument.model_validate(data)


def test_rejects_unknown_asset_in_provenance() -> None:
    data = valid_document()
    data["elements"][0]["provenance"][0]["source_asset_id"] = "missing"

    with pytest.raises(ValidationError, match="unknown asset"):
        CanonicalDocument.model_validate(data)


def test_rejects_warning_with_unknown_element() -> None:
    data = valid_document()
    data["warnings"] = [
        {
            "code": "W001",
            "message": "Uncertain extraction",
            "severity": "warning",
            "element_id": "missing",
        }
    ]

    with pytest.raises(ValidationError, match="unknown element"):
        CanonicalDocument.model_validate(data)


@pytest.mark.parametrize(
    "path",
    [
        "../outside.png",
        "assets/../../outside.png",
        "/absolute/image.png",
        "C:\\assets\\image.png",
    ],
)
def test_asset_rejects_unsafe_relative_path(path: str) -> None:
    with pytest.raises(ValidationError, match="safe relative POSIX path"):
        Asset(
            id="asset-1",
            relative_path=path,
            media_type="image/png",
            sha256="a" * 64,
            role=AssetRole.PAGE_RENDER,
        )


@pytest.mark.parametrize(
    ("element_type", "content_kind"),
    [
        ("document_section", "generic"),
        ("heading", "text"),
        ("paragraph", "text"),
        ("text_block", "text"),
        ("line", "text"),
        ("span", "text"),
        ("table", "table"),
        ("table_row", "table_row"),
        ("table_cell", "table_cell"),
        ("list", "list"),
        ("list_item", "list_item"),
        ("image", "image"),
        ("figure", "image"),
        ("caption", "text"),
        ("chart", "chart"),
        ("diagram", "diagram"),
        ("shape", "shape"),
        ("node", "node"),
        ("connector", "connector"),
        ("edge", "edge"),
        ("link", "generic"),
        ("reference", "generic"),
        ("attachment", "generic"),
        ("annotation", "generic"),
        ("warning", "generic"),
        ("evidence", "evidence"),
    ],
)
def test_all_element_types_enforce_content_kind_in_both_validators(
    element_type: str,
    content_kind: str,
) -> None:
    validator = _independent_cdm_validator()

    original = valid_document()
    value_record = deepcopy(original["elements"][0]["content"]["value"])

    payloads = {
        "text": {
            "kind": "text",
            "value": value_record,
        },
        "list": {
            "kind": "list",
        },
        "list_item": {
            "kind": "list_item",
            "value": value_record,
        },
        "table": {
            "kind": "table",
        },
        "table_row": {
            "kind": "table_row",
            "row_index": 0,
        },
        "table_cell": {
            "kind": "table_cell",
            "row_index": 0,
            "column_index": 0,
            "state": "present",
            "value": value_record,
        },
        "image": {
            "kind": "image",
            "asset_id": "asset-1",
        },
        "evidence": {
            "kind": "evidence",
            "evidence_type": "text",
            "raw_value": "Sample",
        },
        "chart": {
            "kind": "chart",
            "chart_type": "bar",
        },
        "diagram": {
            "kind": "diagram",
            "diagram_type": "flowchart",
            "coordinate_system": "page",
        },
        "shape": {
            "kind": "shape",
            "shape_type": "rectangle",
        },
        "node": {
            "kind": "node",
        },
        "connector": {
            "kind": "connector",
        },
        "edge": {
            "kind": "edge",
        },
        "generic": {
            "kind": "generic",
            "extension_id": "org.diee.test",
            "data": {},
        },
    }

    assert element_type in {item.value for item in ElementType}
    assert content_kind in payloads

    valid_data = deepcopy(original)
    valid_data["elements"][0]["type"] = element_type
    valid_data["elements"][0]["content"] = deepcopy(payloads[content_kind])

    # Both independent validators must accept the correct payload.
    CanonicalDocument.model_validate(valid_data)
    assert validator.is_valid(valid_data), (
        f"JSON Schema rejected valid {element_type}/{content_kind}"
    )

    # A structurally valid but semantically incompatible payload must fail.
    wrong_kind = "text" if content_kind == "generic" else "generic"
    invalid_data = deepcopy(valid_data)
    invalid_data["elements"][0]["content"] = deepcopy(payloads[wrong_kind])

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(invalid_data)

    assert not validator.is_valid(invalid_data), (
        f"JSON Schema accepted incompatible {element_type}/{wrong_kind}"
    )


def test_schema_contract_matches_python_version_and_enums() -> None:
    root = Path(__file__).resolve().parents[2]
    schema_path = root / "docs" / "cdm" / "cdm.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    assert schema["properties"]["schema_version"]["const"] == CDM_SCHEMA_VERSION

    assert set(schema["$defs"]["ElementType"]["enum"]) == {item.value for item in ElementType}

    assert set(schema["required"]) == {
        "schema_version",
        "document_id",
        "source",
        "elements",
        "relationships",
        "assets",
        "warnings",
        "processing",
    }


def test_document_timestamps_are_timezone_aware() -> None:
    data = valid_document()
    document = CanonicalDocument.model_validate(data)

    assert document.processing.started_at.tzinfo is not None
    assert document.processing.started_at.utcoffset() == datetime.now(UTC).utcoffset()


def test_rejects_self_parent() -> None:
    data = valid_document()
    data["elements"][0]["parent_id"] = "heading-1"

    with pytest.raises(ValidationError, match="cannot be its own parent"):
        CanonicalDocument.model_validate(data)


def test_rejects_relationship_with_unknown_provenance_asset() -> None:
    data = valid_document()
    data["relationships"] = [
        {
            "id": "rel-1",
            "type": "references",
            "source_id": "heading-1",
            "target_id": "evidence-1",
            "direction": "forward",
            "status": "observed",
            "provenance": [
                {
                    "source_asset_id": "missing-asset",
                    "method": "native",
                }
            ],
        }
    ]

    with pytest.raises(ValidationError, match="unknown asset"):
        CanonicalDocument.model_validate(data)


def test_rejects_warning_with_unknown_provenance_asset() -> None:
    data = valid_document()
    data["warnings"] = [
        {
            "code": "W002",
            "message": "Uncertain source location",
            "severity": "warning",
            "provenance": {
                "source_asset_id": "missing-asset",
                "method": "manual",
            },
        }
    ]

    with pytest.raises(ValidationError, match="unknown asset"):
        CanonicalDocument.model_validate(data)


def test_accepts_valid_relationship_and_warning_provenance() -> None:
    data = valid_document()
    data["relationships"] = [
        {
            "id": "rel-1",
            "type": "references",
            "source_id": "heading-1",
            "target_id": "evidence-1",
            "direction": "forward",
            "status": "observed",
            "provenance": [
                {
                    "source_asset_id": "asset-1",
                    "method": "native",
                }
            ],
        }
    ]
    data["warnings"] = [
        {
            "code": "W003",
            "message": "Review extraction quality",
            "severity": "info",
            "element_id": "heading-1",
            "provenance": {
                "source_asset_id": "asset-1",
                "method": "manual",
            },
        }
    ]

    document = CanonicalDocument.model_validate(data)

    assert document.relationships[0].provenance[0].source_asset_id == "asset-1"
    assert document.warnings[0].provenance.source_asset_id == "asset-1"


def test_asset_path_schema_pattern_matches_python_path_policy() -> None:
    root = Path(__file__).resolve().parents[2]
    schema = json.loads((root / "docs" / "cdm" / "cdm.schema.json").read_text(encoding="utf-8"))
    pattern = schema["$defs"]["asset"]["properties"]["relative_path"]["pattern"]

    valid_paths = [
        "assets/page.png",
        "assets/pages/page-001.png",
        "document-assets/image_01.webp",
    ]
    invalid_paths = [
        "",
        "/absolute/image.png",
        "../outside.png",
        "assets/../outside.png",
        "assets/../../outside.png",
        r"C:\assets\image.png",
        r"assets\page.png",
        "assets//page.png",
        "assets/./page.png",
        "assets/page.png/",
    ]

    for value in valid_paths:
        assert re.search(pattern, value), value

    for value in invalid_paths:
        assert not re.search(pattern, value), value


def test_document_json_round_trip_preserves_structure() -> None:
    original = CanonicalDocument.model_validate(valid_document())

    serialized = original.model_dump_json()
    restored = CanonicalDocument.model_validate_json(serialized)

    assert restored == original
    assert restored.model_dump(mode="json") == original.model_dump(mode="json")


@pytest.mark.parametrize(
    "path",
    [
        "assets//page.png",
        "assets/./page.png",
        "assets/page.png/",
    ],
)
def test_asset_rejects_noncanonical_relative_paths(path: str) -> None:
    with pytest.raises(ValidationError, match="safe relative POSIX path"):
        Asset(
            id="asset-1",
            relative_path=path,
            media_type="image/png",
            sha256="a" * 64,
            role=AssetRole.PAGE_RENDER,
        )


def test_schema_nullable_fields_match_python_models() -> None:
    root = Path(__file__).resolve().parents[2]
    schema = json.loads((root / "docs" / "cdm" / "cdm.schema.json").read_text(encoding="utf-8"))

    def accepts_null(fragment: dict) -> bool:
        if "null" in fragment.get("type", []):
            return True
        return any(branch.get("type") == "null" for branch in fragment.get("anyOf", []))

    checks = [
        (schema["$defs"]["source"]["properties"], "source_id"),
        *[
            (schema["$defs"]["provenance"]["properties"], field)
            for field in (
                "source_id",
                "page_number",
                "slide_number",
                "sheet_name",
                "message_id",
                "object_id",
                "bounding_box",
                "engine",
                "engine_version",
                "model_id",
                "extracted_at",
                "method",
                "source_asset_id",
            )
        ],
        (schema["$defs"]["warning"]["properties"], "element_id"),
        (schema["$defs"]["warning"]["properties"], "provenance"),
    ]

    for properties, field in checks:
        assert accepts_null(properties[field]), f"{field} must accept null"

    non_nullable_checks = [
        (schema["$defs"]["element"]["properties"], "evidence_ids", "array"),
        (schema["$defs"]["relationship"]["properties"], "provenance", "array"),
        (schema["properties"], "metadata", "object"),
        *[
            (schema["$defs"]["processing"]["properties"], field, "object")
            for field in ("engine_versions", "model_versions", "runtime")
        ],
    ]

    for properties, field, expected_type in non_nullable_checks:
        assert not accepts_null(properties[field]), f"{field} must not accept null"
        assert properties[field].get("type") == expected_type, (
            f"{field} must be a {expected_type}"
        )


def test_asset_schema_rejects_windows_drive_paths() -> None:
    root = Path(__file__).resolve().parents[2]
    schema = json.loads((root / "docs" / "cdm" / "cdm.schema.json").read_text(encoding="utf-8"))
    pattern = schema["$defs"]["asset"]["properties"]["relative_path"]["pattern"]

    for path in ("C:relative.png", "C:/assets/image.png"):
        assert re.search(pattern, path) is None


@pytest.mark.parametrize(
    "path",
    ["C:relative.png", "C:/assets/image.png"],
)
def test_asset_rejects_windows_drive_paths(path: str) -> None:
    with pytest.raises(ValidationError, match="safe relative POSIX path"):
        Asset(
            id="asset-drive-path",
            relative_path=path,
            media_type="image/png",
            sha256="a" * 64,
            role=AssetRole.PAGE_RENDER,
        )


def _independent_cdm_validator() -> Draft202012Validator:
    root = Path(__file__).resolve().parents[2]
    schema = json.loads((root / "docs" / "cdm" / "cdm.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )


def test_json_schema_is_valid_draft_2020_12() -> None:
    validator = _independent_cdm_validator()
    assert isinstance(validator, Draft202012Validator)


def test_json_schema_accepts_valid_document() -> None:
    validator = _independent_cdm_validator()
    document = valid_document()

    errors = list(validator.iter_errors(document))
    assert errors == []


def test_json_schema_rejects_missing_required_root_field() -> None:
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())
    document.pop("document_id")

    assert not validator.is_valid(document)


def test_json_schema_rejects_unknown_element_type() -> None:
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())
    document["elements"][0]["type"] = "not-a-valid-element-type"

    assert not validator.is_valid(document)


def test_json_schema_rejects_windows_drive_asset_path() -> None:
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())
    document["assets"] = [
        {
            "id": "asset-invalid-path",
            "relative_path": "C:/assets/image.png",
            "media_type": "image/png",
            "sha256": "a" * 64,
            "role": "page_render",
        }
    ]

    assert not validator.is_valid(document)


def test_json_schema_rejects_invalid_datetime() -> None:
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())
    document["processing"]["started_at"] = "not-a-date-time"

    assert not validator.is_valid(document)


@pytest.mark.parametrize(
    ("state", "value", "omit_state"),
    [
        ("present", None, False),
        (
            "unreadable",
            {"observed": [{"id": "obs-1", "value": "unexpected"}]},
            False,
        ),
        (
            "value_unavailable",
            {"observed": [{"id": "obs-2", "value": "unexpected"}]},
            False,
        ),
        (
            "empty",
            {"observed": [{"id": "obs-3", "value": "not empty"}]},
            False,
        ),
        (None, None, True),
    ],
)
def test_schema_semantic_constraints_match_pydantic(
    state, value, omit_state
):
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())

    content = {
        "kind": "table_cell",
        "row_index": 0,
        "column_index": 0,
    }

    if not omit_state:
        content["state"] = state

    if value is not None:
        content["value"] = value

    document["elements"] = [
        {
            "id": "cell-1",
            "type": "table_cell",
            "order": 0,
            "status": "observed",
            "content": content,
            "provenance": [],
        }
    ]

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(document)

    assert not validator.is_valid(document)


def test_schema_accepts_valid_empty_table_cell():
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())

    document["elements"] = [
        {
            "id": "cell-1",
            "type": "table_cell",
            "order": 0,
            "status": "observed",
            "content": {
                "kind": "table_cell",
                "row_index": 0,
                "column_index": 0,
                "state": "empty",
                "value": {
                    "observed": [
                        {"id": "obs-empty-1", "value": ""}
                    ]
                },
            },
            "provenance": [],
        }
    ]

    CanonicalDocument.model_validate(document)
    assert validator.is_valid(document)


def test_schema_rejects_evidence_without_source():
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())

    document["elements"][1]["content"] = {
        "kind": "evidence",
        "evidence_type": "text",
        "raw_value": None,
        "asset_id": None,
    }

    with pytest.raises(
        ValidationError, match="requires raw_value or asset_id"
    ):
        CanonicalDocument.model_validate(document)

    assert not validator.is_valid(document)


def test_schema_accepts_evidence_with_raw_value():
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())

    document["elements"][1]["content"] = {
        "kind": "evidence",
        "evidence_type": "text",
        "raw_value": "sample evidence",
    }

    CanonicalDocument.model_validate(document)
    assert validator.is_valid(document)


def test_schema_accepts_evidence_with_asset_reference():
    validator = _independent_cdm_validator()
    document = deepcopy(valid_document())

    document["elements"][1]["content"] = {
        "kind": "evidence",
        "evidence_type": "image_crop",
        "asset_id": "asset-1",
    }

    CanonicalDocument.model_validate(document)
    assert validator.is_valid(document)
