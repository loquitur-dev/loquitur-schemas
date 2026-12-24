"""The object API checks the schema, and reading a file also checks the protocol's input rules.

README.md, "Use from Python", says that ``validate_instance`` checks a Python value against the
schema and not against the input rules of ``canonicalization-and-hashing.md``, and that
``load_json_document`` applies them. Each row is a value the schema admits and the input rules
refuse: the object API accepts it, and the same document read from a file is refused.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from loquitur.schemas import SchemaValidationUsageError, load_json_document, validate_file, validate_instance

FIXTURES = Path(__file__).resolve().parent / "fixtures"
SCHEMA = "verification_receipt"
VALID: dict[str, Any] = json.loads((FIXTURES / "verification_receipt.valid.json").read_text(encoding="utf-8"))

ROWS: dict[str, tuple[str, Any, str]] = {
    "integer outside the safe range": ("policy_version", 2**53, "safe"),
    "lone surrogate": ("bundle_id", "bundle_\ud800", "surrogate"),
    "noncharacter": ("policy_id", "policy_\ufdd0", "noncharacter"),
}


@pytest.mark.parametrize("row", sorted(ROWS))
def test_the_object_api_checks_the_schema_and_not_the_input_rules(row: str, tmp_path: Path) -> None:
    member, value, refusal = ROWS[row]
    document = {**VALID, member: value}
    assert validate_instance(SCHEMA, document).ok, row
    path = tmp_path / "document.json"
    path.write_bytes(json.dumps(document).encode("ascii"))
    with pytest.raises(SchemaValidationUsageError, match=refusal):
        load_json_document(path)
    with pytest.raises(SchemaValidationUsageError, match=refusal):
        validate_file(SCHEMA, path)


def test_the_valid_receipt_reads_and_validates_both_ways() -> None:
    path = FIXTURES / "verification_receipt.valid.json"
    assert load_json_document(path) == VALID
    assert validate_instance(SCHEMA, load_json_document(path)).ok
