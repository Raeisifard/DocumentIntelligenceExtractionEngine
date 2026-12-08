import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from diee.domain.cdm import (
    CDMWarning,
    Element,
    ElementStatus,
    ElementType,
    Relationship,
    RelationshipDirection,
    RelationshipStatus,
)


def make_element(**overrides):
    payload = {
        "id": "element-1",
        "type": ElementType.HEADING,
        "order": 0,
        "status": next(iter(ElementStatus)),
        "content": {
            "kind": "text",
            "value": {
                "observed": [],
                "normalized": [],
                "interpretations": [],
            },
        },
        "provenance": [],
    }
    payload.update(overrides)
    return Element.model_validate(payload)


def make_relationship(**overrides):
    payload = {
        "id": "relationship-1",
        "type": "related_to",
        "source_id": "element-1",
        "target_id": "element-2",
        "direction": next(iter(RelationshipDirection)),
        "status": next(iter(RelationshipStatus)),
    }
    payload.update(overrides)
    return Relationship.model_validate(payload)


def test_element_evidence_ids_defaults_to_empty_list():
    element = make_element()
    assert element.evidence_ids == []


def test_element_evidence_ids_rejects_explicit_null():
    with pytest.raises(ValidationError):
        make_element(evidence_ids=None)


def test_element_evidence_ids_accepts_members():
    element = make_element(evidence_ids=["evidence-1"])
    assert element.evidence_ids == ["evidence-1"]


def test_relationship_provenance_defaults_to_empty_list():
    relationship = make_relationship()
    assert relationship.provenance == []


def test_relationship_provenance_rejects_explicit_null():
    with pytest.raises(ValidationError):
        make_relationship(provenance=None)


def test_relationship_provenance_accepts_empty_list():
    relationship = make_relationship(provenance=[])
    assert relationship.provenance == []


def test_relationship_provenance_accepts_valid_records():
    relationship = make_relationship(provenance=[])
    assert isinstance(relationship.provenance, list)


def test_optional_single_value_nullability_is_preserved():
    warning = CDMWarning(
        code="test",
        message="Test warning",
        severity="info",
        provenance=None,
    )
    assert warning.provenance is None


def test_generated_schema_marks_element_evidence_ids_non_nullable():
    schema = json.loads(Path("docs/cdm/cdm.schema.json").read_text(encoding="utf-8"))
    element_schema = schema["$defs"]["element"]
    evidence_schema = element_schema["properties"]["evidence_ids"]

    assert evidence_schema.get("type") == "array"
    assert "null" not in json.dumps(evidence_schema)


def test_generated_schema_marks_relationship_provenance_non_nullable():
    schema = json.loads(Path("docs/cdm/cdm.schema.json").read_text(encoding="utf-8"))
    relationship_schema = schema["$defs"]["relationship"]
    provenance_schema = relationship_schema["properties"]["provenance"]

    assert provenance_schema.get("type") == "array"
    assert "null" not in json.dumps(provenance_schema)

def test_processing_mapping_fields_default_to_empty_dicts():
    from diee.domain.cdm import Processing

    processing = Processing(
        pipeline_version="test",
        started_at="2026-01-01T00:00:00Z",
    )

    assert processing.engine_versions == {}
    assert processing.model_versions == {}
    assert processing.runtime == {}


@pytest.mark.parametrize(
    "field",
    ["engine_versions", "model_versions", "runtime"],
)
def test_processing_mapping_fields_reject_explicit_null(field):
    from diee.domain.cdm import Processing

    values = {
        "pipeline_version": "test",
        "started_at": "2026-01-01T00:00:00Z",
        field: None,
    }

    with pytest.raises(ValidationError):
        Processing.model_validate(values)


def test_document_metadata_defaults_to_empty_mapping():
    from diee.domain.cdm import CanonicalDocument

    document = CanonicalDocument.model_construct()
    assert document.metadata == {}


def test_document_metadata_rejects_explicit_null_assignment():
    from diee.domain.cdm import CanonicalDocument

    document = CanonicalDocument.model_construct(metadata={})

    with pytest.raises(ValidationError):
        document.metadata = None
