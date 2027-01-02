# Contributing to Peach

Thanks for your interest in contributing. This document covers how to set up a development environment, run the checks CI runs, and submit changes.

## Development setup

```bash
git clone https://github.com/kalink0/peach-forensics.git
cd peach-forensics
cargo build          # first build compiles bundled DuckDB and SQLite from source — several minutes
cargo run             # build + launch the GUI
```

Requires a Rust toolchain (stable) and a C/C++ compiler + CMake — DuckDB and SQLite are both compiled from source via their `bundled` Cargo features, not linked against system libraries. See the [README](README.md#building-and-running) for details.

## Running the checks

```bash
just check            # license list, rules docs, fmt --check, clippy -D warnings, tests — same as CI
just fmt               # auto-format
```

Or individually: `python3 scripts/gen_third_party_licenses.py --check`, `python3 scripts/gen_rules_reference.py --check`, `cargo fmt --all -- --check`, `cargo clippy --all-targets --all-features -- -D warnings`, `cargo test --all-features`. CI runs them on every pull request (and when started by hand) — a pull request should pass all of them before review.

## Builds

**Stable releases** are cut by publishing a GitHub Release (with a version tag); `release.yml` then builds and attaches binaries for Linux, Windows, and macOS (Apple Silicon and Intel).

**Nightly builds** run automatically at 02:00 UTC via `nightly.yml`, tracking `main`, and produce pre-release artifacts for the same three platforms — see the [`nightly` tag](https://github.com/kalink0/peach-forensics/releases/tag/nightly).

## Adding a source type or parser

`LogParser` (`src/parsers/mod.rs`) is the extension point for a new sourcetype — see the existing wrappers (`src/parsers/evtx.rs`, `aul.rs`, `journald.rs`, `intrusion_log.rs`, `text_config.rs`) for the pattern each one follows. If your change adds a new column extracted from a sourcetype's `fields` JSON (the way Host/Process/Event ID/Subsystem/Category already work), [docs/field-extraction.md](docs/field-extraction.md#adding-a-new-extracted-field) has a step-by-step checklist for that specific case.

## Adding a tagging rule

The built-in AUL/EVTX/journald/intrusion_log rule packs live in `rules/examples/*.toml` — see
[docs/user-guide.md#tagging](docs/user-guide.md#tagging) for the full TOML format
(`[rule]`/`[rule.match]`/`[rule.tag]`, match keys, `message_contains`'s OR-list
semantics). To add or extend one:

1. New rule: `rules/examples/<sourcetype>_<name>.toml`, matching the naming already
   used in that directory. Extending an existing rule's `message_contains` list:
   just add to the array in place, same file.
2. Every rule needs `version = "1"` in `[rule]` (bump it, e.g. `"2"`, when editing an
   *existing* rule's `match`/`tag` semantics — this is what the "Rule packs..." update
   preview diffs against, see
   [docs/user-guide.md#updating-the-built-in-rule-packs](docs/user-guide.md#updating-the-built-in-rule-packs)).
   A brand-new rule starts at `"1"`.
3. List the change in [rules/CHANGELOG.md](rules/CHANGELOG.md) under `## Unreleased`:
   a new rule under `### Added` as `` `rule_name` v1 ``, a version bump under
   `### Changed` as `` `rule_name` v1 → v2 `` with one sentence on what it now matches
   differently, a deleted rule under `### Removed` as `` `rule_name` (was v2) ``. A test
   replays the changelog and fails if it doesn't match the shipped rule files.
4. Cite where the predicate/message text actually came from in a header comment —
   prefer the real source (official docs, the tool's own logging code, a specific
   research write-up) over a paraphrased summary; see any existing rule file for the
   citation style.
5. Add or extend a test in `src/tagging/rule.rs`/`src/tagging/builtin.rs` matching the
   new predicate against a realistic message/record, not just that the TOML parses.
6. Run `python3 scripts/gen_rules_reference.py` afterward to regenerate
   `docs/rules-reference.md` and `docs/rule-history.md` from the shipped files and
   `rules/CHANGELOG.md` — don't hand-edit them. CI fails when they are out of date.

Rules are edited here, in `peach-forensics` — not in
[kalink0/peach-rules](https://github.com/kalink0/peach-rules), which only publishes
versioned snapshots of this directory as downloadable bundles and has no rule content
of its own. Before a pack is built, rename `## Unreleased` in `rules/CHANGELOG.md` to
`## vN - YYYY-MM-DD` in the commit the pack is built from; `scripts/publish_rule_pack.py`
refuses to build without that section and puts it at the top of the pack's release
notes.

## Third-party licenses

Every download contains `LICENSE` and `THIRD-PARTY-LICENSES`. After changing
dependencies, `about.toml` or anything under `licenses/`, regenerate the latter:

    cargo install --locked cargo-about@0.9.3 --features cli
    python3 scripts/gen_third_party_licenses.py

This compiles no part of Peach. CI fails if the file is stale, and the release and
nightly builds fail if an archive lacks either file. If a DuckDB update bundles a new
DuckDB version, the script asks for the matching library licenses under
`licenses/duckdb/`. Code ported from another project needs its copyright line and
license text under `licenses/ported/`.

## Submitting changes

- Open an issue first for significant changes so we can agree on the approach before you write code.
- Keep pull requests focused — one feature or fix per PR.
- Add or update tests for any changed parser, tagging rule, or core query logic. Peach is forensic software: test coverage isn't a nice-to-have here, it's part of what makes its output verifiable — see [docs/supported-sources.md](docs/supported-sources.md) for the standard every parser is already held to.
- Follow the existing code style (`cargo fmt`-enforced, nothing to configure by hand).

## Forensic data

Do **not** include real device acquisitions, case data, or personal information in tests, examples, or issue reports. Use synthetic or purpose-built test fixtures only (see `tests/fixtures/`).

## Reporting bugs

Use [GitHub Issues](https://github.com/kalink0/peach-forensics/issues). Include the Peach version (shown in **Help → About**), your OS, and steps to reproduce. For security vulnerabilities, see [SECURITY.md](SECURITY.md) instead.
