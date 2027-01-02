# peach-forensics

![peach](.github/peach_readme_banner.svg)

[![CI](https://github.com/kalink0/peach-forensics/actions/workflows/ci.yml/badge.svg)](https://github.com/kalink0/peach-forensics/actions/workflows/ci.yml)
[![Nightly](https://github.com/kalink0/peach-forensics/actions/workflows/nightly.yml/badge.svg)](https://github.com/kalink0/peach-forensics/actions/workflows/nightly.yml)
![Linux](https://img.shields.io/badge/linux-supported-success)
![Windows](https://img.shields.io/badge/windows-supported-success)
![macOS](https://img.shields.io/badge/macOS-supported-success)
[![Release](https://img.shields.io/github/v/release/kalink0/peach-forensics?display_name=tag)](https://github.com/kalink0/peach-forensics/releases)
[![License](https://img.shields.io/github/license/kalink0/peach-forensics)](https://github.com/kalink0/peach-forensics/blob/main/LICENSE)
![Rust](https://img.shields.io/badge/rust-edition%202024-orange)

A lean, local-first DFIR log workbench. Parses log sources into a
normalized, taggable timeline stored in DuckDB, with a Splunk-inspired search syntax
and a SQLite session layer for analyst tags. Rust + egui, no server, no cloud.

Runs standalone, or can be started and handed evidence paths by
[crush](https://github.com/kalink0/crush-forensics), then continues completely
independently (no IPC).

## Status

Currently implemented: AUL (`.logarchive`), EVTX, journald, Android Intrusion
Log (Advanced Protection Mode), and TOML-configurable text log parsing,
import-time and re-tag tagging, session persistence, portable
case export/import for handing a case to another analyst, downloadable updates
to the built-in tagging rule packs (**File → Rule packs...**, independent of
app releases — see [kalink0/peach-rules](https://github.com/kalink0/peach-rules)),
and CLI source handoff. See [docs/supported-sources.md](docs/supported-sources.md)
for the authoritative, up-to-date list of what actually works today.

## Download

Prebuilt binaries for Linux (x86_64 and aarch64), Windows, and macOS (universal — Apple Silicon and Intel in one binary) are attached to
every [GitHub release](https://github.com/kalink0/peach-forensics/releases) — no Rust
toolchain or build step needed. A [nightly build](https://github.com/kalink0/peach-forensics/releases/tag/nightly)
tracks `main` and is rebuilt automatically whenever new commits land.

### Package managers

**macOS (Homebrew)**
```bash
brew tap kalink0/forensics
brew trust kalink0/forensics
brew install peach-forensics
```

**Windows (Scoop)**
```powershell
scoop bucket add forensics https://github.com/kalink0/scoop-forensics
scoop install forensics/peach-forensics
```

**Windows (winget)**
```powershell
winget install kalink0.Peach
```

No native package for Linux yet — grab the binary from
[Releases](https://github.com/kalink0/peach-forensics/releases).

### Windows runtime requirement

None from v0.9.2 on — the C runtime is linked statically, so `peach.exe`
starts without the Microsoft Visual C++ Redistributable. Releases up to
v0.9.1 need the [Visual C++ Redistributable 2015-2022
(x64)](https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist)
installed and fail to start with a missing DLL error without it.

## Building and running

Building from source is only needed to modify peach yourself — see
[Download](#download) above for ready-to-run binaries.

Requires a Rust toolchain (stable) and a C/C++ compiler + CMake (DuckDB is compiled
from source on first build).

```sh
cargo build          # first build compiles bundled DuckDB — several minutes
cargo run             # build + launch the GUI
```

Local checks (mirrors CI):

```sh
just check            # cargo fmt --check + clippy -D warnings + test
just fmt               # auto-format
```

## CLI

```sh
peach --add-source <path> [--add-source <path> ...] [--cleanup-dir <path> ...] [--ephemeral-session]
```

`--add-source` pre-fills a source to load in the GUI (sourcetype is still confirmed
manually — peach never auto-detects a format). `--cleanup-dir` marks a directory
(e.g. a temp extraction dir `crush` created) to be deleted when peach closes; it's
only ever deleted if it resolves to somewhere under the OS temp directory.
`--ephemeral-session` disables session persistence for the run: the session's
`.duckdb`/`.sqlite` are written to a one-off temp directory instead of the
persistent sessions directory and removed on exit regardless of whether they hold
data — for evidence handed off from a temp extraction or a decrypted source, where
no durable unencrypted session copy should be left behind.

## Documentation

- [docs/user-guide.md](docs/user-guide.md) — how to use peach: loading sources,
  tagging rules, search syntax, sessions
- [docs/supported-sources.md](docs/supported-sources.md) — supported/planned source
  types
- [docs/rules-reference.md](docs/rules-reference.md) — every built-in tagging rule
  (AUL/EVTX/journald/intrusion_log), generated from the actual shipped rule
  files; also available fully offline in-app via **Help → Rules reference...**
- [CHANGELOG.md](CHANGELOG.md) — what changed in each release
- [i18n/README.md](i18n/README.md) — translating the interface (no Rust
  needed); English is the default, other languages are community-maintained

## Acknowledgements

Peach builds on the open-source and DFIR community. AUL (`.logarchive`) parsing
uses [macos-unifiedlogs](https://github.com/mandiant/macos-UnifiedLogs) by
[Mandiant](https://github.com/mandiant) (Apache-2.0); EVTX parsing uses
[evtx](https://github.com/omerbenamram/evtx) by
[@omerbenamram](https://github.com/omerbenamram) (MIT/Apache-2.0). The GUI is
built on [egui/eframe](https://egui.rs); the bulk timeline on
[DuckDB](https://duckdb.org) via `duckdb-rs`; the session layer on SQLite via
`rusqlite`. The in-app **Help → About → Acknowledgements** tab lists these main
dependencies; [THIRD-PARTY-LICENSES](THIRD-PARTY-LICENSES), included in every
download, is the complete list with all license texts.

The built-in tagging rule packs (`rules/examples/*.toml`) are built on
published research and primary sources, not re-derived from scratch. Curated
updates to them are published independently of Peach itself at
[kalink0/peach-rules](https://github.com/kalink0/peach-rules) — see
**File → Rule packs...** in the app, or that repo's own README for the bundle/
version format if you just want the rules for something other than Peach. What
changed in each pack is in [rules/CHANGELOG.md](rules/CHANGELOG.md), every version
of a single rule in [docs/rule-history.md](docs/rule-history.md).
The sources per family:

- **AUL** — most predicates sourced from ["Apple Unified Log Predicates in
  iLEAPP: The
  Reference"](https://leapps.org/blog-post?post=2026-08-01-unified-log-predicate-reference)
  by Alexis Brignoni and later [iLEAPP](https://github.com/abrignoni/iLEAPP)
  releases (MIT), with a handful of
  newer ones (dialed-number recovery, device orientation, Apple Watch
  Crown/button, CarPlay handshake, unlock endpoint and retention) from Tim
  Korver's [Thesis Friday](https://thesisfriday.com/) series and [search
  term and process
  cheatsheet](https://thesisfriday.com/unified-log-search-terms-cheatsheet/),
  and Lionel
  Notari's [ios-unifiedlogs.com](https://www.ios-unifiedlogs.com/). The
  macOS rules (`aul_macos_*`) follow [DLEAPP](https://github.com/abrignoni/DLEAPP)'s
  macOS Unified Log artifacts (MIT).
- **EVTX** — cross-checked against [Microsoft's official Security Auditing
  event
  reference](https://learn.microsoft.com/windows/security/threat-protection/auditing/)
  for each event ID, with a handful from JPCERT/CC's ["Detecting Lateral
  Movement through Tracking Event
  Logs"](https://www.jpcert.or.jp/english/pub/sr/DetectingLateralMovementThroughTrackingEventLogs_version2.pdf)
  report and PowerShell's own logging docs.
- **journald** — message text sourced directly from OpenSSH, sudo,
  shadow-utils, and systemd's own logging code.
- **Android Intrusion Log** — tag IDs and meanings from Android's own AOSP
  `SecurityLogTags.logtags`/`SecurityLog.java` (Apache-2.0), described in our
  own words. The JSON format and its key names were checked against two
  independent implementations, the [Mobile Verification
  Toolkit](https://github.com/mvt-project/mvt) (Amnesty International's
  Security Lab) and [ALEAPP](https://github.com/abrignoni/ALEAPP).
- **Apple Biome** — stream names and field meanings from iLEAPP's `biome*.py`
  modules (MIT). The SEGB reader is a Rust port of CCL Forensics'
  [ccl_segb](https://github.com/cclgroupltd/ccl-segb) (MIT).

See each rule file's own header comment for its specific citation, and
[docs/rules-reference.md](docs/rules-reference.md) for the full, generated
rule-by-rule breakdown.

Special thanks to [@dugeonlady](https://github.com/dugeonlady) for suggesting
the Rainbow theme in crush — Peach's Rainbow theme (*View → Theme → Rainbow*)
carries over the same cycle and colors. Forensics tools don't have to be grey.

![Rainbow theme cycling through colors](docs/assets/rainbow-theme.gif)

Parts of this software were developed with assistance from
[Claude AI / Claude Code](https://claude.ai) by Anthropic.

## Bugs and feature requests

Use [GitHub Issues](https://github.com/kalink0/peach-forensics/issues). Please
include the Peach version (shown in **Help → About**), your OS, and steps to
reproduce.
