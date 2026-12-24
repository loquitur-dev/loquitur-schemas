"""The ``loquitur-schema-validate`` command: list the bundled schemas and validate documents."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from typing import TextIO

from . import __version__
from ._cli_support import USAGE_ERROR, UsageErrorParser
from .inventory import SchemaNotFoundError, list_schema_names
from .validator import SchemaValidationUsageError, validate_file

VALIDATION_FAILED = 1

# Printed after a schema name or object_type that resolves to no bundled schema.
UNKNOWN_SCHEMA_HINT = (
    "accepted: a name printed by 'loquitur-schema-validate list', with or without its '.schema.json' suffix"
)


def _escaped(value: object) -> str:
    """``value`` as text with every character that is not printable written as an escape.

    The text output interpolates error paths and messages, which carry member names the author
    of the document chose, and usage errors, which carry the path and parts of the document. A
    newline, a carriage return or an escape sequence written raw could forge a line such as
    ``schema validation ok: ...`` on a terminal or erase the failure line, so C0 and C1 controls,
    DEL and the other characters that are not printable, bidirectional controls among them, are
    written as backslash escapes, as ``loquitur-verify`` writes them.
    """
    text = str(value)
    return "".join(ch if ch.isprintable() else ch.encode("unicode_escape").decode("ascii") for ch in text)


def _write(text: str, stream: TextIO) -> None:
    """Write one line of ``text`` to ``stream``, escaping what its encoding cannot carry.

    A stream redirected on Windows encodes in the ANSI code page, which cannot carry most
    characters a member name may hold; such a character is written as a backslash escape rather
    than ending the command with ``UnicodeEncodeError`` and a traceback.
    """
    encoding = getattr(stream, "encoding", None) or "utf-8"
    try:
        safe = text.encode(encoding, "backslashreplace").decode(encoding)
    except LookupError:
        safe = text.encode("ascii", "backslashreplace").decode("ascii")
    stream.write(safe + "\n")


def _build_parser() -> argparse.ArgumentParser:
    parser = UsageErrorParser(
        prog="loquitur-schema-validate",
        description="Validate JSON documents against bundled Loquitur public schemas.",
    )
    parser.add_argument("--version", action="store_true", help="print package version and exit")

    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("list", help="list bundled schema filenames")

    validate = subparsers.add_parser(
        "validate",
        help="validate one JSON document against a bundled schema or canonical object_type",
    )
    validate.add_argument(
        "schema_or_object_type",
        help="bundled schema filename (verification_summary.schema.json) or object_type (verification_summary)",
    )
    validate.add_argument("json_path", help="path of the JSON document to validate")
    validate.add_argument(
        "--json",
        action="store_true",
        help="emit machine-readable validation result as JSON",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.version:
        print(f"loquitur-schemas {__version__}")
        return 0

    if args.command == "list":
        for name in list_schema_names():
            print(name)
        return 0

    if args.command == "validate":
        try:
            result = validate_file(args.schema_or_object_type, args.json_path)
        except SchemaNotFoundError as exc:
            _write(_escaped(exc), sys.stderr)
            _write(UNKNOWN_SCHEMA_HINT, sys.stderr)
            return USAGE_ERROR
        except SchemaValidationUsageError as exc:
            _write(_escaped(exc), sys.stderr)
            return USAGE_ERROR
        if args.json:
            # json.dumps escapes every character outside ASCII and every control character.
            _write(json.dumps(result.to_dict(), indent=2, sort_keys=True), sys.stdout)
        elif result.ok:
            _write(f"schema validation ok: {_escaped(result.schema_name)}", sys.stdout)
        else:
            _write(f"schema validation failed: {_escaped(result.schema_name)}", sys.stdout)
            for error in result.errors:
                _write(f"- {_escaped(error.path)}: {_escaped(error.code)}: {_escaped(error.message)}", sys.stdout)
        return 0 if result.ok else VALIDATION_FAILED

    # No subcommand is a usage error like any other: the help goes to stderr and the exit
    # status is the one README.md documents for usage errors.
    parser.print_help(sys.stderr)
    return USAGE_ERROR


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
