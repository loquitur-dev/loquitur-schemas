# Errata

The errata of each release of `loquitur-schemas`, newest first. `CHANGELOG.md` lists the same
corrections under `Errata` (and, for a key, under `Security`) in the section of the release that
carries them.

A release tag and its files never change, and the specification is cited by its bytes, so a
correction of a published text is made in a new release, never by editing the old one. An erratum
only describes better what a release already requires or does. A correction that changes what a
normative sentence requires, or a schema, the reason-code catalog, a vocabulary, the corpus, a
vector or the behavior of a verifier, is not an erratum: it is a change, made and classified as
`GOVERNANCE.md` of `loquitur-protocol` says.

## Errata in 0.1.1

These correct the text of release 0.1.0.

- `tests/signing_kit.py`: the docstring says that deterministic nonces (RFC 6979) are a choice
  of this test helper, which the protocol does not require.
- `CONTRIBUTING.md`: pull requests are merged with *Rebase and merge* only.
- `SECURITY.md` and `threat-model.md` §15 of the protocol: the private key of the demo
  issuer key `demo-key-1` is in the public history of `loquitur-schemas`; the key is treated
  as compromised, is retired and must never be trusted for anything. The example of the
  trust-registry schema still lists it as `active`, as release 0.1.0 published it, since a
  documentation release changes no schema; release 0.2 is planned to list it as `revoked`.
- `CONTRIBUTING.md`: Dependabot's commits carry Dependabot's own sign-off line, whose address
  is not that of their author, and the maintainer reads each before it is merged. The earlier
  text said that every commit carries a sign-off matching its author.
- `CODE_OF_CONDUCT.md`: a conduct report that involves a vulnerability goes through
  `SECURITY.md`, or through a private channel agreed with the maintainer. The earlier text
  spoke of a "secure reporting channel", which `SECURITY.md` does not offer.
- `README.md`, "Compatibility": continuous integration runs the suite on Linux only; the
  maintainer also runs it on Windows, with no published record. The earlier text said the
  suite passes on Windows, which nothing published records.
- `README.md`, "Relation to the specification": the conformance corpus holds vectors this
  package is meant to agree with, and no test of this repository runs them. The earlier text
  said the package is measured against the corpus.
- `docs/maintainers/REPOSITORY_LAYOUT.md`: the twin modules are kept in step by tests of
  `loquitur-verify-py` that compare the two repositories, and by the maintainer's checks, which
  are not published. The earlier text said the conformance corpus runs them.
- `README.md`, "Relation to the specification": the schema `$id` values and the domain prefixes,
  whose bytes begin with `LOQUITUR`, are fixed technical constants that identify formats; they
  are not a trademark claim and do not change if the project's name changes.
- `README.md`, "Use from Python": the example reads the document with `load_json_document`,
  which applies the protocol's input rules, and the text says that `validate_instance` checks a
  Python value against the schema and not against those rules, so that a value decoded with
  `json.loads` or built in memory can pass it and still be refused when read from a file. The
  earlier example decoded the document with `json.loads`. `tests/test_object_api_boundary.py`
  holds three such values.
- `src/loquitur/schemas/compatibility.py`: the module docstring gives, as an example of a
  breaking change, widening the grammar of an algorithm or key-type identifier, which the gate's
  tests make. The earlier example spoke of adding Ed25519 to an algorithm enum that 0.1 schemas
  must reject; the schemas have no such enum and admit any well-formed identifier, as
  `trust-registry-authorization.md` §10 of the protocol says.
- `src/loquitur/schemas/verdict_grounds.py`: the docstrings say that
  `verification_summary.schema.json` carries VG-1 and, through the enum that closes the entries
  of `reason_codes` to the catalog's codes, VG-2, as `verdict-grounds.md` states, and that the
  other five rules are applied by this module alone. The earlier text said the schema carries
  VG-1 only.
- `src/loquitur/schemas/registry_signing.py` and `README.md`, "Use from Python": the
  signing-message functions hold an entry to its schema, the calendar rule for its instants and
  input strictness, and not to the rest of its contract (`registry-link.md` §2 of the protocol):
  an entry whose free string is made only of whitespace, or whose verdict is not the one its
  reason codes derive (VG-3, VG-4), still yields a signing message, which both verifiers refuse.
  The earlier module docstring said that an entry the verifiers refuse never yields a signing
  message.
