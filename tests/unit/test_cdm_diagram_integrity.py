"""Cross-element integrity tests for CDM diagrams."""

import pytest
from pydantic import ValidationError

from diee.domain.cdm import CDM_SCHEMA_VERSION, CanonicalDocument


def element(element_id, element_type, content, *, parent_id=None, order=0, provenance=None):
    result = {
        "id": element_id,
        "type": element_type,
        "order": order,
        "status": "observed",
        "content": content,
        "provenance": provenance or [],
    }
    if parent_id is not None:
        result["parent_id"] = parent_id
    return result


def diagram(diagram_id, children, coordinate_system="diagram-local"):
    return element(
        diagram_id,
        "diagram",
        {
            "kind": "diagram",
            "diagram_type": "flowchart",
            "coordinate_system": coordinate_system,
            "child_element_ids": children,
        },
    )


def shape(shape_id, coordinate_system="diagram-local"):
    return element(
        shape_id,
        "shape",
        {
            "kind": "shape",
            "shape_type": "rectangle",
            "geometry": {
                "x": 1,
                "y": 2,
                "width": 30,
                "height": 20,
                "coordinate_system": coordinate_system,
            },
        },
    )


def node(node_id, shape_id=None, coordinate_system="diagram-local"):
    payload = {
        "kind": "node",
        "geometry": {
            "x": 1,
            "y": 2,
            "width": 30,
            "height": 20,
            "coordinate_system": coordinate_system,
        },
    }
    if shape_id is not None:
        payload["shape_element_id"] = shape_id
    return element(node_id, "node", payload)


def connector(connection_id, start_id=None, end_id=None, coordinate_system="diagram-local"):
    return element(
        connection_id,
        "connector",
        {
            "kind": "connector",
            "start_element_id": start_id,
            "end_element_id": end_id,
            "points": [
                {"x": 1, "y": 2, "coordinate_system": coordinate_system}
            ],
        },
    )


def document(elements):
    return {
        "schema_version": CDM_SCHEMA_VERSION,
        "document_id": "diagram-integrity-test",
        "source": {
            "file_name": "diagram.pdf",
            "detected_format": "pdf",
            "size_bytes": 100,
            "sha256": "a" * 64,
        },
        "elements": elements,
        "relationships": [],
        "assets": [],
        "warnings": [],
        "processing": {
            "pipeline_version": "test",
            "started_at": "2026-12-08T10:00:00Z",
        },
    }


def validate(elements):
    return CanonicalDocument.model_validate(document(elements))


def test_rejects_visual_element_membership_in_multiple_diagrams():
    data = [
        diagram("diagram-1", ["shape-1"]),
        diagram("diagram-2", ["shape-1"]),
        shape("shape-1"),
    ]
    with pytest.raises(ValidationError, match="cannot belong to both diagram"):
        validate(data)


def test_allows_visual_elements_without_diagram_membership():
    validate([shape("standalone-shape"), connector("standalone-connector")])


def test_accepts_connection_between_members_of_same_diagram():
    validate([
        diagram("diagram-1", ["node-1", "node-2", "connector-1"]),
        node("node-1"),
        node("node-2"),
        connector("connector-1", "node-1", "node-2"),
    ])


def test_rejects_connection_endpoint_outside_its_diagram():
    data = [
        diagram("diagram-1", ["node-1", "connector-1"]),
        diagram("diagram-2", ["node-2"]),
        node("node-1"),
        node("node-2"),
        connector("connector-1", "node-1", "node-2"),
    ]
    with pytest.raises(ValidationError, match="must belong to the same diagram"):
        validate(data)


def test_unknown_connection_endpoint_remains_allowed():
    validate([
        diagram("diagram-1", ["node-1", "connector-1"]),
        node("node-1"),
        connector("connector-1", "node-1", None),
    ])


def test_node_shape_reference_must_share_diagram_membership():
    data = [
        diagram("diagram-1", ["node-1"]),
        diagram("diagram-2", ["shape-1"]),
        node("node-1", shape_id="shape-1"),
        shape("shape-1"),
    ]
    with pytest.raises(ValidationError, match="must belong to the same diagram"):
        validate(data)


def test_node_and_shape_reference_in_same_diagram_is_valid():
    validate([
        diagram("diagram-1", ["node-1", "shape-1"]),
        node("node-1", shape_id="shape-1"),
        shape("shape-1"),
    ])


@pytest.mark.parametrize(
    ("visual_factory", "message"),
    [
        (lambda: shape("shape-1", "page-pixels"), "geometry uses coordinate system"),
        (
            lambda: node("node-1", coordinate_system="page-pixels"),
            "geometry uses coordinate system",
        ),
        (
            lambda: connector("connector-1", coordinate_system="page-pixels"),
            "point uses coordinate system",
        ),
    ],
)
def test_rejects_visual_geometry_in_different_coordinate_system(visual_factory, message):
    visual = visual_factory()
    validate_children = ["shape-1"] if visual["type"] == "shape" else (
        ["node-1"] if visual["type"] == "node" else ["connector-1"]
    )
    with pytest.raises(ValidationError, match=message):
        validate([diagram("diagram-1", validate_children), visual])


def test_provenance_coordinates_are_independent_from_diagram_coordinates():
    visual = shape("shape-1")
    visual["provenance"] = [{
        "bounding_box": {
            "x": 100,
            "y": 200,
            "width": 50,
            "height": 40,
            "coordinate_system": "source-page-pixels",
        }
    }]
    validate([diagram("diagram-1", ["shape-1"]), visual])


def test_diagram_membership_does_not_impose_parent_hierarchy():
    validate([
        diagram("diagram-1", ["shape-1"]),
        shape("shape-1", ),
    ])


def test_parent_id_remains_independent_from_diagram_membership():
    data = [
        diagram("diagram-1", ["shape-1"]),
        element(
            "shape-1",
            "shape",
            {"kind": "shape", "shape_type": "rectangle"},
            parent_id="section-1",
        ),
        element(
            "section-1",
            "document_section",
            {"kind": "generic", "extension_id": "org.diee.section", "data": {}},
        ),
    ]
    validate(data)
