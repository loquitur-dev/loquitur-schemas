# Changelog

All notable changes to `loquitur-schemas` are documented in this file.
The format follows Keep a Changelog conventions; the project targets
semantic versioning once the public API stabilizes.

## [0.1.1] - 2026-12-31

A documentation release of the 0.1 preview, with three fixes: the text output of
`loquitur-schema-validate`, the schema compatibility gate, and the TypeScript generator's refusal
of a schema it cannot map. It corrects and adds text, and adds
release and repository checks; it changes no rule, schema, reason-code catalog, vocabulary,
corpus, vector or verifier behavior. The package version is 0.1.1; the code of the package
differs from 0.1.0 in that number, in the fixes listed under "Fixed" and in the docstrings of
three modules listed under "Errata". `ERRATA.md` lists
the errata of this release. `CONFORMANCE_CONSUMER.json` still names `loquitur-protocol-0.1.0` and
the release set `loquitur-release-set-0.1.0`: release 0.1.1 of the protocol changes no normative
artifact, and the corpus is the same.

### Errata
These corrections change wording only. None changes behavior, a schema, the reason-code catalog,
a vocabulary or a vector.
- `tests/signing_kit.py`: the docstring says that deterministic nonces (RFC 6979) are a choice
  of this test helper, which the protocol does not require.
- `CONTRIBUTING.md`: pull requests are merged with *Rebase and merge* only.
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

### Changed
- `docs/maintainers/releasing.md`, "What is not claimed": only the wheel is reproducible. Two
  builds of the sdist from the same commit, with the same fixed epoch and pinned backend, give
  different bytes, so a rebuilt sdist cannot be checked against the released one by its digest;
  the released file is checked against `SHA256SUMS` and its attestation.
- `SECURITY.md`: the response times are set for one maintainer with no deputy; during an
  absence a report waits, and the 90 days count from the day it is received. The 90 days follow
  Google Project Zero's disclosure deadline, whose policy page is linked with the date it was
  read, and the process is based on ISO/IEC 29147 and ISO/IEC 30111.
- `README.md`: the status says that one person maintains the project and that the
  specification, the schemas package, both reference verifiers, their tools and their tests
  were written with the help of AI tools.
- `.github/workflows/ci.yml`, the `siblings` job: each sibling is checked out at a full commit
  SHA that the job names before the checkout and checks after it: on a tag, the sibling's tag of
  the same name, waited for up to 20 minutes; on a pull request, the sibling's branch of the same
  name as the pull request's, or else its default branch; on a push to the default branch, its
  default branch. The job read the head of each sibling's default branch on every run before.
  `tests/test_release_workflow.py` runs the step that names the commits and the step that
  checks them.
- `.github/workflows/ci.yml`, the `dco` job: a commit whose author is Dependabot, matched by name
  and address, is not held to a sign-off that matches its author, as `CONTRIBUTING.md` says of
  Dependabot's commits; every other commit still is. `tests/test_release_workflow.py` runs the
  step over commits it makes.
- `tools/release_build.py`: `preflight --tag` refuses a `CHANGELOG.md` heading without a date,
  or with a date that names no day of the calendar, as the release steps of
  `docs/maintainers/releasing.md` already required; without `--tag` the undated heading the
  default branch carries before a release still passes. The tag rule of the same page says so.

### Fixed
- `loquitur-schema-validate`: the text output escapes every character that is not printable in
  the error paths and messages it prints, which carry member names the author of the document
  chose, and in the usage errors it prints, and a character the output's encoding cannot carry is
  written as a backslash escape. A member name could before add a line that read exactly as
  `schema validation ok: ...`, send escape sequences to the terminal, or, on an output encoded in
  a Windows code page, end the command with a traceback. The exit status was and is `1` for a
  document the schema rejects, and the `--json` output is unchanged.
  `tests/test_cli_output_escaping.py` holds each case.
- `python -m loquitur.schemas.compatibility`: the gate compares each schema's `$id` and its root
  as it compares a nested schema, and reports as breaking a `$schema` other than Draft 2020-12 and
  any keyword it does not compare, at the root or nested, such as `not`, `$ref`, `if` or
  `minProperties`. It reported before `schema compatibility ok` and exited `0` for a changed `$id`,
  a root `oneOf` or such a keyword, which it did not read. The bundled schemas give the same result
  as before, and the baseline is unchanged. A root keyword whose value is `null`, such as
  `const: null`, is compared as present. `tests/test_schema_compatibility_gate.py` holds each case.
- `python -m loquitur.schemas.typescript`: a property schema with no `const`, `enum`, `type` or
  `oneOf` stops the generator with `TypeScriptGenerationError`, as its docstring said, instead of
  being declared `unknown` with nothing reported. A `oneOf` is still declared `unknown`, on
  purpose, and the docstring and the README now say so: in the bundled schemas that is
  `RegistryEntry.signature` alone. `status` and `verdict` are held to the same rule, and take the
  names `VerificationStatus` and `RegistryVerdict` only where their schema admits exactly those
  values. The declarations generated from the bundled schemas, and
  the copy `loquitur-verify-ts` locks, are unchanged.

### Security
- `SECURITY.md` and `threat-model.md` §15 of the protocol: the private key of the demo
  issuer key `demo-key-1` is in the public history of `loquitur-schemas`; the key is treated
  as compromised, is retired and must never be trusted for anything. The example of the
  trust-registry schema still lists it as `active`, as release 0.1.0 published it, since a
  documentation release changes no schema; release 0.2 is planned to list it as `revoked`.
- `pyproject.toml`: the `cryptography` floor is 50.0.0, the first release with no known advisory. The
  earlier floor, 48.0.1, admits releases affected by GHSA-m2h6-j472-rp4c and GHSA-jwv3-5hgf-82ww
  (X.509 verification, fixed in 49.0.0) and GHSA-g6cj-pr64-35w5 (PKCS#7 decryption, fixed in
  50.0.0); the package calls none of those functions. The `dependency-audit` job of `ci.yml` runs
  `pip-audit` over the dependencies and fails on a known advisory.

### Added
- `README.md`: a section "How this project is built", the same in the four repositories.
- `README.md`: the license section says that Apache-2.0 includes a patent license, that a
  recipient who chooses MIT does not receive it, and that the project makes no other patent
  commitment.
- `allowed_signers`: the public SSH key that signs release tags, and in
  `docs/maintainers/releasing.md` how to check a tag with it and what the maintainer does if
  the key is compromised.
- `tools/check_commit_messages.py`, run by the `dco` job of the CI: commit messages are held to
  the commit-message rules of the style, with Dependabot's commits exempt, Dependabot matched by
  name and address together, and to the shapes of personal data and credentials below. The
  public-boundary tool says that it does not read commit messages and names this check.
- The public-boundary tool holds every tracked text file to the shapes of personal data and
  credentials: an email address other than the maintainer's GitHub no-reply address,
  Dependabot's addresses, the project's reporting address and those of the domains reserved for
  examples and tests; a path under a user's home directory; and a token in the form of a common
  service (GitHub, AWS, Slack, npm, PyPI, Google). A finding names the kind, the file and the
  line, never the value.
- `REUSE.toml` and `LICENSES/`: the copyright and license of every file, in the REUSE 3.3
  format, as `NOTICE` states them; no file carries a header of its own. A CI job runs
  `reuse lint`.
- `STABILITY.md`, linked from the README: what may change before 1.0.0, how a change is
  announced, that a breaking change gets a new protocol version and earlier vectors stay
  published, the gates of a profile's 1.0.0, and that nothing should be used for real assets
  before an independent review. The same text is in the four repositories.
- `ERRATA.md`: the errata of each release, with the rule for what an erratum is.
- `docs/maintainers/releasing.md`: a release made with the other repositories follows the order
  that `docs/maintainers/releasing.md` of `loquitur-protocol` gives.

## [0.1.0] - 2026-10-20

First release of the `loquitur-schemas` package, a preview: it is not for use with real assets,
and its names and behavior can change in any 0.x release, as README.md states.

### Added
- The public JSON Schema contracts of the protocol objects `verification_summary`,
  `verification_receipt`, `change_summary`, `lineage_summary` and `coverage_summary`, and the
  registry commitment schemas `registry_entry` and `trust_registry`.
- Deterministic registry canonicalization helpers, the registry-entry signing message
  (Signing Envelope v2), and the message a root key signs over a trust registry. The protocol
  defines no earlier signing payload. Signing tools are not part of this release: no function
  takes a private key or produces a signature.
- The public reason-code catalog, and TypeScript declaration generation for the schema
  surface.
- The registered vocabularies of asset types, workflows and anchoring methods, with
  `load_registered_vocabulary` to read them and `value_status` to classify a value as known,
  unknown or invalid.
- `LoquiturSchemasError`, a base of every exception the package defines; each keeps its
  built-in base.
- The command `loquitur-schema-validate`, also run as `python -m loquitur.schemas`, and the
  modules `python -m loquitur.schemas.typescript` (declaration generator) and
  `python -m loquitur.schemas.compatibility` (a compatibility gate for CI).
