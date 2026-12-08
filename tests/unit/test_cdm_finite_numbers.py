import math

import pytest
from pydantic import ValidationError

from diee.domain.cdm import (
    BoundingBox,
    Confidence,
    CoordinatePoint,
    DiagramPayload,
    EvidencePayload,
    Interpretation,
    NormalizedValue,
    ObservedValue,
    Relationship,
    RelationshipDirection,
    RelationshipStatus,
    ShapePayload,
)

RELATIONSHIP_DIRECTION = next(iter(RelationshipDirection))
RELATIONSHIP_STATUS = next(iter(RelationshipStatus))


FLOAT_FIELD_CASES = [
    pytest.param(
        BoundingBox,
        {
            "x": 1.0,
            "y": 2.0,
            "width": 10.0,
            "height": 20.0,
            "coordinate_system": "page",
        },
        "x",
        id="BoundingBox.x",
    ),
    pytest.param(
        BoundingBox,
        {
            "x": 1.0,
            "y": 2.0,
            "width": 10.0,
            "height": 20.0,
            "coordinate_system": "page",
        },
        "y",
        id="BoundingBox.y",
    ),
    pytest.param(
        BoundingBox,
        {
            "x": 1.0,
            "y": 2.0,
            "width": 10.0,
            "height": 20.0,
            "coordinate_system": "page",
        },
        "width",
        id="BoundingBox.width",
    ),
    pytest.param(
        BoundingBox,
        {
            "x": 1.0,
            "y": 2.0,
            "width": 10.0,
            "height": 20.0,
            "coordinate_system": "page",
        },
        "height",
        id="BoundingBox.height",
    ),
    pytest.param(
        Confidence,
        {"score": 0.5, "method": "test"},
        "score",
        id="Confidence.score",
    ),
    pytest.param(
        CoordinatePoint,
        {"x": 1.0, "y": 2.0, "coordinate_system": "page"},
        "x",
        id="CoordinatePoint.x",
    ),
    pytest.param(
        CoordinatePoint,
        {"x": 1.0, "y": 2.0, "coordinate_system": "page"},
        "y",
        id="CoordinatePoint.y",
    ),
    pytest.param(
        DiagramPayload,
        {
            "kind": "diagram",
            "diagram_type": "flowchart",
            "coordinate_system": "page",
            "canvas_width": 100.0,
        },
        "canvas_width",
        id="DiagramPayload.canvas_width",
    ),
    pytest.param(
        DiagramPayload,
        {
            "kind": "diagram",
            "diagram_type": "flowchart",
            "coordinate_system": "page",
            "canvas_height": 100.0,
        },
        "canvas_height",
        id="DiagramPayload.canvas_height",
    ),
    pytest.param(
        ShapePayload,
        {
            "kind": "shape",
            "shape_type": "rectangle",
            "rotation_degrees": 15.0,
        },
        "rotation_degrees",
        id="ShapePayload.rotation_degrees",
    ),
    pytest.param(
        ShapePayload,
        {
            "kind": "shape",
            "shape_type": "rectangle",
            "border_width": 2.0,
        },
        "border_width",
        id="ShapePayload.border_width",
    ),
    pytest.param(
        Relationship,
        {
            "id": "rel-1",
            "type": "related_to",
            "source_id": "element-1",
            "target_id": "element-2",
            "direction": RELATIONSHIP_DIRECTION,
            "status": RELATIONSHIP_STATUS,
            "confidence": 0.5,
        },
        "confidence",
        id="Relationship.confidence",
    ),
]


JSON_SCALAR_FIELD_CASES = [
    pytest.param(
        ObservedValue,
        {"id": "observed-1", "value": 1.0},
        "value",
        id="ObservedValue.value",
    ),
    pytest.param(
        NormalizedValue,
        {"id": "normalized-1", "value": 1.0, "method": "test"},
        "value",
        id="NormalizedValue.value",
    ),
    pytest.param(
        Interpretation,
        {"id": "interpretation-1", "value": 1.0, "method": "test"},
        "value",
        id="Interpretation.value",
    ),
    pytest.param(
        EvidencePayload,
        {"kind": "evidence", "evidence_type": "text", "raw_value": 1.0},
        "raw_value",
        id="EvidencePayload.raw_value",
    ),
]


ALL_FLOAT_CASES = FLOAT_FIELD_CASES + JSON_SCALAR_FIELD_CASES


@pytest.mark.parametrize(("model", "payload", "field"), ALL_FLOAT_CASES)
def test_models_reject_non_finite_float_values(model, payload, field):
    for value in (math.nan, math.inf, -math.inf):
        candidate = dict(payload)
        candidate[field] = value

        with pytest.raises(ValidationError):
            model.model_validate(candidate)


@pytest.mark.parametrize(("model", "payload", "field"), ALL_FLOAT_CASES)
def test_models_reject_non_finite_float_assignment(model, payload, field):
    instance = model.model_validate(payload)

    for value in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValidationError):
            setattr(instance, field, value)


@pytest.mark.parametrize(("model", "payload", "field"), ALL_FLOAT_CASES)
def test_models_accept_finite_float_values(model, payload, field):
    instance = model.model_validate(payload)
    assert getattr(instance, field) is not None


@pytest.mark.parametrize("value", [0.0, 1.0])
def test_confidence_accepts_valid_boundary_values(value):
    confidence = Confidence(score=value, method="test")
    assert confidence.score == value


@pytest.mark.parametrize("value", [True, False, 0, 42, "text"])
def test_json_scalar_preserves_valid_non_float_values(value):
    observed = ObservedValue(id="scalar-test", value=value)
    assert observed.value == value


def test_finite_json_scalar_serializes_as_strict_json():
    observed = ObservedValue(id="finite-test", value=12.5)
    serialized = observed.model_dump_json()
    assert "12.5" in serialized
    assert "NaN" not in serialized
    assert "Infinity" not in serialized