#!/usr/bin/env python3
"""Fails if a packaged Peach download lacks the binary or the license files.

Run by release.yml and nightly.yml before anything is uploaded:

    python3 scripts/check_release_archive.py peach-linux-x86_64-v1.2.3.tar.gz

LICENSE and THIRD-PARTY-LICENSES must be at the top level of the archive and
identical to the ones in this checkout, and THIRD-PARTY-LICENSES must match
the current dependencies. Python standard library only.
"""

import sys
import tarfile
import zipfile
from pathlib import Path

import gen_third_party_licenses

REPO_ROOT = Path(__file__).resolve().parent.parent
LICENSE_FILES = ("LICENSE", "THIRD-PARTY-LICENSES")


def read_archive(path: Path) -> dict[str, bytes]:
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as zf:
            return {i.filename: zf.read(i) for i in zf.infolist() if not i.is_dir()}
    with tarfile.open(path) as tar:
        return {
            m.name.removeprefix("./"): tar.extractfile(m).read() for m in tar if m.isfile()
        }


def check_archive(path: Path) -> list[str]:
    content = read_archive(path)
    problems = []
    binary = "peach.exe" if path.suffix == ".zip" else "peach"
    if not content.get(binary):
        problems.append(f"{binary} is missing or empty")
    for name in LICENSE_FILES:
        if not content.get(name):
            problems.append(f"{name} is missing or empty")
        elif content[name] != (REPO_ROOT / name).read_bytes():
            problems.append(f"{name} differs from the one in the repository")
    return problems


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("usage: check_release_archive.py ARCHIVE...")
    gen_third_party_licenses.check()
    failed = False
    for arg in sys.argv[1:]:
        problems = check_archive(Path(arg))
        for problem in problems:
            print(f"{arg}: {problem}", file=sys.stderr)
        if not problems:
            print(f"{arg}: license files present")
        failed = failed or bool(problems)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
