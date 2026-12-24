#!/usr/bin/env python3
"""Generates docs/rules-reference.md from rules/examples/*.toml — reads the
actual TOML files (not a hand-transcribed summary), so it can't drift from
what's actually shipped. Run after adding/editing a rule file, from
anywhere: `python3 scripts/gen_rules_reference.py`."""

import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RULES_DIR = REPO_ROOT / "rules" / "examples"
OUT_PATH = REPO_ROOT / "docs" / "rules-reference.md"


def load_rule(path: Path) -> dict:
    with open(path, "rb") as f:
        data = tomllib.load(f)
    return data["rule"]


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
        lines.append(f"| `{name}` | {match} | `{tag}` | {desc} |")
    return "\n".join(lines)


def main():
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
        "directly."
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
        "`dns_event`/`connect_event`. Tag IDs and descriptions sourced from "
        "Android's own AOSP `SecurityLogTags.logtags`/`SecurityLog.java` "
        "(Apache-2.0); the JSON format and each event's tag key "
        "cross-confirmed against two independent tools that parse real "
        "device exports of the same format — Amnesty's own [Mobile "
        "Verification Toolkit](https://github.com/mvt-project/mvt) and "
        "[ALEAPP](https://github.com/abrignoni/ALEAPP) — see each rule "
        "file's header comment for the specific citation. Every rule "
        "matches `sourcetype = \"intrusion_log\"`."
    )
    out.append("")
    out.append(build_table(intrusion_log_rules))
    out.append("")
    out.append(f"## Apple Biome rules ({len(biome_rules)})")
    out.append("")
    out.append(
        "Stream names and field semantics sourced from iLEAPP's `biome*.py` "
        "artifact modules (Apache-2.0). The SEGB v1/v2 envelope format decoded "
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

    OUT_PATH.write_text("\n".join(out))
    print(
        f"wrote {OUT_PATH} ({len(aul_rules)} AUL + {len(evtx_rules)} EVTX + "
        f"{len(journald_rules)} journald + {len(intrusion_log_rules)} "
        f"intrusion_log + {len(biome_rules)} biome rules)"
    )


if __name__ == "__main__":
    main()
