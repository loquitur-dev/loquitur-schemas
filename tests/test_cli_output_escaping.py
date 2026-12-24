"""The text output of ``loquitur-schema-validate`` never carries a document's characters raw.

Error paths and messages carry member names that the author of the document chose. Written raw, a
newline in a name adds a line that reads exactly as the success line, an escape sequence reaches
the terminal and can erase the failure line, and a character the output encoding cannot carry ends
the command with a traceback. Each case is held here three ways: the escaped text, the exit status,
which stays ``1`` for a document the schema rejects, and, through the console script with an output
encoding that cannot carry the name, the absence of a traceback.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from loquitur.schemas import cli
from loquitur.schemas.cli import USAGE_ERROR, VALIDATION_FAILED, main

FIXTURES = Path(__file__).resolve().parent / "fixtures"
SCHEMA = "registry_entry"
VALID = json.loads((FIXTURES / "registry_entry.valid.json").read_text(encoding="utf-8"))
SUCCESS = "schema validation ok: registry_entry.schema.json"

# Member names that each try one way of deceiving a reader of the text output.
NAMES = {
    "newline": "x\n" + SUCCESS,
    "carriage-return": "x\r" + SUCCESS,
    "escape-sequence": "x\x1b[2K\x1b[1A\x1b[32m" + SUCCESS + "\x1b[0m",
    "bidirectional-override": "\u4e2d\u202e",
    "next-line": "x\x85" + SUCCESS,
    "line-separator": "x\u2028" + SUCCESS,
}


def _document(tmp_path: Path, name: str) -> Path:
    path = tmp_path / "document.json"
    path.write_text(json.dumps({**VALID, name: 1}, ensure_ascii=False), encoding="utf-8")
    return path


def _console_script() -> Path:
    script = Path(sys.executable).parent / (
        "loquitur-schema-validate.exe" if os.name == "nt" else "loquitur-schema-validate"
    )
    assert script.is_file(), f"console script not installed beside {sys.executable}"
    return script


@pytest.mark.parametrize("case", sorted(NAMES))
def test_a_member_name_cannot_forge_a_line_or_reach_the_terminal(
    case: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["validate", SCHEMA, str(_document(tmp_path, NAMES[case]))]) == VALIDATION_FAILED
    out = capsys.readouterr().out
    lines = out.splitlines()
    assert lines[0] == "schema validation failed: registry_entry.schema.json"
    assert len(lines) == 2, out
    assert lines[1].startswith(("- $.x", "- $.\u4e2d")), out
    assert SUCCESS not in [line.strip() for line in lines]
    assert all(ch.isprintable() for line in lines for ch in line), out


def test_the_escapes_name_the_characters_they_replace(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["validate", SCHEMA, str(_document(tmp_path, NAMES["escape-sequence"]))])
    line = capsys.readouterr().out.splitlines()[1]
    assert "\\x1b[2K\\x1b[1A\\x1b[32m" in line
    main(["validate", SCHEMA, str(_document(tmp_path, NAMES["bidirectional-override"]))])
    line = capsys.readouterr().out.splitlines()[1]
    assert "\u4e2d\\u202e" in line


def test_a_usage_error_naming_a_member_is_escaped(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "duplicate.json"
    name = "x\n" + SUCCESS
    member = json.dumps(name)
    path.write_text("{" + member + ": 1, " + member + ": 2}", encoding="utf-8")
    assert main(["validate", SCHEMA, str(path)]) == USAGE_ERROR
    captured = capsys.readouterr()
    assert captured.out == ""
    assert len(captured.err.splitlines()) == 1, captured.err
    assert "\x1b" not in captured.err and "\r" not in captured.err


def test_a_character_the_stream_cannot_encode_is_escaped_rather_than_raised(monkeypatch: pytest.MonkeyPatch) -> None:
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding="cp1252", errors="strict", newline="\n")
    cli._write("- $.\u4e2d: additional_property: unexpected field: \u4e2d", stream)
    stream.flush()
    assert raw.getvalue() == b"- $.\\u4e2d: additional_property: unexpected field: \\u4e2d\n"


@pytest.mark.parametrize("case", ["bidirectional-override", "newline"])
def test_the_console_script_writes_no_traceback_to_an_output_that_cannot_carry_the_name(
    case: str, tmp_path: Path
) -> None:
    proc = subprocess.run(
        [str(_console_script()), "validate", SCHEMA, str(_document(tmp_path, NAMES[case]))],
        capture_output=True,
        timeout=120,
        env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"},
    )
    assert proc.returncode == VALIDATION_FAILED, proc.stderr
    assert proc.stderr == b""
    lines = proc.stdout.decode("cp1252").splitlines()
    assert lines[0] == "schema validation failed: registry_entry.schema.json"
    assert len(lines) == 2 and SUCCESS not in lines


def test_the_json_output_carries_the_name_escaped_and_whole(tmp_path: Path) -> None:
    proc = subprocess.run(
        [
            str(_console_script()),
            "validate",
            SCHEMA,
            str(_document(tmp_path, NAMES["bidirectional-override"])),
            "--json",
        ],
        capture_output=True,
        timeout=120,
        env={**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"},
    )
    assert proc.returncode == VALIDATION_FAILED, proc.stderr
    result = json.loads(proc.stdout.decode("ascii"))
    assert result["ok"] is False
    assert [error["path"] for error in result["errors"]] == ["$.\u4e2d\u202e"]
