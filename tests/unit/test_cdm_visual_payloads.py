import json
from copy import deepcopy
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from diee.domain.cdm import CanonicalDocument


def value_record(identifier: str, value: str) -> dict:
    return {
        "observed": [
            {
                "id": identifier,
                "value": value,
                "evidence_ids": [],
                "provenance": [],
            }
        ],
        "normalized": [],
        "interpretations": [],
    }


def base_document() -> dict:
    root = Path(__file__).resolve().parents[2]
    data = json.loads(
        (root / "tests" / "fixtures" / "cdm" / "valid_document.json").read_text(encoding="utf-8")
    )
    return data


def replace_elements(data: dict, elements: list[dict]) -> dict:
    result = deepcopy(data)
    result["elements"] = elements
    return result


def element(identifier: str, element_type: str, content: dict, order: int) -> dict:
    return {
        "id": identifier,
        "type": element_type,
        "order": order,
        "parent_id": None,
        "status": "observed",
        "content": content,
        "provenance": [],
        "confidence": None,
        "evidence_ids": [],
    }


def test_chart_payload_preserves_series_axes_and_value_records():
    data = base_document()
    data["elements"][0] = element(
        "chart-1",
        "chart",
        {
            "kind": "chart",
            "chart_type": "bar",
            "title": None,
            "axes": [
                {"id": "axis-x", "dimension": "x"},
                {"id": "axis-y", "dimension": "y", "scale": "linear"},
            ],
            "series": [
                {
                    "id": "series-1",
                    "order": 0,
                    "x_axis_id": "axis-x",
                    "y_axis_id": "axis-y",
                    "data_points": [
                        {
                            "id": "point-1",
                            "order": 0,
                            "value": value_record("point-value-1", "42"),
                        }
                    ],
                }
            ],
            "evidence_ids": [],
        },
        0,
    )

    document = CanonicalDocument.model_validate(data)
    assert document.elements[0].content.kind == "chart"


def test_chart_rejects_unknown_axis_reference():
    data = base_document()
    data["elements"][0] = element(
        "chart-1",
        "chart",
        {
            "kind": "chart",
            "chart_type": "line",
            "axes": [],
            "series": [
                {
                    "id": "series-1",
                    "order": 0,
                    "x_axis_id": "missing-axis",
                }
            ],
        },
        0,
    )

    with pytest.raises(ValueError, match="unknown axis"):
        CanonicalDocument.model_validate(data)


def test_diagram_rejects_non_visual_child_reference():
    data = base_document()
    data["elements"][0] = element(
        "diagram-1",
        "diagram",
        {
            "kind": "diagram",
            "diagram_type": "flowchart",
            "coordinate_system": "page",
            "child_element_ids": ["heading-1"],
        },
        0,
    )

    with pytest.raises(ValueError, match="visual child"):
        CanonicalDocument.model_validate(data)


def test_node_shape_reference_must_target_shape():
    data = base_document()
    data["elements"][0] = element(
        "node-1",
        "node",
        {
            "kind": "node",
            "shape_element_id": "heading-1",
        },
        0,
    )

    with pytest.raises(ValueError, match="invalid shape"):
        CanonicalDocument.model_validate(data)


def test_connector_endpoints_must_target_node_or_shape():
    data = base_document()
    data["elements"] = [
        element(
            "connector-1",
            "connector",
            {
                "kind": "connector",
                "start_element_id": "heading-1",
            },
            0,
        ),
        *data["elements"][1:],
    ]

    with pytest.raises(ValueError, match="invalid endpoint"):
        CanonicalDocument.model_validate(data)


def test_connector_unknown_endpoint_is_allowed():
    data = base_document()
    data["elements"][0] = element(
        "connector-1",
        "connector",
        {
            "kind": "connector",
            "start_element_id": None,
            "end_element_id": None,
            "visual_direction": "unknown",
        },
        0,
    )

    CanonicalDocument.model_validate(data)


def test_visual_connection_cannot_connect_element_to_itself():
    data = base_document()
    data["elements"][0] = element(
        "edge-1",
        "edge",
        {
            "kind": "edge",
            "start_element_id": "node-1",
            "end_element_id": "node-1",
        },
        0,
    )
    data["elements"].append(element("node-1", "node", {"kind": "node"}, 1))

    with pytest.raises(ValueError, match="itself"):
        CanonicalDocument.model_validate(data)


def test_schema_has_specialized_visual_payloads():
    root = Path(__file__).resolve().parents[2]
    schema = json.loads((root / "docs" / "cdm" / "cdm.schema.json").read_text(encoding="utf-8"))
    validator = Draft202012Validator(schema)

    data = base_document()
    data["elements"][0] = element(
        "chart-1",
        "chart",
        {"kind": "chart", "chart_type": "bar"},
        0,
    )

    assert validator.is_valid(data)

    data["elements"][0]["content"] = {
        "kind": "generic",
        "extension_id": "org.diee.test",
        "data": {},
    }
    assert not validator.is_valid(data)


def test_optional_value_records_are_all_validated():
    def duplicate():
        return value_record("obs-heading-1", "duplicate")

    cases = [
        (
            "table",
            {"kind": "table", "title": duplicate()},
        ),
        (
            "image",
            {"kind": "image", "asset_id": "asset-1", "alt_text": duplicate()},
        ),
        (
            "chart",
            {
                "kind": "chart",
                "chart_type": "bar",
                "title": duplicate(),
                "axes": [
                    {
                        "id": "axis-x",
                        "dimension": "x",
                        "label": duplicate(),
                        "unit": duplicate(),
                        "minimum": duplicate(),
                        "maximum": duplicate(),
                    }
                ],
                "series": [
                    {
                        "id": "series-1",
                        "order": 0,
                        "label": duplicate(),
                        "legend": duplicate(),
                        "data_points": [
                            {
                                "id": "point-1",
                                "order": 0,
                                "label": duplicate(),
                                "value": duplicate(),
                            }
                        ],
                    }
                ],
            },
        ),
        (
            "diagram",
            {
                "kind": "diagram",
                "diagram_type": "flowchart",
                "coordinate_system": "page",
                "title": duplicate(),
            },
        ),
        (
            "shape",
            {
                "kind": "shape",
                "shape_type": "rectangle",
                "text": duplicate(),
            },
        ),
        (
            "node",
            {"kind": "node", "label": duplicate()},
        ),
    ]

    for element_type, content in cases:
        data = base_document()
        data["elements"].append(element(f"{element_type}-test", element_type, content, 2))

        with pytest.raises(ValueError, match="Duplicate value record"):
            CanonicalDocument.model_validate(data)


def test_visual_payloads_reject_unknown_evidence_references():
    cases = [
        (
            "chart",
            {
                "kind": "chart",
                "chart_type": "bar",
                "evidence_ids": ["missing-evidence"],
            },
        ),
        (
            "diagram",
            {
                "kind": "diagram",
                "diagram_type": "flowchart",
                "coordinate_system": "page",
                "evidence_ids": ["missing-evidence"],
            },
        ),
        (
            "shape",
            {
                "kind": "shape",
                "shape_type": "rectangle",
                "evidence_ids": ["missing-evidence"],
            },
        ),
        (
            "node",
            {
                "kind": "node",
                "evidence_ids": ["missing-evidence"],
            },
        ),
        (
            "connector",
            {
                "kind": "connector",
                "evidence_ids": ["missing-evidence"],
            },
        ),
        (
            "edge",
            {
                "kind": "edge",
                "evidence_ids": ["missing-evidence"],
            },
        ),
    ]

    for element_type, content in cases:
        data = base_document()
        data["elements"].append(element(f"{element_type}-evidence-test", element_type, content, 2))

        with pytest.raises(ValueError, match="invalid evidence"):
            CanonicalDocument.model_validate(data)


def test_chart_data_point_rejects_provenance_with_unknown_asset():
    data = base_document()
    data["elements"].append(
        element(
            "chart-provenance-test",
            "chart",
            {
                "kind": "chart",
                "chart_type": "bar",
                "series": [
                    {
                        "id": "series-1",
                        "order": 0,
                        "data_points": [
                            {
                                "id": "point-1",
                                "order": 0,
                                "value": value_record("point-value-1", "42"),
                                "provenance": [{"source_asset_id": "missing-asset"}],
                            }
                        ],
                    }
                ],
            },
            2,
        )
    )

    with pytest.raises(ValueError, match="asset"):
        CanonicalDocument.model_validate(data)


def test_visual_connection_rejects_provenance_with_unknown_asset():
    data = base_document()
    data["elements"].append(
        element(
            "connector-provenance-test",
            "connector",
            {
                "kind": "connector",
                "provenance": [{"source_asset_id": "missing-asset"}],
            },
            2,
        )
    )

    with pytest.raises(ValueError, match="asset"):
        CanonicalDocument.model_validate(data)


@pytest.mark.parametrize(
    ("axis_dimension", "axis_role"),
    [
        ("y", "x"),
        ("z", "x"),
        ("other", "x"),
        ("x", "y"),
        ("category", "y"),
        ("z", "y"),
        ("other", "y"),
    ],
)
def test_chart_rejects_axis_with_incompatible_dimension(axis_dimension, axis_role):
    data = base_document()

    axis_id = "axis-test"
    series = {
        "id": "series-test",
        "order": 0,
        "data_points": [],
    }
    series[f"{axis_role}_axis_id"] = axis_id

    data["elements"][0] = element(
        "chart-test",
        "chart",
        {
            "kind": "chart",
            "chart_type": "bar",
            "axes": [
                {"id": axis_id, "dimension": axis_dimension},
            ],
            "series": [series],
        },
        0,
    )

    with pytest.raises(ValueError, match=f"invalid {axis_role.upper()} dimension"):
        CanonicalDocument.model_validate(data)


@pytest.mark.parametrize(
    ("axis_dimension", "axis_role"),
    [
        ("x", "x"),
        ("category", "x"),
        ("y", "y"),
        ("value", "y"),
    ],
)
def test_chart_accepts_axis_with_compatible_dimension(axis_dimension, axis_role):
    data = base_document()

    axis_id = "axis-test"
    series = {
        "id": "series-test",
        "order": 0,
        "data_points": [],
    }
    series[f"{axis_role}_axis_id"] = axis_id

    data["elements"][0] = element(
        "chart-test",
        "chart",
        {
            "kind": "chart",
            "chart_type": "bar",
            "axes": [
                {"id": axis_id, "dimension": axis_dimension},
            ],
            "series": [series],
        },
        0,
    )

    CanonicalDocument.model_validate(data)
