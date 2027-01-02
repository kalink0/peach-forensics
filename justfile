# Local checks that mirror what CI runs — run before pushing.

# Run everything CI checks.
check: licenses-check rules-docs-check fmt-check clippy test

# Fail if docs/rules-reference.md or docs/rule-history.md is out of date.
rules-docs-check:
    python3 scripts/gen_rules_reference.py --check

# Regenerate docs/rules-reference.md and docs/rule-history.md.
rules-docs:
    python3 scripts/gen_rules_reference.py

# Fail if THIRD-PARTY-LICENSES does not match the dependencies.
licenses-check:
    python3 scripts/gen_third_party_licenses.py --check

# Regenerate THIRD-PARTY-LICENSES (needs cargo-about, see CONTRIBUTING.md).
licenses:
    python3 scripts/gen_third_party_licenses.py

# Format the codebase.
fmt:
    cargo fmt --all

# Fail if the codebase is not formatted.
fmt-check:
    cargo fmt --all -- --check

# Lint with warnings promoted to errors.
clippy:
    cargo clippy --all-targets --all-features -- -D warnings

# Run the test suite.
test:
    cargo test --all-features

# Build the project.
build:
    cargo build --all-features
