"""Exhaustive ElementType to content-kind mapping contract tests."""

from diee.domain.cdm import _ELEMENT_CONTENT_KIND, ElementType

EXPECTED_MAPPING = {
    ElementType.DOCUMENT_SECTION: "generic",
    ElementType.HEADING: "text",
    ElementType.PARAGRAPH: "text",
    ElementType.TEXT_BLOCK: "text",
    ElementType.LINE: "text",
    ElementType.SPAN: "text",
    ElementType.TABLE: "table",
    ElementType.TABLE_ROW: "table_row",
    ElementType.TABLE_CELL: "table_cell",
    ElementType.LIST: "list",
    ElementType.LIST_ITEM: "list_item",
    ElementType.IMAGE: "image",
    ElementType.FIGURE: "image",
    ElementType.CAPTION: "text",
    ElementType.CHART: "chart",
    ElementType.DIAGRAM: "diagram",
    ElementType.SHAPE: "shape",
    ElementType.NODE: "node",
    ElementType.CONNECTOR: "connector",
    ElementType.EDGE: "edge",
    ElementType.LINK: "generic",
    ElementType.REFERENCE: "generic",
    ElementType.ATTACHMENT: "generic",
    ElementType.ANNOTATION: "generic",
    ElementType.WARNING: "generic",
    ElementType.EVIDENCE: "evidence",
}


def test_every_element_type_has_an_explicit_content_kind() -> None:
    assert set(_ELEMENT_CONTENT_KIND) == set(ElementType)


def test_element_content_kind_mapping_matches_the_contract() -> None:
    assert _ELEMENT_CONTENT_KIND == EXPECTED_MAPPING
