#!/usr/bin/env python3
"""Generates docs/rules-reference.md from rules/examples/*.toml — reads the
actual TOML files (not a hand-transcribed summary), so it can't drift from
what's actually shipped — and docs/rule-history.md, one section per rule with
every version it had, built from rules/CHANGELOG.md. Run after adding/editing
a rule file, from anywhere: `python3 scripts/gen_rules_reference.py`.
`--check` only compares and exits 1 when either file is out of date."""

import argparse
import re
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = REPO_ROOT / "rules" / "examples"
CHANGELOG_PATH = REPO_ROOT / "rules" / "CHANGELOG.md"
OUT_PATH = REPO_ROOT / "docs" / "rules-reference.md"
HISTORY_PATH = REPO_ROOT / "docs" / "rule-history.md"
REPO_URL = "https://github.com/kalink0/peach-forensics"

FAMILIES = (
    ("aul_", "AUL"),
    ("evtx_", "EVTX"),
    ("journald_", "journald"),
    ("intrusion_log_", "Android Intrusion Log"),
    ("biome_", "Apple Biome"),
)


def load_rule(path: Path) -> dict:
    with open(path, "rb") as f:
        data = tomllib.load(f)
    rule = data["rule"]
    rule["_file"] = path.name
    return rule


def format_match(match: dict) -> str:
    parts = []
    for key, value in match.items():
        if key == "sourcetype":
            continue
        if key == "message_contains":
            if isinstance(value, list):
                items = "<br>".join(f"&bull; `{v}`" for v in value)
                parts.append(f"message contains any of:<br>{items}")
            else:
                parts.append(f"message contains `{value}`")
        elif key == "event_data" and isinstance(value, dict):
            pairs = "<br>".join(f"&bull; `{k}` = `{v}`" for k, v in value.items())
            parts.append(f"event data has:<br>{pairs}")
        elif key == "message_prefix":
            values = value if isinstance(value, list) else [value]
            items = "<br>".join(f"&bull; `{v}`" for v in values)
            parts.append(f"message starts with any of:<br>{items}")
        elif key == "message_like":
            values = value if isinstance(value, list) else [value]
            # A line break inside a pattern would end the table row.
            shown = [v.replace("\n", "\\n") for v in values]
            items = "<br>".join(f"&bull; `{v}`" for v in shown)
            parts.append(f"message is like any of (`%` = any text, case-insensitive):<br>{items}")
        elif key in ("process_name", "process_name_not"):
            values = value if isinstance(value, list) else [value]
            names = ", ".join(f"`{v}`" for v in values)
            verb = "is one of" if key == "process_name" else "is none of"
            parts.append(f"process name {verb} {names}")
        elif key in ("subsystem_prefix", "category_prefix"):
            field = key.removesuffix("_prefix")
            values = value if isinstance(value, list) else [value]
            items = "<br>".join(f"&bull; `{v}`" for v in values)
            parts.append(f"{field} starts with any of:<br>{items}")
        elif value == "":
            parts.append(f"`{key}` is empty")
        elif isinstance(value, bool):
            parts.append(f"`{key}` = `{str(value).lower()}`")
        else:
            parts.append(f"`{key}` = `{value}`")
    return "<br>".join(parts) if parts else "(sourcetype only)"


def build_table(rows: list[dict]) -> str:
    lines = [
        "| Rule name | Match | Tag | Description |",
        "|---|---|---|---|",
    ]
    for r in rows:
        name = r["name"]
        desc = r.get("description", "")
        tag = r["tag"]["value"]
        match = format_match(r["match"])
        lines.append(f"| [`{name}`](rule-history.md#{name}) | {match} | `{tag}` | {desc} |")
    return "\n".join(lines)


# `rule_name` vN, optionally → vM; `rule_name` (was vN) — the same notation the
# Rust test in src/tagging/rules_changelog.rs replays.
VERSION_TOKEN = re.compile(r"`([a-z0-9_]+)` v(\d+)(?: → v(\d+))?")
REMOVED_TOKEN = re.compile(r"`([a-z0-9_]+)` \(was v(\d+)\)")
BACKTICKED = re.compile(r"`([a-z0-9_]+)`")


def changelog_anchor(heading: str) -> str:
    """GitHub's heading anchor: lowercase, punctuation other than `-` and
    spaces dropped, spaces to `-` ("v5 - 2027-01-01" → "v5---2027-01-01")."""
    kept = re.sub(r"[^a-z0-9 \-]", "", heading.lower())
    return kept.replace(" ", "-")


def rule_events(changelog: str, known_names: set[str]) -> dict[str, list[dict]]:
    """Per rule name, every changelog entry that concerns it, in file order
    (newest pack first): added, changed, removed, and notes naming it."""
    events: dict[str, list[dict]] = {}
    pack = None
    sub = None
    for line in changelog.splitlines():
        if line.startswith("## "):
            heading = line[3:].strip()
            label = "Unreleased" if heading == "Unreleased" else heading.split(" - ")[0]
            date = "" if heading == "Unreleased" else heading.split(" - ", 1)[1]
            pack = {"label": label, "date": date, "anchor": changelog_anchor(heading)}
            sub = None
            continue
        if line.startswith("### "):
            sub = line[4:].strip()
            continue
        if pack is None or not line.startswith("- "):
            continue
        text = line[2:]
        if sub == "Added":
            first = VERSION_TOKEN.search(text)
            desc = text[: first.start()].rstrip(" :") if first else ""
            for m in VERSION_TOKEN.finditer(text):
                events.setdefault(m[1], []).append(
                    {"pack": pack, "kind": "added", "version": m[2], "text": desc}
                )
        elif sub == "Changed":
            for m in VERSION_TOKEN.finditer(text):
                if m[3]:
                    what = text.split(" — ", 1)[1] if " — " in text else ""
                    events.setdefault(m[1], []).append(
                        {"pack": pack, "kind": "changed", "from": m[2], "version": m[3], "text": what}
                    )
        elif sub == "Removed":
            for m in REMOVED_TOKEN.finditer(text):
                what = text.split(" — ", 1)[1] if " — " in text else ""
                events.setdefault(m[1], []).append(
                    {"pack": pack, "kind": "removed", "version": m[2], "text": what}
                )
        else:
            for name in dict.fromkeys(BACKTICKED.findall(text)):
                if name in known_names:
                    events.setdefault(name, []).append({"pack": pack, "kind": "note", "text": text})
    return events


def build_history(rules: list[dict], changelog: str) -> str:
    current = {r["name"]: r for r in rules}
    all_names = set(current)
    events = rule_events(changelog, all_names)
    all_names |= set(events)

    out = [
        "# Rule history",
        "",
        "Every version each built-in tagging rule has had, and what changed. Find a "
        "rule by its name with your browser's search (Ctrl+F / ⌘F); on GitHub, the "
        "outline button at the top of this page lists every rule. Peach's Activity Log "
        "records which version of each rule set tags in a load or re-tag: look that "
        "version up here. \"File history\" shows the exact text of the rule file at "
        "every change.",
        "",
        "A re-tag replaces all rule-based tags with the result of the active rules, so "
        "a rule that changed between two runs can tag different entries. Analyst tags "
        "and notes are not affected.",
        "",
        "Generated by `scripts/gen_rules_reference.py` from "
        "[rules/CHANGELOG.md](../rules/CHANGELOG.md) and `rules/examples/*.toml`; "
        "don't edit by hand. Match conditions of the current versions: "
        "[rules-reference.md](rules-reference.md).",
        "",
    ]
    for prefix, family in FAMILIES:
        names = sorted(n for n in all_names if n.startswith(prefix))
        if not names:
            continue
        out += [f"## {family} ({len(names)})", ""]
        for name in names:
            out += [f"### {name}", ""]
            rule = current.get(name)
            if rule:
                path = f"rules/examples/{rule['_file']}"
                out.append(
                    f"Current version **v{rule['version']}** · tag `{rule['tag']['value']}` · "
                    f"[rule file](../{path}) · [file history]({REPO_URL}/commits/main/{path})"
                )
            else:
                out.append("No longer shipped.")
            out.append("")
            for e in events.get(name, []):
                p = e["pack"]
                label = "unreleased changes" if p["label"] == "Unreleased" else f"pack {p['label']}"
                where = f"[{label}](../rules/CHANGELOG.md#{p['anchor']})"
                if p["date"]:
                    where += f" ({p['date']})"
                text = e["text"]
                if text and text[-1] not in ".)":
                    text += "."
                if e["kind"] == "added":
                    out.append(f"- **v{e['version']}** — added in {where}. {text}".rstrip())
                elif e["kind"] == "changed":
                    out.append(f"- **v{e['from']} → v{e['version']}** — {where}: {text}".rstrip())
                elif e["kind"] == "removed":
                    out.append(f"- **removed** (was v{e['version']}) — {where}. {text}".rstrip())
                else:
                    out.append(f"- Note in {where}: {text}")
            if not events.get(name):
                out.append("- Not listed in any rule pack yet.")
            out.append("")
    return "\n".join(out)


def write_or_check(path: Path, content: str, check: bool) -> bool:
    """Writes `content`, or with `check` only reports whether it differs."""
    if check:
        current = path.read_text() if path.exists() else None
        if current != content:
            print(f"{path.relative_to(REPO_ROOT)} is out of date — run python3 scripts/gen_rules_reference.py")
            return False
        return True
    path.write_text(content)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="only check that the generated files are current")
    args = parser.parse_args()

    aul_files = sorted(RULES_DIR.glob("aul_*.toml"))
    evtx_files = sorted(RULES_DIR.glob("evtx_*.toml"))
    journald_files = sorted(RULES_DIR.glob("journald_*.toml"))
    intrusion_log_files = sorted(RULES_DIR.glob("intrusion_log_*.toml"))
    biome_files = sorted(RULES_DIR.glob("biome_*.toml"))

    aul_rules = [load_rule(p) for p in aul_files]
    evtx_rules = [load_rule(p) for p in evtx_files]
    journald_rules = [load_rule(p) for p in journald_files]
    intrusion_log_rules = [load_rule(p) for p in intrusion_log_files]
    biome_rules = [load_rule(p) for p in biome_files]

    aul_rules.sort(key=lambda r: r["name"])
    evtx_rules.sort(key=lambda r: r["match"].get("event_id", 0))
    journald_rules.sort(key=lambda r: r["name"])
    intrusion_log_rules.sort(key=lambda r: r["name"])
    biome_rules.sort(key=lambda r: r["name"])

    out = []
    out.append("# Tagging Rule Reference")
    out.append("")
    out.append(
        "Generated from `rules/examples/*.toml` — the actual shipped rule "
        "files, not a hand-transcribed summary that can drift from them. "
        "Regenerate (`python3 scripts/gen_rules_reference.py`) after "
        "adding/editing a rule file rather than hand-editing this doc "
        "directly. Every version a rule has had: click its name, or see "
        "[rule-history.md](rule-history.md)."
    )
    out.append("")
    out.append(
        "All five packs below ship **embedded in the binary itself** "
        "(`build.rs` + `src/tagging/builtin.rs`) and every rule in them is "
        "enabled by default — see [user-guide.md](user-guide.md#tagging) "
        "for the \"Built-in rules...\" picker that lets you enable/disable "
        "individual rules rather than only a whole pack at once."
    )
    out.append("")
    out.append(f"## AUL pattern-of-life rules ({len(aul_rules)})")
    out.append("")
    out.append(
        "Most predicates sourced from [\"Apple Unified Log Predicates in "
        "iLEAPP: The Reference\"](https://leapps.org/blog-post?post=2026-08-01-unified-log-predicate-reference) "
        "(Alexis Brignoni), with a handful of newer, higher-precision ones "
        "from Tim Korver's [Thesis Friday](https://thesisfriday.com/) "
        "series and his [search term and process cheatsheet]"
        "(https://thesisfriday.com/unified-log-search-terms-cheatsheet/) "
        "instead. AirDrop, share sheet and media playback follow iLEAPP's "
        "selections by Apple's log format strings, and the `aul_macos_*` "
        "rules follow [DLEAPP](https://github.com/abrignoni/DLEAPP)'s macOS "
        "Unified Log artifacts — see each rule file's header comment for the "
        "specific citation either way. Every rule matches "
        "`sourcetype = \"aul\"`."
    )
    out.append("")
    out.append(build_table(aul_rules))
    out.append("")
    out.append(f"## EVTX rules ({len(evtx_rules)})")
    out.append("")
    out.append(
        "Security-Auditing events are cross-checked against [Microsoft's "
        "official Security Auditing event reference](https://learn.microsoft.com/windows/security/threat-protection/auditing/); "
        "the Remote Desktop / Terminal Services and kernel events rest on the "
        "providers' own manifest texts and EricZimmerman's EvtxECmd maps — see "
        "each rule file's header comment for its specific citation and for "
        "whether it was checked against real records. Every rule matches "
        "`sourcetype = \"evtx\"`; "
        "companion to the built-in EVTX message templates (see "
        "[field-extraction.md](field-extraction.md#message-templates-evtx))."
    )
    out.append("")
    out.append(build_table(evtx_rules))
    out.append("")
    out.append(f"## journald rules ({len(journald_rules)})")
    out.append("")
    out.append(
        "Message text sourced directly from the logging daemons' own "
        "source (OpenSSH, sudo, shadow-utils) rather than re-derived from "
        "memory — see each rule file's header comment for the specific "
        "citation. Every rule matches `sourcetype = \"journald\"` and scopes "
        "itself to a specific `process` (journald's `SYSLOG_IDENTIFIER`), "
        "since message text alone is the only signal journald offers — "
        "unlike EVTX's structured `event_id`."
    )
    out.append("")
    out.append(build_table(journald_rules))
    out.append("")
    out.append(f"## Android Intrusion Log rules ({len(intrusion_log_rules)})")
    out.append("")
    out.append(
        "For Android's Advanced Protection Mode \"Intrusion Logging\" "
        "feature (Android 16+, built by Google with [Amnesty International's "
        "Security Lab](https://securitylab.amnesty.org/latest/2026/05/android-intrusion-logging-as-a-new-source-of-data-for-consensual-forensic-analysis/) "
        "for spyware forensics) — one rule per Android SecurityLog tag plus "
        "`dns_event`/`connect_event`. Tag IDs and meanings come from Android's "
        "own AOSP `SecurityLogTags.logtags`/`SecurityLog.java` (Apache-2.0), "
        "described in our own words. The JSON format and its key names were "
        "checked against two independent tools, Amnesty's own [Mobile "
        "Verification Toolkit](https://github.com/mvt-project/mvt) and "
        "[ALEAPP](https://github.com/abrignoni/ALEAPP); some keys differ from "
        "AOSP's event names — see each rule file's header comment. Every rule "
        "matches `sourcetype = \"intrusion_log\"`."
    )
    out.append("")
    out.append(build_table(intrusion_log_rules))
    out.append("")
    out.append(f"## Apple Biome rules ({len(biome_rules)})")
    out.append("")
    out.append(
        "Stream names and field semantics sourced from iLEAPP's `biome*.py` "
        "artifact modules (MIT). The SEGB v1/v2 envelope format decoded "
        "underneath these streams is a Rust port of [CCL Forensics' "
        "ccl_segb project](https://github.com/cclgroupltd/ccl-segb) (MIT) — "
        "see [docs/design/biome-rule-pack-research.md](design/biome-rule-pack-research.md) "
        "for the full sourcing and scope rationale, including why SEGB v1 "
        "isn't supported yet. Every rule matches `sourcetype = \"biome\"`; "
        "most match on the normalized `stream` field alone (Tier 1 — no "
        "payload decoding needed), a handful also match on a "
        "stream-conditioned normalized key like `bundle_id`/`app_id` (Tier "
        "2 — see [supported-sources.md](supported-sources.md#biome-segb))."
    )
    out.append("")
    out.append(build_table(biome_rules))
    out.append("")

    all_rules = aul_rules + evtx_rules + journald_rules + intrusion_log_rules + biome_rules
    history = build_history(all_rules, CHANGELOG_PATH.read_text())
    ok = write_or_check(OUT_PATH, "\n".join(out), args.check)
    ok = write_or_check(HISTORY_PATH, history, args.check) and ok
    if args.check:
        if not ok:
            sys.exit(1)
        print("rules-reference.md and rule-history.md are up to date")
        return
    print(
        f"wrote {OUT_PATH} and {HISTORY_PATH} ({len(aul_rules)} AUL + {len(evtx_rules)} EVTX + "
        f"{len(journald_rules)} journald + {len(intrusion_log_rules)} "
        f"intrusion_log + {len(biome_rules)} biome rules)"
    )


if __name__ == "__main__":
    main()
