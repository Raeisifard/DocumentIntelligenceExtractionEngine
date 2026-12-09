"""Phase 1 tests for typed CDM content payloads."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from pydantic import ValidationError

from diee.domain.cdm import (
    CDM_SCHEMA_VERSION,
    CanonicalDocument,
)


def base_document() -> dict:
    return {
        "schema_version": CDM_SCHEMA_VERSION,
        "document_id": "content-doc",
        "source": {
            "file_name": "sample.pdf",
            "detected_format": "pdf",
            "size_bytes": 100,
            "sha256": "a" * 64,
        },
        "elements": [
            {
                "id": "heading-1",
                "type": "heading",
                "order": 0,
                "status": "observed",
                "content": {
                    "kind": "text",
                    "value": {"observed": [{"id": "obs-1", "value": "Title"}]},
                },
                "provenance": [],
            },
            {
                "id": "evidence-1",
                "type": "evidence",
                "order": 1,
                "status": "observed",
                "content": {
                    "kind": "evidence",
                    "evidence_type": "text",
                    "raw_value": "Title",
                },
                "provenance": [],
            },
        ],
        "relationships": [],
        "assets": [
            {
                "id": "asset-1",
                "relative_path": "assets/page.png",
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


def test_value_record_preserves_multiple_observations_and_interpretations():
    data = base_document()
    data["elements"][0]["content"]["value"] = {
        "observed": [
            {"id": "obs-1", "value": "۱٬۲۵۰"},
            {"id": "obs-2", "value": "1,250"},
        ],
        "normalized": [
            {
                "id": "norm-1",
                "value": 1250,
                "method": "persian_digit_normalization",
                "derived_from": ["obs-1"],
                "evidence_ids": ["evidence-1"],
            }
        ],
        "interpretations": [
            {
                "id": "interp-1",
                "value": "amount",
                "method": "semantic_classification",
                "engine": "test-engine",
                "model_id": "test-model",
                "confidence": {"score": 0.8, "method": "test"},
                "derived_from": ["norm-1"],
                "evidence_ids": ["evidence-1"],
            }
        ],
    }

    document = CanonicalDocument.model_validate(data)
    record = document.elements[0].content.value

    assert len(record.observed) == 2
    assert record.normalized[0].value == 1250
    assert record.interpretations[0].value == "amount"


def test_text_segment_rejects_provenance_with_unknown_asset():
    data = base_document()
    data["elements"][0]["content"]["segments"] = [
        {
            "order": 0,
            "value": {
                "observed": [
                    {"id": "segment-obs-1", "value": "Title"}
                ]
            },
            "provenance": [
                {
                    "source_asset_id": "missing-asset",
                    "method": "ocr",
                }
            ],
        }
    ]

    with pytest.raises(ValidationError, match="unknown asset"):
        CanonicalDocument.model_validate(data)


def test_text_segment_accepts_provenance_with_existing_asset():
    data = base_document()
    data["elements"][0]["content"]["segments"] = [
        {
            "order": 0,
            "value": {
                "observed": [
                    {"id": "segment-obs-1", "value": "Title"}
                ]
            },
            "provenance": [
                {
                    "source_asset_id": "asset-1",
                    "method": "ocr",
                }
            ],
        }
    ]

    document = CanonicalDocument.model_validate(data)
    assert document.elements[0].content.segments[0].provenance[0].source_asset_id == "asset-1"


def test_rejects_element_type_content_kind_mismatch():
    data = base_document()
    data["elements"][0]["content"] = {
        "kind": "generic",
        "extension_id": "org.diee.test",
        "data": {},
    }

    with pytest.raises(ValidationError, match="requires content kind"):
        CanonicalDocument.model_validate(data)


def test_rejects_unknown_content_kind():
    data = base_document()
    data["elements"][0]["content"]["kind"] = "unknown"

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(data)


def test_rejects_unknown_properties_in_typed_payload():
    data = base_document()
    data["elements"][0]["content"]["unexpected"] = "not allowed"

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(data)


def test_rejects_value_record_with_unknown_evidence():
    data = base_document()
    data["elements"][0]["content"]["value"]["observed"][0]["evidence_ids"] = ["missing-evidence"]

    with pytest.raises(ValidationError, match="invalid evidence"):
        CanonicalDocument.model_validate(data)


def test_rejects_unknown_derived_from_record():
    data = base_document()
    data["elements"][0]["content"]["value"]["normalized"] = [
        {
            "id": "norm-1",
            "value": 1250,
            "method": "normalization",
            "derived_from": ["missing-record"],
        }
    ]

    with pytest.raises(ValidationError, match="unknown derived record"):
        CanonicalDocument.model_validate(data)


def test_accepts_table_hierarchy_and_merged_cell():
    data = base_document()
    data["elements"] = [
        {
            "id": "table-1",
            "type": "table",
            "order": 0,
            "status": "observed",
            "content": {
                "kind": "table",
                "row_ids": ["row-1"],
                "row_count": 1,
                "column_count": 2,
            },
            "provenance": [],
        },
        {
            "id": "row-1",
            "type": "table_row",
            "order": 1,
            "status": "observed",
            "content": {
                "kind": "table_row",
                "row_index": 0,
                "cell_ids": ["cell-1"],
            },
            "provenance": [],
        },
        {
            "id": "cell-1",
            "type": "table_cell",
            "order": 2,
            "status": "observed",
            "content": {
                "kind": "table_cell",
                "row_index": 0,
                "column_index": 0,
                "row_span": 1,
                "column_span": 2,
                "state": "present",
                "value": {"observed": [{"id": "cell-obs-1", "value": "Merged"}]},
            },
            "provenance": [],
        },
    ]

    document = CanonicalDocument.model_validate(data)
    cell = document.elements[2].content

    assert cell.column_span == 2


@pytest.mark.parametrize(
    (
        "row_index",
        "cell_row_index",
        "column_index",
        "row_span",
        "column_span",
        "expected_error",
    ),
    [
        (2, 2, 0, 1, 1, "row_count"),
        (0, 1, 0, 1, 1, "does not match"),
        (1, 1, 0, 2, 1, "row_count"),
        (0, 0, 2, 1, 1, "column_count"),
        (0, 0, 1, 1, 2, "column_count"),
    ],
)
def test_rejects_table_coordinates_outside_declared_dimensions(
    row_index,
    cell_row_index,
    column_index,
    row_span,
    column_span,
    expected_error,
):
    data = base_document()
    data["elements"] = [
        {
            "id": "table-1",
            "type": "table",
            "order": 0,
            "status": "observed",
            "content": {
                "kind": "table",
                "row_ids": ["row-1"],
                "row_count": 2,
                "column_count": 2,
            },
            "provenance": [],
        },
        {
            "id": "row-1",
            "type": "table_row",
            "order": 1,
            "status": "observed",
            "content": {
                "kind": "table_row",
                "row_index": row_index,
                "cell_ids": ["cell-1"],
            },
            "provenance": [],
        },
        {
            "id": "cell-1",
            "type": "table_cell",
            "order": 2,
            "status": "observed",
            "content": {
                "kind": "table_cell",
                "row_index": cell_row_index,
                "column_index": column_index,
                "row_span": row_span,
                "column_span": column_span,
                "state": "present",
                "value": {
                    "observed": [
                        {"id": "cell-obs-1", "value": "Test"}
                    ]
                },
            },
            "provenance": [],
        },
    ]

    with pytest.raises(ValidationError, match=expected_error):
        CanonicalDocument.model_validate(data)


def test_accepts_table_cell_ending_exactly_at_declared_boundaries():
    data = base_document()
    data["elements"] = [
        {
            "id": "table-1",
            "type": "table",
            "order": 0,
            "status": "observed",
            "content": {
                "kind": "table",
                "row_ids": ["row-1"],
                "row_count": 2,
                "column_count": 2,
            },
            "provenance": [],
        },
        {
            "id": "row-1",
            "type": "table_row",
            "order": 1,
            "status": "observed",
            "content": {
                "kind": "table_row",
                "row_index": 1,
                "cell_ids": ["cell-1"],
            },
            "provenance": [],
        },
        {
            "id": "cell-1",
            "type": "table_cell",
            "order": 2,
            "status": "observed",
            "content": {
                "kind": "table_cell",
                "row_index": 1,
                "column_index": 0,
                "row_span": 1,
                "column_span": 2,
                "state": "present",
                "value": {
                    "observed": [
                        {"id": "cell-obs-1", "value": "Boundary"}
                    ]
                },
            },
            "provenance": [],
        },
    ]

    document = CanonicalDocument.model_validate(data)

    assert document.elements[2].content.column_span == 2

@pytest.mark.parametrize(
    "state",
    ["unreadable", "value_unavailable"],
)
def test_unreadable_cell_does_not_fabricate_a_value(state):
    data = base_document()
    data["elements"] = [
        {
            "id": "cell-1",
            "type": "table_cell",
            "order": 0,
            "status": "unreadable",
            "content": {
                "kind": "table_cell",
                "row_index": 0,
                "column_index": 0,
                "state": state,
            },
            "provenance": [],
        }
    ]

    document = CanonicalDocument.model_validate(data)
    assert document.elements[0].content.value is None


def test_rejects_unreadable_cell_with_fabricated_value():
    data = base_document()
    data["elements"] = [
        {
            "id": "cell-1",
            "type": "table_cell",
            "order": 0,
            "status": "unreadable",
            "content": {
                "kind": "table_cell",
                "row_index": 0,
                "column_index": 0,
                "state": "unreadable",
                "value": {"observed": [{"id": "cell-obs-1", "value": "guessed"}]},
            },
            "provenance": [],
        }
    ]

    with pytest.raises(ValidationError, match="must not contain a value"):
        CanonicalDocument.model_validate(data)


def test_rejects_table_reference_to_non_row():
    data = base_document()
    data["elements"][0]["type"] = "table"
    data["elements"][0]["content"] = {
        "kind": "table",
        "row_ids": ["evidence-1"],
    }

    with pytest.raises(ValidationError, match="invalid row"):
        CanonicalDocument.model_validate(data)


def test_image_requires_existing_asset():
    data = base_document()
    data["elements"][0]["type"] = "image"
    data["elements"][0]["content"] = {
        "kind": "image",
        "asset_id": "missing-asset",
    }

    with pytest.raises(ValidationError, match="unknown asset"):
        CanonicalDocument.model_validate(data)


def test_evidence_can_reference_an_asset():
    data = base_document()
    data["elements"][1]["content"] = {
        "kind": "evidence",
        "evidence_type": "image_crop",
        "asset_id": "asset-1",
    }

    document = CanonicalDocument.model_validate(data)
    assert document.elements[1].content.asset_id == "asset-1"


def test_rejects_evidence_without_raw_value_or_asset():
    data = base_document()
    data["elements"][1]["content"] = {
        "kind": "evidence",
        "evidence_type": "text",
    }

    with pytest.raises(ValidationError, match="requires raw_value or asset_id"):
        CanonicalDocument.model_validate(data)


def test_list_references_must_point_to_list_items():
    data = base_document()
    data["elements"][0]["type"] = "list"
    data["elements"][0]["content"] = {
        "kind": "list",
        "ordered": True,
        "item_ids": ["evidence-1"],
    }

    with pytest.raises(ValidationError, match="invalid list item"):
        CanonicalDocument.model_validate(data)


def test_chart_rejects_generic_payload():
    data = base_document()
    data["elements"][0]["type"] = "chart"
    data["elements"][0]["content"] = {
        "kind": "generic",
        "extension_id": "diee.chart.pending",
        "data": {"source_hint": "chart"},
    }

    with pytest.raises(ValidationError):
        CanonicalDocument.model_validate(data)


def test_json_schema_accepts_typed_value_record():
    root = Path(__file__).resolve().parents[2]
    schema = json.loads((root / "docs" / "cdm" / "cdm.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker(),
    )

    data = base_document()
    assert list(validator.iter_errors(data)) == []


def test_json_schema_rejects_wrong_content_kind():
    root = Path(__file__).resolve().parents[2]
    schema = json.loads((root / "docs" / "cdm" / "cdm.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    data = base_document()
    data["elements"][0]["content"] = {
        "kind": "table",
        "row_ids": [],
    }

    assert not validator.is_valid(data)


def test_present_table_cell_requires_value_record():
    data = base_document()
    data["elements"][0] = {
        "id": "cell-1",
        "type": "table_cell",
        "order": 0,
        "status": "observed",
        "content": {
            "kind": "table_cell",
            "row_index": 0,
            "column_index": 0,
            "state": "present",
        },
        "provenance": [],
    }

    with pytest.raises(ValidationError, match="requires a value record"):
        CanonicalDocument.model_validate(data)


def test_empty_table_cell_rejects_nonempty_observation():
    data = base_document()
    data["elements"][0] = {
        "id": "cell-1",
        "type": "table_cell",
        "order": 0,
        "status": "observed",
        "content": {
            "kind": "table_cell",
            "row_index": 0,
            "column_index": 0,
            "state": "empty",
            "value": {"observed": [{"id": "cell-observation", "value": "not empty"}]},
        },
        "provenance": [],
    }

    with pytest.raises(ValidationError, match="only contain empty observations"):
        CanonicalDocument.model_validate(data)


def test_empty_table_cell_accepts_empty_observation():
    data = base_document()
    data["elements"][0] = {
        "id": "cell-1",
        "type": "table_cell",
        "order": 0,
        "status": "observed",
        "content": {
            "kind": "table_cell",
            "row_index": 0,
            "column_index": 0,
            "state": "empty",
            "value": {"observed": [{"id": "cell-observation", "value": ""}]},
        },
        "provenance": [],
    }

    document = CanonicalDocument.model_validate(data)
    assert document.elements[0].content.state.value == "empty"


def test_rejects_duplicate_value_record_identifiers():
    data = base_document()
    data["elements"][0]["content"]["value"]["normalized"] = [
        {
            "id": "obs-1",
            "value": "TITLE",
            "method": "uppercase",
        }
    ]

    with pytest.raises(ValidationError, match="Duplicate value record identifier"):
        CanonicalDocument.model_validate(data)


def test_rejects_value_record_provenance_with_unknown_asset():
    data = base_document()
    data["elements"][0]["content"]["value"]["observed"][0]["provenance"] = [
        {"source_asset_id": "missing-asset"}
    ]

    with pytest.raises(ValidationError, match="Provenance references unknown asset"):
        CanonicalDocument.model_validate(data)


def test_generic_payload_rejects_unknown_evidence_reference():
    data = base_document()
    data["elements"][0] = {
        "id": "annotation-1",
        "type": "annotation",
        "order": 0,
        "status": "observed",
        "content": {
            "kind": "generic",
            "extension_id": "org.diee.annotation",
            "data": {},
            "evidence_ids": ["missing-evidence"],
        },
        "provenance": [],
    }

    with pytest.raises(ValidationError, match="Generic payload references invalid evidence"):
        CanonicalDocument.model_validate(data)


def test_evidence_payload_rejects_unknown_asset():
    data = base_document()
    data["elements"][1]["content"]["asset_id"] = "missing-asset"
    data["elements"][1]["content"]["raw_value"] = None

    with pytest.raises(ValidationError, match="references unknown asset"):
        CanonicalDocument.model_validate(data)


def test_image_payload_rejects_unknown_caption_reference():
    data = base_document()
    data["elements"][0] = {
        "id": "image-1",
        "type": "image",
        "order": 0,
        "status": "observed",
        "content": {
            "kind": "image",
            "asset_id": "asset-1",
            "caption_element_ids": ["missing-caption"],
        },
        "provenance": [],
    }

    with pytest.raises(ValidationError, match="references invalid caption"):
        CanonicalDocument.model_validate(data)


def test_list_item_rejects_unknown_child_item_reference():
    data = base_document()
    data["elements"][0] = {
        "id": "list-item-1",
        "type": "list_item",
        "order": 0,
        "status": "observed",
        "content": {
            "kind": "list_item",
            "value": {"observed": [{"id": "item-observation", "value": "item"}]},
            "child_item_ids": ["missing-child"],
        },
        "provenance": [],
    }

    with pytest.raises(ValidationError, match="references invalid child item"):
        CanonicalDocument.model_validate(data)


def test_table_row_rejects_unknown_cell_reference():
    data = base_document()
    data["elements"][0] = {
        "id": "row-1",
        "type": "table_row",
        "order": 0,
        "status": "observed",
        "content": {
            "kind": "table_row",
            "row_index": 0,
            "cell_ids": ["missing-cell"],
        },
        "provenance": [],
    }

    with pytest.raises(ValidationError, match="references invalid cell"):
        CanonicalDocument.model_validate(data)


def test_value_record_cannot_derive_from_itself():
    data = base_document()
    data["elements"][0]["content"]["value"]["normalized"] = [
        {
            "id": "norm-self",
            "value": "TITLE",
            "method": "normalization",
            "derived_from": ["norm-self"],
        }
    ]

    with pytest.raises(ValidationError, match="cannot derive from itself"):
        CanonicalDocument.model_validate(data)


def test_rejects_two_record_derivation_cycle():
    data = base_document()
    data["elements"][0]["content"]["value"]["normalized"] = [
        {
            "id": "norm-a",
            "value": "A",
            "method": "normalization",
            "derived_from": ["norm-b"],
        },
        {
            "id": "norm-b",
            "value": "B",
            "method": "normalization",
            "derived_from": ["norm-a"],
        },
    ]

    with pytest.raises(ValidationError, match="derivation graph contains a cycle"):
        CanonicalDocument.model_validate(data)


def test_rejects_derivation_cycle_across_value_records():
    data = base_document()
    data["elements"][0]["content"]["value"]["normalized"] = [
        {
            "id": "norm-a",
            "value": "A",
            "method": "normalization",
            "derived_from": ["norm-b"],
        }
    ]

    data["elements"].append(
        {
            "id": "paragraph-2",
            "type": "paragraph",
            "order": 2,
            "status": "observed",
            "content": {
                "kind": "text",
                "value": {
                    "observed": [
                        {"id": "obs-b", "value": "B"}
                    ],
                    "normalized": [
                        {
                            "id": "norm-b",
                            "value": "B-normalized",
                            "method": "normalization",
                            "derived_from": ["norm-c"],
                        }
                    ],
                    "interpretations": [
                        {
                            "id": "norm-c",
                            "value": "C",
                            "method": "interpretation",
                            "derived_from": ["norm-a"],
                        }
                    ],
                },
            },
            "provenance": [],
        }
    )

    with pytest.raises(ValidationError, match="derivation graph contains a cycle"):
        CanonicalDocument.model_validate(data)


def _structural_test_element(
    element_id: str,
    element_type: str,
    content: dict,
    order: int,
) -> dict:
    return {
        "id": element_id,
        "type": element_type,
        "order": order,
        "status": "observed",
        "content": content,
        "provenance": [],
    }


def _list_item_content(value_id: str) -> dict:
    return {
        "kind": "list_item",
        "value": {
            "observed": [
                {"id": value_id, "value": "item"}
            ]
        },
    }


@pytest.mark.parametrize(
    "owner_type,owner_content,target_elements",
    [
        (
            "list",
            {"kind": "list", "item_ids": ["item-1", "item-1"]},
            [
                _structural_test_element(
                    "item-1", "list_item",
                    _list_item_content("item-value-1"), 1,
                )
            ],
        ),
        (
            "list_item",
            {
                **_list_item_content("owner-value-1"),
                "child_item_ids": ["child-1", "child-1"],
            },
            [
                _structural_test_element(
                    "child-1", "list_item",
                    _list_item_content("child-value-1"), 1,
                )
            ],
        ),
        (
            "table",
            {"kind": "table", "row_ids": ["row-1", "row-1"]},
            [
                _structural_test_element(
                    "row-1", "table_row",
                    {"kind": "table_row", "row_index": 0}, 1,
                )
            ],
        ),
        (
            "table_row",
            {
                "kind": "table_row",
                "row_index": 0,
                "cell_ids": ["cell-1", "cell-1"],
            },
            [
                _structural_test_element(
                    "cell-1",
                    "table_cell",
                    {
                        "kind": "table_cell",
                        "row_index": 0,
                        "column_index": 0,
                        "state": "unreadable",
                    },
                    1,
                )
            ],
        ),
        (
            "image",
            {
                "kind": "image",
                "asset_id": "asset-1",
                "caption_element_ids": ["caption-1", "caption-1"],
            },
            [
                _structural_test_element(
                    "caption-1",
                    "caption",
                    {
                        "kind": "text",
                        "value": {
                            "observed": [
                                {"id": "caption-value-1", "value": "Caption"}
                            ]
                        },
                    },
                    1,
                )
            ],
        ),
    ],
)
def test_rejects_duplicate_structural_references(
    owner_type,
    owner_content,
    target_elements,
):
    data = base_document()
    data["elements"] = [
        _structural_test_element(
            "owner-1",
            owner_type,
            owner_content,
            0,
        ),
        *target_elements,
    ]

    with pytest.raises(
        ValidationError,
        match="Duplicate .* identifiers are not allowed",
    ):
        CanonicalDocument.model_validate(data)


def test_allows_same_list_item_in_independent_lists():
    data = base_document()
    data["elements"] = [
        _structural_test_element(
            "list-a",
            "list",
            {"kind": "list", "item_ids": ["item-1"]},
            0,
        ),
        _structural_test_element(
            "list-b",
            "list",
            {"kind": "list", "item_ids": ["item-1"]},
            1,
        ),
        _structural_test_element(
            "item-1",
            "list_item",
            _list_item_content("item-value-1"),
            2,
        ),
    ]

    document = CanonicalDocument.model_validate(data)

    assert document.elements[0].content.item_ids == ["item-1"]
    assert document.elements[1].content.item_ids == ["item-1"]
