from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from diee.domain.cdm import _ELEMENT_CONTENT_KIND, CanonicalDocument, ElementType

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "docs" / "cdm" / "cdm.schema.json"

CORE_DEFINITION_NAMES = {
    "Asset": "asset",
    "Element": "element",
    "Processing": "processing",
    "Provenance": "provenance",
    "Relationship": "relationship",
    "Source": "source",
    "CDMWarning": "warning",
}


def rewrite_refs(value: Any) -> Any:
    if isinstance(value, list):
        return [rewrite_refs(item) for item in value]
    if isinstance(value, dict):
        rewritten = {}
        for key, item in value.items():
            if key == "$ref" and isinstance(item, str):
                for old, new in CORE_DEFINITION_NAMES.items():
                    if item == f"#/$defs/{old}":
                        item = f"#/$defs/{new}"
            rewritten[key] = rewrite_refs(item)
        return rewritten
    return value


def add_semantic_constraints(generated: dict[str, Any]) -> None:
    # TableCellPayload: mirror validate_cell_state().
    # JSON Schema does not apply Pydantic defaults. Therefore an omitted
    # state must explicitly be treated as the default "present" state.
    table_cell = generated["$defs"]["TableCellPayload"]
    table_cell["allOf"] = [
        {
            "if": {
                "anyOf": [
                    {"not": {"required": ["state"]}},
                    {
                        "properties": {"state": {"const": "present"}},
                        "required": ["state"],
                    },
                ]
            },
            "then": {
                "required": ["value"],
                "properties": {
                    "value": {"not": {"type": "null"}}
                },
            },
        },
        {
            "if": {
                "properties": {
                    "state": {
                        "enum": ["unreadable", "value_unavailable"]
                    }
                },
                "required": ["state"],
            },
            "then": {
                "properties": {
                    "value": {"type": "null"}
                }
            },
        },
        {
            "if": {
                "properties": {"state": {"const": "empty"}},
                "required": ["state"],
            },
            "then": {
                "if": {
                    "properties": {
                        "value": {"not": {"type": "null"}}
                    },
                    "required": ["value"],
                },
                "then": {
                    "properties": {
                        "value": {
                            "properties": {
                                "observed": {
                                    "items": {
                                        "properties": {
                                            "value": {"const": ""}
                                        },
                                        "required": ["value"],
                                    }
                                }
                            }
                        }
                    }
                },
            },
        },
    ]

    # EvidencePayload: mirror validate_evidence_source().
    evidence = generated["$defs"]["EvidencePayload"]
    evidence["anyOf"] = [
        {
            "required": ["raw_value"],
            "properties": {
                "raw_value": {"not": {"type": "null"}}
            },
        },
        {
            "required": ["asset_id"],
            "properties": {
                "asset_id": {"not": {"type": "null"}}
            },
        },
    ]


def main() -> None:
    if not SCHEMA_PATH.is_file():
        raise RuntimeError(f"Existing schema not found: {SCHEMA_PATH}")

    previous = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    generated = CanonicalDocument.model_json_schema()
    definitions = generated.get("$defs", {})

    for old, new in CORE_DEFINITION_NAMES.items():
        if old not in definitions:
            raise RuntimeError(f"Generated schema is missing definition: {old}")
        definitions[new] = definitions.pop(old)

    generated = rewrite_refs(generated)

    # Preserve the published schema identity and descriptive metadata.
    for key in ("$schema", "$id", "title", "description"):
        if key in previous:
            generated[key] = previous[key]

    element_schema = generated["$defs"]["element"]
    conditions = []

    grouped: dict[str, list[str]] = {}
    for element_type in ElementType:
        grouped.setdefault(
            _ELEMENT_CONTENT_KIND[element_type], []
        ).append(element_type.value)

    for kind, element_types in sorted(grouped.items()):
        conditions.append(
            {
                "if": {
                    "properties": {"type": {"enum": sorted(element_types)}},
                    "required": ["type"],
                },
                "then": {
                    "properties": {
                        "content": {
                            "properties": {"kind": {"const": kind}},
                            "required": ["kind"],
                        }
                    }
                },
            }
        )

    element_schema["allOf"] = conditions

    add_semantic_constraints(generated)

    Draft202012Validator.check_schema(generated)

    definitions = generated.get("$defs", {})
    for name, definition in definitions.items():
        if isinstance(definition, dict) and definition.get("type") == "object":
            if definition.get("additionalProperties") is not False:
                raise RuntimeError(
                    f"Core object definition {name} must forbid extra properties"
                )

    refs: list[str] = []

    def collect(value: Any) -> None:
        if isinstance(value, dict):
            ref = value.get("$ref")
            if isinstance(ref, str) and ref.startswith("#/$defs/"):
                refs.append(ref.rsplit("/", 1)[-1])
            for child in value.values():
                collect(child)
        elif isinstance(value, list):
            for child in value:
                collect(child)

    collect(generated)
    missing = sorted(set(refs) - set(definitions))
    if missing:
        raise RuntimeError(f"Broken local schema references: {missing}")

    SCHEMA_PATH.write_text(
        json.dumps(generated, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    print(f"Generated: {SCHEMA_PATH}")
    print(f"Definitions: {len(definitions)}")
    print(f"Element content-kind rules: {len(conditions)}")
    print("TableCellPayload semantic constraints: PASS")
    print("EvidencePayload semantic constraints: PASS")
    print("JSON Schema validation: PASS")


if __name__ == "__main__":
    main()
