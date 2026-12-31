#!/usr/bin/env python3
"""Generates THIRD-PARTY-LICENSES, the license texts shipped in every Peach
download next to LICENSE.

Sources:
- cargo-about (about.toml): every Rust crate in the shipped binary, for all
  release targets.
- Files inside the crates that cargo-about does not collect: NOTICE files,
  and the files in `EXTRA_CRATE_FILES`.
- licenses/: texts no crate ships - the C/C++ libraries bundled with DuckDB,
  crates published without a license file, ported code, Rust's std.

Run after changing dependencies, about.toml or licenses/:

    python3 scripts/gen_third_party_licenses.py

Needs cargo and `cargo install --locked cargo-about@0.9.3 --features cli`. Compiles nothing.

`--check` needs neither: it only compares the fingerprint stored in
THIRD-PARTY-LICENSES with the current inputs, and is what CI runs. Peach's
own version is not part of the fingerprint, so a version bump alone does not
make the file stale.
"""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tarfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LICENSES_DIR = REPO_ROOT / "licenses"
OUT_PATH = REPO_ROOT / "THIRD-PARTY-LICENSES"
FINGERPRINT_LABEL = "Input fingerprint: "
RULE = "=" * 78
THIN = "-" * 78

# License files that apply in addition to what cargo-about picks up.
EXTRA_CRATE_FILES = {
    "ring": [
        "LICENSE",
        "LICENSE-BoringSSL",
        "LICENSE-other-bits",
        "src/polyfill/once_cell/LICENSE-MIT",
    ],
    "dpi": ["LICENSE-LIBM-MIT"],
    "libm": ["LICENSE.txt"],
    "epaint_default_fonts": [
        "fonts/Hack-Regular.txt",
        "fonts/emoji-icon-font-mit-license.txt",
    ],
}

# Crates for which cargo-about finds no license text of their own and falls
# back to a generic one without a copyright line, mapped to where the real
# notice is. Anything else in that situation fails the run.
COVERED_ELSEWHERE = {
    "block2": "licenses/crates/objc2.txt",
    "objc-sys": "licenses/crates/objc2.txt",
    "objc2": "licenses/crates/objc2.txt",
    "objc2-app-kit": "licenses/crates/objc2.txt",
    "objc2-encode": "licenses/crates/objc2.txt",
    "objc2-foundation": "licenses/crates/objc2.txt",
    "dispatch": "licenses/crates/dispatch.txt",
    "harfrust": "licenses/crates/harfrust.txt",
    "dpi": "EXTRA_CRATE_FILES",
    "libm": "EXTRA_CRATE_FILES",
    "duckdb": "libduckdb-sys, same repository and license file",
}

# Licenses whose standard text has no copyright line to fill in.
COMPLETE_WITHOUT_COPYRIGHT_LINE = {"Apache-2.0", "BSL-1.0", "CC0-1.0"}


def read_text(path: Path) -> str:
    text = path.read_bytes().decode("utf-8", errors="replace")
    return text.replace("\r\n", "\n").strip("\n")


def fingerprint() -> str:
    """Hash over everything the output depends on, independent of line
    endings and of Peach's own version."""
    digest = hashlib.sha256()
    lock = read_text(REPO_ROOT / "Cargo.lock")
    lock, count = re.subn(r'(name = "peach"\nversion = )"[^"]*"', r'\1""', lock)
    if count != 1:
        raise SystemExit("Cargo.lock: expected exactly one package named peach")
    inputs = [("Cargo.lock", lock)]
    paths = [REPO_ROOT / "about.toml", Path(__file__).resolve()]
    paths += (p for p in LICENSES_DIR.rglob("*") if p.is_file())
    for path in paths:
        inputs.append((path.relative_to(REPO_ROOT).as_posix(), read_text(path)))
    for name, text in sorted(inputs):
        digest.update(f"{name}\0{text}\0".encode())
    return digest.hexdigest()


def check() -> None:
    if not OUT_PATH.is_file():
        raise SystemExit(f"{OUT_PATH.name} is missing")
    match = re.search(
        rf"^{FINGERPRINT_LABEL}([0-9a-f]{{64}})$", read_text(OUT_PATH), re.MULTILINE
    )
    if not match or match.group(1) != fingerprint():
        raise SystemExit(
            f"{OUT_PATH.name} does not match Cargo.lock, about.toml, licenses/ or its "
            "generator - run: python3 scripts/gen_third_party_licenses.py"
        )
    print(f"{OUT_PATH.name} is up to date")


def cargo_about() -> dict:
    result = subprocess.run(
        [
            "cargo", "about", "generate", "--locked", "--all-features", "--fail",
            "--format", "json",
        ],
        cwd=REPO_ROOT,
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    return json.loads(result.stdout)


def crate_dir(package: dict) -> Path:
    return Path(package["manifest_path"]).parent


def duckdb_section(package: dict) -> list[str]:
    """The licenses of the libraries inside the DuckDB source bundle, after
    checking that licenses/duckdb/ matches the bundled version exactly."""
    # libduckdb-sys encodes DuckDB 1.5.5 as 1.10505.x.
    encoded = int(package["version"].split(".")[1])
    version = f"v{encoded // 10000}.{encoded // 100 % 100}.{encoded % 100}"
    directory = LICENSES_DIR / "duckdb" / version
    if not directory.is_dir():
        raise SystemExit(
            f"libduckdb-sys {package['version']} bundles DuckDB {version}, but {directory} "
            f"does not exist - copy third_party/*/LICENSE from the duckdb {version} tag"
        )
    with tarfile.open(crate_dir(package) / "duckdb.tar.gz") as tar:
        bundled = {
            m.group(1)
            for name in tar.getnames()
            if (m := re.search(r"(?:^|/)third_party/([^/]+)/", name))
        }
    texts = {p.stem: p for p in directory.glob("*.txt")}
    listed = {name for name in texts if not name.startswith("_")}
    if bundled != listed:
        raise SystemExit(
            f"{directory}: missing {sorted(bundled - listed)}, "
            f"not bundled {sorted(listed - bundled)}"
        )
    out = [RULE, f"C/C++ LIBRARIES BUNDLED WITH DUCKDB {version}", RULE, ""]
    for name in sorted(texts, key=lambda n: (n.startswith("_"), n)):
        out += [THIN, f"DuckDB: {name.lstrip('_')}", THIN, "", read_text(texts[name]), ""]
    return out


def generate(label: str) -> str:
    data = cargo_about()
    packages = sorted(
        (c["package"] for c in data["crates"] if c["package"]["name"] != "peach"),
        key=lambda p: (p["name"], p["version"]),
    )
    licenses = [
        (lic, sorted({(u["crate"]["name"], u["crate"]["version"]) for u in lic["used_by"]}))
        for lic in data["licenses"]
    ]
    uncovered = sorted(
        {
            name
            for lic, users in licenses
            if not lic.get("source_path") and lic["id"] not in COMPLETE_WITHOUT_COPYRIGHT_LINE
            for name, _ in users
        }
        - {"peach"}
        - set(COVERED_ELSEWHERE)
    )
    if uncovered:
        raise SystemExit(
            f"no license text with a copyright line found for: {', '.join(uncovered)} - add "
            "it under licenses/crates/ and list the crate in COVERED_ELSEWHERE"
        )

    out = [
        f"THIRD-PARTY LICENSES - {label}",
        "",
        "Peach itself is licensed under the Apache License 2.0, see LICENSE. It",
        "contains the third-party software and fonts below, under their own licenses.",
        "Generated by scripts/gen_third_party_licenses.py, do not edit by hand. Covers",
        "the Linux, Windows and macOS downloads together, so not every component is in",
        "every download.",
        "",
        f"{FINGERPRINT_LABEL}{fingerprint()}",
        "",
        "Contents:",
        "  1. Ported code and rule sources",
        "  2. Rust crates: overview",
        "  3. Rust crates: license texts",
        "  4. Rust crates: additional notices, fonts",
        "  5. C/C++ libraries bundled with DuckDB",
        "  6. Rust standard library",
        "",
        "SQLite, bundled through libsqlite3-sys, is in the public domain.",
        "",
        "Source code of components under the Mozilla Public License 2.0:",
    ]
    for lic, users in licenses:
        if lic["id"] == "MPL-2.0":
            out += [f"  https://crates.io/crates/{n}/{v} (unmodified)" for n, v in users]
    out += ["", RULE, "PORTED CODE AND RULE SOURCES", RULE, ""]
    for path in sorted((LICENSES_DIR / "ported").glob("*.txt")):
        out += [THIN, path.stem, THIN, "", read_text(path), ""]

    out += [RULE, "RUST CRATES: OVERVIEW", RULE, ""]
    for package in packages:
        license_expr = package.get("license") or "see license text"
        out.append(f"{package['name']} {package['version']} - {license_expr}")
        if package.get("repository"):
            out.append(f"    {package['repository']}")
    out.append("")

    out += [RULE, "RUST CRATES: LICENSE TEXTS", RULE, ""]
    for lic, users in sorted(licenses, key=lambda item: (item[0]["id"], item[1], item[0]["text"])):
        users = [(n, v) for n, v in users if n != "peach"]
        if not users:
            continue
        out += [THIN, f"{lic['name']} ({lic['id']}), used by:"]
        out += [f"  {name} {version}" for name, version in users]
        out += [THIN, "", lic["text"].replace("\r\n", "\n").strip("\n"), ""]

    out += [RULE, "RUST CRATES: ADDITIONAL NOTICES, FONTS", RULE, ""]
    for path in sorted((LICENSES_DIR / "crates").glob("*.txt")):
        out += [THIN, path.stem, THIN, "", read_text(path), ""]
    # Crates of one workspace ship the same NOTICE: print each text once.
    extra: dict[str, list[str]] = {}
    for package in packages:
        root = crate_dir(package)
        files = sorted(p for p in root.iterdir() if p.name.upper().startswith("NOTICE"))
        for name in EXTRA_CRATE_FILES.get(package["name"], []):
            if not (root / name).is_file():
                raise SystemExit(f"{package['name']} {package['version']} no longer ships {name}")
            files.append(root / name)
        for path in files:
            source = f"{package['name']} {package['version']}: {path.relative_to(root).as_posix()}"
            extra.setdefault(read_text(path), []).append(source)
    for text, sources in extra.items():
        out += [THIN, *sources, THIN, "", text, ""]

    duckdb = [p for p in packages if p["name"] == "libduckdb-sys"]
    if len(duckdb) != 1:
        raise SystemExit("expected exactly one libduckdb-sys in the dependency tree")
    out += duckdb_section(duckdb[0])
    out += [RULE, "RUST STANDARD LIBRARY", RULE, "", read_text(LICENSES_DIR / "rust-std.txt"), ""]
    # Form feeds and trailing blanks in some upstream texts carry no meaning.
    return "\n".join(line.rstrip() for line in "\n".join(out).split("\n")).rstrip("\n") + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="only check that the file is current")
    parser.add_argument("--output", type=Path, default=OUT_PATH)
    parser.add_argument("--label", default="Peach", help='name in the title, e.g. "Peach v0.12.0"')
    args = parser.parse_args()
    if args.check:
        check()
        return
    text = generate(args.label)
    args.output.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {args.output} ({len(text.encode()) // 1024} KiB)")


if __name__ == "__main__":
    sys.exit(main())
