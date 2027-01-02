//! Consistency check for `rules/CHANGELOG.md`, the per-pack record of which
//! rules were added, changed or removed.
//!
//! The changelog is replayed from its oldest pack section up to
//! `## Unreleased`, and the resulting `rule name → version` map must equal
//! the shipped rule files. So every added, changed or removed rule has to be
//! listed with the right versions before a change to `rules/examples/` passes
//! the tests, and a pack can never ship with changes its changelog doesn't
//! name. Test-only: the app itself doesn't read the file.

use std::collections::BTreeMap;

use regex::Regex;

/// Which list a changelog line belongs to. Only these three are replayed;
/// every other subsection (`### Notes`, …) is free text.
#[derive(Clone, Copy, PartialEq)]
enum List {
    Added,
    Changed,
    Removed,
    Other,
}

/// One `## …` section: `pack` is `None` for `## Unreleased`.
struct Section {
    pack: Option<u32>,
    lines: Vec<(List, String)>,
}

fn sections(text: &str) -> Result<Vec<Section>, String> {
    let pack_heading = Regex::new(r"^## v(\d+) - \d{4}-\d{2}-\d{2}$").unwrap();
    let mut sections: Vec<Section> = Vec::new();
    let mut list = List::Other;
    for line in text.lines() {
        if let Some(heading) = line.strip_prefix("## ") {
            let pack = if heading == "Unreleased" {
                None
            } else {
                let caps = pack_heading
                    .captures(line)
                    .ok_or_else(|| format!("unexpected section heading: {line}"))?;
                Some(caps[1].parse().unwrap())
            };
            sections.push(Section {
                pack,
                lines: Vec::new(),
            });
            list = List::Other;
        } else if let Some(sub) = line.strip_prefix("### ") {
            list = match sub {
                "Added" => List::Added,
                "Changed" => List::Changed,
                "Removed" => List::Removed,
                _ => List::Other,
            };
        } else if let Some(section) = sections.last_mut() {
            section.lines.push((list, line.to_string()));
        }
    }
    Ok(sections)
}

/// Replays the changelog oldest section first and returns the rule versions
/// it describes, or every inconsistency found.
fn replay(text: &str) -> Result<BTreeMap<String, String>, Vec<String>> {
    let sections = sections(text).map_err(|e| vec![e])?;
    let mut errors = Vec::new();

    // Newest first in the file: `Unreleased` (optional, only at the top),
    // then vN, vN-1, … v1 without gaps.
    let packs: Vec<Option<u32>> = sections.iter().map(|s| s.pack).collect();
    let numbered: Vec<u32> = packs.iter().flatten().copied().collect();
    let expected: Vec<u32> = (1..=numbered.len() as u32).rev().collect();
    if numbered != expected {
        errors.push(format!(
            "pack sections must run vN down to v1 without gaps, found {numbered:?}"
        ));
    }
    if packs.iter().skip(1).any(Option::is_none) {
        errors.push("`## Unreleased` may only appear once, as the first section".to_string());
    }

    let added = Regex::new(r"`([a-z0-9_]+)` v(\d+)(?: → v(\d+))?").unwrap();
    let removed = Regex::new(r"`([a-z0-9_]+)` \(was v(\d+)\)").unwrap();
    let mut rules: BTreeMap<String, String> = BTreeMap::new();

    for section in sections.iter().rev() {
        let label = section
            .pack
            .map_or_else(|| "Unreleased".to_string(), |n| format!("v{n}"));
        for (list, line) in &section.lines {
            match list {
                List::Added => {
                    for caps in added.captures_iter(line) {
                        let (name, version) = (&caps[1], &caps[2]);
                        if caps.get(3).is_some() {
                            errors.push(format!(
                                "{label}: `{name}` under Added has a version change"
                            ));
                        } else if rules
                            .insert(name.to_string(), version.to_string())
                            .is_some()
                        {
                            errors.push(format!("{label}: `{name}` added but already exists"));
                        }
                    }
                }
                List::Changed => {
                    for caps in added.captures_iter(line) {
                        let name = &caps[1];
                        let Some(to) = caps.get(3) else {
                            errors.push(format!("{label}: `{name}` under Changed needs `vA → vB`"));
                            continue;
                        };
                        match rules.get_mut(name) {
                            Some(current) if *current == caps[2] => {
                                *current = to.as_str().to_string()
                            }
                            Some(current) => errors.push(format!(
                                "{label}: `{name}` changed from v{} but was v{current}",
                                &caps[2]
                            )),
                            None => {
                                errors.push(format!("{label}: `{name}` changed but doesn't exist"))
                            }
                        }
                    }
                }
                List::Removed => {
                    for caps in removed.captures_iter(line) {
                        let name = &caps[1];
                        match rules.get(name) {
                            Some(current) if *current == caps[2] => {
                                rules.remove(name);
                            }
                            Some(current) => errors.push(format!(
                                "{label}: `{name}` removed as v{} but was v{current}",
                                &caps[2]
                            )),
                            None => {
                                errors.push(format!("{label}: `{name}` removed but doesn't exist"))
                            }
                        }
                    }
                }
                List::Other => {}
            }
        }
    }

    if errors.is_empty() {
        Ok(rules)
    } else {
        Err(errors)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::tagging::builtin::active_rule_versions;

    #[test]
    fn changelog_lists_every_shipped_rule_at_its_version() {
        let path = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("rules/CHANGELOG.md");
        let text = std::fs::read_to_string(&path).unwrap();
        let described = replay(&text).unwrap_or_else(|errors| {
            panic!("rules/CHANGELOG.md is inconsistent:\n{}", errors.join("\n"))
        });
        let shipped: BTreeMap<String, String> = active_rule_versions(None).into_iter().collect();

        let mut differences = Vec::new();
        for (name, version) in &shipped {
            match described.get(name) {
                None => differences.push(format!(
                    "`{name}` v{version} is shipped but not in the changelog"
                )),
                Some(v) if v != version => differences.push(format!(
                    "`{name}` is shipped as v{version}, the changelog says v{v}"
                )),
                Some(_) => {}
            }
        }
        for name in described.keys().filter(|n| !shipped.contains_key(*n)) {
            differences.push(format!(
                "`{name}` is in the changelog but not shipped (list it under Removed)"
            ));
        }
        assert!(
            differences.is_empty(),
            "rules/CHANGELOG.md doesn't match rules/examples/ — add the changes under `## Unreleased`:\n{}",
            differences.join("\n")
        );
    }

    const TWO_PACKS: &str = "\
# Rule pack changelog

Intro with an example, `rule_name` v1, which is not replayed.

## v2 - 2026-02-01

### Added

- New: `b` v1

### Changed

- `a` v1 → v2 — matches more.

### Notes

- `c` v9 in free text is not replayed.

## v1 - 2026-01-01

### Added

- First: `a` v1, `old` v3
";

    #[test]
    fn replays_added_changed_and_free_text_sections() {
        let rules = replay(TWO_PACKS).unwrap();
        assert_eq!(
            rules,
            BTreeMap::from([
                ("a".to_string(), "2".to_string()),
                ("b".to_string(), "1".to_string()),
                ("old".to_string(), "3".to_string()),
            ])
        );
    }

    #[test]
    fn removed_rules_leave_the_result() {
        let text = TWO_PACKS.replace(
            "### Notes",
            "### Removed\n\n- `old` (was v3) — superseded.\n\n### Notes",
        );
        let rules = replay(&text).unwrap();
        assert!(!rules.contains_key("old"));
    }

    #[test]
    fn unreleased_section_is_replayed_last() {
        let text = TWO_PACKS.replace(
            "## v2 - 2026-02-01",
            "## Unreleased\n\n### Changed\n\n- `b` v1 → v2 — narrower.\n\n## v2 - 2026-02-01",
        );
        assert_eq!(replay(&text).unwrap()["b"], "2");
    }

    #[test]
    fn rejects_a_change_from_the_wrong_version() {
        let text = TWO_PACKS.replace("`a` v1 → v2", "`a` v3 → v4");
        let errors = replay(&text).unwrap_err();
        assert!(
            errors[0].contains("`a` changed from v3 but was v1"),
            "{errors:?}"
        );
    }

    #[test]
    fn rejects_adding_an_existing_rule_and_unknown_changes_or_removals() {
        let text = TWO_PACKS
            .replace("- New: `b` v1", "- New: `a` v1")
            .replace(
                "### Notes",
                "### Removed\n\n- `ghost` (was v1)\n\n### Notes",
            )
            .replace("- `a` v1 → v2", "- `nope` v1 → v2");
        let errors = replay(&text).unwrap_err();
        assert!(
            errors
                .iter()
                .any(|e| e.contains("`a` added but already exists")),
            "{errors:?}"
        );
        assert!(
            errors
                .iter()
                .any(|e| e.contains("`nope` changed but doesn't exist")),
            "{errors:?}"
        );
        assert!(
            errors
                .iter()
                .any(|e| e.contains("`ghost` removed but doesn't exist")),
            "{errors:?}"
        );
    }

    #[test]
    fn rejects_gaps_in_pack_numbers_and_a_late_unreleased_section() {
        let gap = TWO_PACKS.replace("## v1 - 2026-01-01", "## v0 - 2026-01-01");
        assert!(replay(&gap).unwrap_err()[0].contains("without gaps"));

        let late = format!("{TWO_PACKS}\n## Unreleased\n");
        let errors = replay(&late).unwrap_err();
        assert!(
            errors
                .iter()
                .any(|e| e.contains("only appear once, as the first section")),
            "{errors:?}"
        );
    }

    #[test]
    fn rejects_an_unknown_section_heading() {
        let text = TWO_PACKS.replace("## v1 - 2026-01-01", "## Version 1");
        assert!(replay(&text).unwrap_err()[0].contains("unexpected section heading"));
    }
}
