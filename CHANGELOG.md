# Changelog

All notable changes to Peach will be documented in this file.

## Unreleased

### New Features

- **Tagging rules — `message_like`, `process_name`, `process_name_not`** — three new match keys for porting selections written as SQL `LIKE`. `message_like` matches the whole message against a pattern where `%` is any text, for example a log format string with its arguments replaced (`'Discoverable mode changed from % to %, posting notification'`). As in SQLite's `LIKE`, ASCII letter case is ignored; `_` is an ordinary character. `process_name` matches the last part of the process path (`sharingd` for `/usr/libexec/sharingd`), and `process_name_not` excludes processes. See the user guide's tagging section.
- **AUL rule pack: macOS rules from DLEAPP** — 18 new rules, ported from DLEAPP's macOS Unified Log artifacts: authorization rights (authd), Gatekeeper scans, Disk Arbitration, XProtect and MRT scans, shutdown/reboot requests, sudo commands, screencapture launches, App Sandbox requests (secinitd), sleep/wake and wake reasons, USB mass storage identifiers, login window sessions and iOS device connections (usbmuxd), as 16 `aul_macos_*` files. Two more match iOS too and are named without the prefix: `aul_tcc_requests` (tccd `AUTHREQ_*` lines; 12,037 on a real iOS 18.0.1 archive) and `aul_battery_center` (BatteryCenter power sources and devices; 1,624 there). Each rule is scoped to the process DLEAPP names. They follow DLEAPP's own measurements on macOS 11.2.1, 14.6.1 and 15.4 and have not been checked against macOS data in Peach.
- **AUL rule pack: app interaction deletes** — `aul_app_interaction_deletes` (tag `app_interaction_deletes`) tags an app process asking CoreSpotlight to delete donated interactions, as iLEAPP reports it. For WhatsApp, iLEAPP saw such a line when a chat was deleted or a group with no other members was left. Not for a deleted message or a cleared chat.
- **AUL: entries without a readable message are counted and shown** — after an AUL load, Peach now reports how many entries carry the parser's note ("Failed to get string message from UUIDText file: …" and similar) instead of their message text, per file, in the load result and in the Activity Log. This makes a missing, empty or incomplete uuidtext/dsc folder visible by its effect on the data. Before, an empty or incomplete uuidtext folder was accepted with no warning at all.

### Changed Behavior

- **AUL sessions are about half the size** — for an AUL entry, the raw record and `fields` were the same JSON, stored twice. It is now stored once, in `fields`. The raw record is read from it unchanged, byte for byte: "View raw/fields", "Copy whole event as text", free-text search and `raw=`/`raw~` show and match exactly as before. On a real iOS 18.0.1 archive (6.4 million entries, 16.8 GiB session), the two copies took 7.7 GB each, so a new load needs about 46% less disk space and writes that much less. When you open an existing session, Peach updates its schema so new AUL loads use the smaller layout; entries already loaded keep their size until you load them again. EVTX, journald and Biome still store both copies.
- **DuckDB 2.0: new sessions are smaller and search faster** — Peach now uses DuckDB 2.0.1 (was 1.5.5). New sessions are created in DuckDB's v2 storage format, which compresses each entry's `fields`; the v1 format stored it uncompressed. On the same real AUL data (6.4 million entries), a session took 4.18 GB instead of 9.39 GB, free-text search took about 2.1–2.6 s instead of 5.0–5.5 s, and a `raw~` regex search about 0.9 s instead of 3.2 s, with identical results. Together with the AUL change above, the same AUL data now takes 4.2 GB instead of 18.1 GB with v0.12.0. Existing sessions keep their format and stay readable by older Peach versions. Sessions created by this version can't be opened by Peach v0.12.0 or older.
- **Portable Case format version 2** — a `.peachcase` exported by this version can contain AUL entries stored this way, so Peach v0.12.0 and older refuse to import it ("exported by a newer version of Peach"). This version still imports older cases. A session that received AUL data in this version also can't be fully read by an older Peach.
- **AUL extractions without uuidtext are loaded instead of refused** — a raw `diagnostics` extraction with no `uuidtext` folder used to fail with an error. It is now loaded, and the entries without a readable message are counted and shown (see above). Time, process ID, level, subsystem, category, the decoded argument values (in the entry's fields) and statedumps stay usable; message text and process path need uuidtext. On a real iOS subset with no uuidtext, 34,257 of 34,355 entries had no readable message. Subsystem and category matched the complete load, and 85.6% still had decoded arguments.
- **AUL AirDrop and media playback rules narrowed** — `aul_airdrop` (v2) and `aul_media_playback` (v2) now follow iLEAPP's and DLEAPP's selections by Apple's log format strings, scoped by process, subsystem and category, instead of short message substrings (AirDrop) or the whole `MediaRemote` category (media). On a real iOS 18.0.1 archive the old media rule tagged 3,489 entries, mostly `POWER: … power callback` lines, and the new one tags 2 now-playing changes. The selection is split across several rule files with the same tag (`airdrop`: 11 files incl. share sheet; `media_playback`: 2). Re-tag a loaded session to drop the old tags.
- **Kernel unlock lines scoped to `/kernel`** — `apfs is being UN-locked`, `is now UN-locked` and `Sending notification for volume` moved from `aul_unlock_sessions` (v4) to the new `aul_unlock_kernel_volume` (same tag `unlock_sessions`), which only matches entries from `/kernel`. When used to search, the `log` command writes entries with these strings in its arguments. On the iOS 18.0.1 archive all 59 such entries came from `/kernel`.
- **CarPlay** — new `aul_carplay_accessory_disconnect` (tag `carplay_connection`): the CarPlay process's ExternalAccessory disconnect messages carrying the accessory connection ID (iLEAPP).
- AUL rule pack: 53 → 85 rules in total.
- **Android Intrusion Log rules: new descriptions** — the descriptions of the 46 `security_event` rules were rewritten from Android's own documentation and now also say what the event holds. What the rules match and which tags they set is unchanged.

### Licensing

- **License texts in every download** — all release and nightly archives now contain `LICENSE` and `THIRD-PARTY-LICENSES`, with the licenses of all Rust crates, the libraries bundled with DuckDB, the embedded fonts and ported code. Before, the archives held only the binary. The About dialog links to the complete list.
- **License texts in rule packs** — rule pack ZIPs now contain `LICENSE` and `THIRD-PARTY-NOTICES`. Older Peach versions can still apply these packs; their update preview shows one extra line, "(license texts, not a rule)".
- **Corrected attributions** — iLEAPP is under the MIT License, not Apache-2.0 as stated before, and the copyright notices of CCL Forensics' ccl_segb, iLEAPP and DLEAPP are now included.

## v0.12.0 - 2026-12-14

### New Features

- **Linux aarch64 builds** — releases and the nightly build now include a native Linux aarch64 (ARM64) binary, `peach-linux-aarch64-<version>.tar.gz`. It is built and tested on an ARM64 runner, not cross-compiled. Contributed by Andrea Lazzarotto.

### Changed Behavior

- **Linux x86_64 download renamed** — the Linux x86_64 release asset is now called `peach-linux-x86_64-<version>.tar.gz` instead of `peach-linux-<version>.tar.gz`, so the two Linux downloads are named by architecture. The binary itself is unchanged. Scripts that download the old file name need to be updated. The Windows and macOS asset names are unchanged.

## v0.11.0 - 2026-11-07

### New Features

- **UI translations** — the user interface can now be translated. **Settings → Language** lists the installed languages and how much of each is translated; anything not yet translated is shown in English. English is the default; **German** is included as the first translation. Translations are community-maintained Fluent files (`i18n/<code>/peach.ftl`, see `i18n/README.md`). Only the display is translated: log data, tags, rules, the search syntax, exports, everything stored in the session and error details stay as they are.
- **Tagging rules — `message_prefix`** — a new match key: matches when the message *starts with* any of a string or list of strings, exact case. For search terms that also occur in the middle of unrelated messages, where `message_contains` would tag those too. An empty prefix never matches.

### Improvements

- **AUL rule pack: 51 → 53 rules** — synced with iLEAPP's unified log artifacts up to 2026-11-04 (including Hexordia's) and Tim Korver's Thesis Friday #32. New: `aul_wake_source` (SpringBoard's `wake source: <name>` — Notification, LockButton, LiftToWake, Touch, ACPowerChange …, tag `wake_source`; the name is reported as logged, that the screen turned on is not established) and `aul_screen_lock_springboard` (SpringBoard's `UILocked: 0/1`, tag `screen_lock_state`). New search terms: `VolumeDecrement` (`aul_audio_volume`, the counterpart of `VolumeIncrement`), `Tethering is now disabled with` (`aul_tethering`) and `Auto join association succeeded` (`aul_wifi_status`, carries the network name). Every new term was checked against one real iOS 18.0.1 archive, where it matched 1 to 33 entries. A re-tag applies them to sessions that are already loaded.

## v0.10.0 - 2026-10-17

### New Features

- **Apple Biome: SEGB v1 support** — SEGB v1 files are now read alongside v2, instead of being reported as "SEGB v1 not yet supported". Both formats can occur in the same `streams` folder.

### Changed Behavior

- **AUL: sequence numbers follow archive order** — an AUL entry's sequence number (the second half of its `event_id`) is now assigned in the order the entries appear in the archive, file by file, instead of in timestamp order. The timeline itself is still sorted by timestamp. An archive loaded with v0.10.0 therefore gives its entries different `event_id`s than the same archive loaded with v0.9.x. Sessions created with an earlier version keep their `event_id`s and analyst tags unchanged; only comparing `event_id`s or analyst tags *across* a v0.9.x load and a v0.10.0 load of the same archive needs care — reload the archive in both if they have to match.
- **Windows: sessions are no longer stored in the roaming profile** — by default, sessions were created under `%APPDATA%` (Roaming). In domain environments, this folder is synced to a server at logon and logoff or redirected to a network share, which is unsuitable for timeline databases that can be tens of GB, and copies case data off the machine. Sessions now default to `%LOCALAPPDATA%\peach\data\sessions`. Existing sessions are moved there on the first start; a session that cannot be moved (for example because it is open in another Peach window) stays where it was, and Peach shows which ones and why. Linux and macOS are unaffected. A sessions directory set in Settings is still used as before.

### Improvements

- **Database memory limit setting** — **Settings → Database memory limit (MB)** sets how much RAM the timeline database may use (default 2048 MB, see Bug Fixes below).
- **AUL rules — Tim Korver's search term cheatsheet** — the "Apple Unified Log search term and process cheatsheet", published with Thesis Friday #31, is now cited directly by the rules whose search terms come from it. Before, they cited iLEAPP, because the cheatsheet was not public. New search terms: `Unlock succeeded, with password` (macOS password unlock, in `aul_unlock_sessions`), `send tapToWake` and `tapToWakeDidRecognize` (`aul_touchscreen_events`), `isFaceDetected=1` (`aul_biometric_sensor_events`), `Suppress Scanning State` (`aul_passcode_field`), `SBGrabberTongue` (`aul_system_gestures`), `SBIconLocationDock`/`SBIconLocationRoot` and macOS `AppSandbox request successful` (`aul_app_launch`), `Icon touch began` (`aul_app_focus_lifecycle`), `connectType: 2` (`aul_usb_host`), and `AppleUSBCableDetect` (cable connected/disconnected at kernel level) plus powerd's charging state `handleChargingStateUpdate`/`State:Charging`/`State:Disconnected` (`aul_usb_power_connections`). The rule comments now include the cheatsheet's warnings about misleading search terms: `Transition: locked ->` is written by three to five processes per unlock and is missing on a biometric unlock; `Touch entered` contains the screen size, not the finger position; `FD Distance 0` means no face was detected. The new search terms are taken word for word from the source; they have not been checked against real AUL data. A re-tag applies them to sessions that are already loaded.
- **Loading progress** — the second progress bar ("Writing: x / y entries") that appeared after an AUL archive had been parsed is gone, since AUL entries are now written while parsing. The load shows the parse progress bar and a running entry count, as for every other source.

### Bug Fixes

- **RAM no longer fills up during large loads** — the timeline database had no memory limit, so it grew up to 80% of the machine's RAM while loading; a 17.5-million-entry AUL archive pushed Peach past 42 GB. It is now limited to 2048 MB by default and spills to a temporary folder next to the session file beyond that, at the same loading speed.
- **AUL: memory use no longer grows with the size of the archive** — a `.logarchive` was parsed in full and every entry held in memory before the first one was written to the database. A real 817 MB iOS archive grew past 20 GB of RAM this way; on machines with less memory, loading slowed to a crawl or failed. Entries are now written to the database one `.tracev3` file at a time, so writing starts right away and only one file's entries are in memory at once. This is what changes AUL sequence numbers (see Changed Behavior above).
- **AUL: fewer repeated file reads during string resolution** — the cache for `uuidtext` and `dsc` files held only 30 and 2 files, so with entries from many processes interleaved, the same files were opened and parsed again and again — especially costly on Windows, where opening a file is slower. The cache is now limited by size (512 MB each) instead of file count, evicts the least recently used file first, and remembers files that are missing instead of looking for them again for every entry.
- **AUL: archives copied via exFAT/FAT or SMB no longer fail to load** — macOS writes an AppleDouble file (`._<name>`) next to every file it copies to such a volume, and Peach tried to parse the `._*.tracev3` ones as log data, which failed the whole load unless "Skip bad records" was on. Files whose content is AppleDouble are now ignored like the archive's other non-log files; a `._*.tracev3` file that is not AppleDouble is still parsed.

## v0.9.2 - 2026-10-06

### Bug Fixes

- **Windows: no Visual C++ Redistributable needed** — the Windows build now links the C runtime statically. Before, `peach.exe` imported `VCRUNTIME140.dll`, `VCRUNTIME140_1.dll` and `MSVCP140.dll` and failed to start with a missing DLL error (`STATUS_DLL_NOT_FOUND`) on Windows without the Visual C++ Redistributable installed. Release, nightly and CI builds now check the imported DLLs and fail if the dynamic C runtime shows up again.
### New Features

- **Tagging rules — `category_prefix`** — a new match key: matches when the entry's category *starts with* any of a string or list of strings, exact-case, like `subsystem_prefix`. For families of categories whose full names are not documented. An empty prefix never matches.

### Improvements

- **AUL rule pack: 41 → 51 rules** — synced with iLEAPP's unified log update of 2026-10-03 and Tim Korver's Thesis Friday #25-#28. New: `aul_biometric_match` (Face ID / Touch ID match results — a match is not an unlock), `aul_unlock_keybag_transitions` (every ChronoServices keybag transition), `aul_passcode_field` (passcode field shown/dismissed), `aul_hardware_buttons` and `aul_hardware_buttons_springboard` (button presses with hold time and press type), `aul_wake_gesture` and `aul_lift_to_wake` (raise-to-wake detected, and the screen waking from it), `aul_system_gestures` and `aul_system_gestures_springboard` (edge gestures taking over a touch, and which recognizer began — app switcher, Control Center, Cover Sheet) and `aul_usb_host` (a USB connection to a computer rather than a charger — an acquisition produces these too).
- **AUL unlock rule** — `aul_unlock_sessions` now also tags the kernel lines that mark an unlock's endpoint (`handle_async_keybag_unlock`, `Sending notification for volume`, `is now UN-locked`), SpringBoard's `Unlock attempt succeeded` and the macOS lock screen's password attempts and their outcome. The Touch ID match lines moved to `aul_biometric_match`, so entries tagged `unlock_sessions` by version 1 for `matchResult:timestamp: MATCH` / `has received no-match` carry `biometric_match` after a re-tag.
- **AUL touchscreen and orientation rules** — `aul_touchscreen_events` also tags `Touch entered` (iOS 26), `aul_device_orientation` the kernel's `[TTW] Orientation changed`.
- **winget** — Peach is now available via `winget install kalink0.Peach`; the README's Download section has the install instructions again.

## v0.9.1 - 2026-09-30

### Improvements

- **Linux build** — Linux release and nightly binaries are now built on a fixed Ubuntu 24.04 runner instead of GitHub's moving `ubuntu-latest`, so the minimum glibc they require no longer changes silently when GitHub moves `ubuntu-latest` to a newer Ubuntu release.

## v0.9.0 - 2026-09-20

### New Features

- **Tagging rules — `event_data`** — a new match key for EVTX rules: an inline table of field/value pairs that must all equal the same-named fields of the record's `EventData` (or `UserData` element), e.g. `event_data = { LogonType = 10 }`. Values compare by type. It is what lets a rule tell an RDP logon from any other 4624.
- **Tagging rules — `subsystem_prefix`** — a new match key for rules: matches when the entry's subsystem (AUL's subsystem, EVTX's provider name) *starts with* any of a string or list of strings. Exact-case and anchored at the start, so a family of suffix-varying subsystems can be matched without also catching unrelated ones. An empty prefix never matches.

### Improvements

- **Built-in Rules picker and Rules reference** — both are now one table for every rule instead of a separate list per source, with a search box (name, tag, description, source and the complete match condition), a Source dropdown, and clickable column headers to sort. The picker adds an Enabled/Disabled filter and **Enable shown** / **Disable shown**, which act on just the rules currently listed; the reference stays read-only, with one-line rows and a panel below the table that shows the selected rule's complete match condition and description. The lists are read once when a dialog opens.
- **EVTX — Remote Desktop / Terminal Services** — the EVTX rule pack grows from 41 to 59 rules. New: the RDP network connection (`RemoteConnectionManager` 1149, `RdpCoreTS` 131), the session lifecycle (`LocalSessionManager` 21 logon, 22 shell start, 23 logoff, 24 disconnect, 25 reconnect — the last two carry the same tags as Security 4779/4778), outbound RDP from this machine (`ClientActiveXCore` 1024), and RDP logons/failed logons (4624/4625 with `LogonType` 10). Also new: user-initiated logoff (4647), group-member removal (4729/4733/4757, same tag as the additions) and the kernel's own boot/shutdown/sleep markers (Kernel-General 12/13, Kernel-Power 109/42). Each rule file says whether it was checked against real records. Two cautions are built into the rules: `LocalSessionManager` events also cover console sessions (`Address` is `LOCAL`), and 1149 is logged for a successful network connection, before credentials are entered, so its tag is `rdp_connection_established`, not an authentication.
- **EVTX messages** — templates now resolve fields from `UserData` as well as `EventData` (Terminal Services logs there), and numeric fields are rendered. New templates cover the Terminal Services events, Kernel-General 12/13, Kernel-Power 109, 4647 and the group-removal events; the group templates also show `MemberSid`, since `MemberName` is `-` for local accounts.
- **AUL navigation rule** — `aul_navigation` now matches the MapsNavigation framework's `com.apple.Navigation` subsystem instead of fifteen English spoken-guidance phrases, which matched nothing on real data (its upstream source, iLEAPP, retired the same predicate for the same reason). The tag is renamed from `navigation` to `maps_navigation_activity` ("Maps navigation framework activity", not "a route was followed"); the old value never matched anything on real data, so no existing tag is affected.
- **AUL touchscreen rule** — `aul_touchscreen_events` no longer matches the bare fragment ` presence:`, which also tagged unrelated CommCenter modem lines ("Local emergency numbers presence: 1", ...) as touch activity — 100 of 281 matches in one real load. It now matches `contact 0`…`contact 9 presence:`, which is exactly what its upstream source's wildcard pattern matches.
- **AUL dialed-number rule** — `aul_dialed_number_recovery` is now scoped to the `call.provider` category. Its bare `kPhoneNumber` match also tagged an emergency-contact notification (`…kPhoneNumberStatusNotification`) — all 10 matches in one real load were that, none a dialed number. It also tags the hang-up block (`kActionType`), so a setup without a matching hang-up reads as an attempt rather than a connected call.
- **AUL CarPlay rule** — `aul_carplay_connection` also matches airplayd's `Found USB DirectLink` line, the documented marker for a wired session.
- **AUL rule pack: 39 → 41 rules** — new `aul_call_status_update` (call state transitions, shows whether a dialed call connected) and `aul_dialpad_entry` (the Phone app's dial-field contact search, i.e. the digits typed on the handset). Both are documented predicates that do not occur in the local test data.

### Bug Fixes

- **Rule pack bundles left out the Apple Biome rules** — `scripts/publish_rule_pack.py` only bundled AUL, EVTX, journald and Android Intrusion Log rules. Because an applied pack replaces Peach's embedded rules wholesale, applying a pack built from a checkout with Biome would have removed all 58 Biome rules. Biome is bundled now, and the script refuses to build when a rule file belongs to no known family; a test checks the same for every shipped rule file. The packs published so far (v1-v3) predate Biome and are unaffected.
- **EVTX logon type in messages** — the built-in 4624/4625/4634 messages showed a literal `{LogonType}` on real records, because the field arrives as a number and the template lookup only accepted strings. It now renders (`logon type 2`).

## v0.8.0 - 2026-09-18

### New Features

- **Tag row — excl. toggle** — each tag in the Tag dropdown now has an **excl.** button next to its checkbox, writing a `NOT tag=<value>` term to exclude entries that carry that tag even alongside others. Previously only available by typing it into the search box by hand.

### Improvements

- **AUL** — updated to `macos-unifiedlogs` 0.7.0: adds lzbitmap decompression and initial support for iOS 27 / macOS "GoldenGate" tracev3 records and picks up an upstream fix for Statedump plist parsing. `uuidtext`/`dsc` string-cache memory use stays capped the same way it always has, now via the crate's new pluggable cache interface instead of a workaround against methods the crate has since removed.

## v0.7.0 - 2026-09-07

### New Features

- **Apple Biome (SEGB)** support (**Sourcetype → Apple Biome (SEGB)**) — reads Apple's pattern-of-life logs from a `.../biome/streams` folder (auto-detected from crush's "Send Biome Streams to Peach…" hand-off, or opened directly); each SEGB file loads as its own source, so one bad file never blocks the rest. Decodes the SEGB v2 envelope and each record's schema-less protobuf payload (SEGB v1 is detected but not yet supported). The Message column shows real decoded content — a named summary where field semantics are documented (`"Plugged In"`, `"US/Pacific"`), a compact field-by-field rendering otherwise, and a clear note for deleted/zeroed records instead of a misleading decode error.
- **Timestamp sort direction** — a "Timestamp ▲/▼" toggle next to the Columns picker flips the timeline between oldest-first (the previous, still-default behavior) and newest-first. Deliberately limited to timestamp: it's the one column that doesn't need the wide `fields`/JSON read the timeline's windowed fetch otherwise avoids, so it stays cheap regardless of table size. Ties still resolve deterministically, the same file/sequence order as before, just reversed along with everything else. **Export (current filter)...** always writes chronological order regardless of the toggle, so an exported file's row order never depends on how the timeline happened to be sorted at export time.

## v0.6.0 - 2026-09-04

### New Features

- **Staging directory** (**File → Settings...**) — configurable override for where `--ephemeral-session` and Portable Case export/import build their working files, instead of always using the OS temp directory. Both can briefly hold a full copy of the bulk timeline, unlike the small files (config TOML, a rule-pack ZIP) the OS temp directory was previously used for.

### Documentation

- Credited Amnesty International's Security Lab for MVT where it was missing, and added Android Intrusion Log to the README banner.

## v0.5.0 - 2026-09-02

### New Features

- **Android Intrusion Log** support (**Sourcetype → Android Intrusion Log**) — reads Android's new Advanced Protection Mode "Intrusion Logging" feature (Android 16+, built by Google with Amnesty International's Security Lab specifically for spyware/"consensual" forensic analysis), once already extracted locally via [AndroidQF](https://github.com/mvt-project/androidqf), [MVT](https://github.com/mvt-project/mvt), or [ALEX](https://github.com/prosch88/ALEX) (acquisition/decryption from the user's Google account is outside Peach's scope). Covers DNS lookups, outbound network connections, and ~46 Android SecurityLog events (failed unlock attempts, ADB shell commands, root certificate installs, package installs, device wipes, and more) — a new 48-rule built-in tagging pack ships alongside it, sourced from Android's own AOSP `SecurityLogTags.logtags`/`SecurityLog.java` (Apache-2.0), cross-confirmed against MVT and [ALEAPP](https://github.com/abrignoni/ALEAPP), both of which independently parse the same real-world export format.
- EVTX rule pack grown from 35 to 41 rules: system time changes (4616, an anti-forensic/timestomping indicator), Kerberos replay attacks (4649), object access attempts (4663), network share connections (5140, complementing the existing 5145), service start type changes (7040, a classic defense-evasion indicator), and PowerShell Module Logging (4103, alongside the existing 4104 Script Block Logging). journald rule pack grown from 15 to 18 rules: generic login-session open/close via `systemd-logind` (console, graphical, or su/sudo — not just SSH), and a generic PAM authentication-failure catch-all for services without a dedicated rule. All sourced from Microsoft's own documentation, the JPCERT/CC lateral-movement report already cited elsewhere in this pack, and systemd's own docs.

### Bug Fixes

- **Built-in rules...** had the same staleness problem v0.4.1's "Rules reference..." fix addressed, just less visibly: the checkbox list always showed the built-in baseline while the enabled/disabled state underneath was already tracking whatever's actually active — so a newly-added baseline rule could appear unchecked (or a rule from an older downloaded pack not appear at all) whenever a downloaded pack was active. Now reads the same live active rule set as Rules reference, and shows which tier is active the same way.
- **Built-in rules...** could also make its own Close button and lower rule sections completely unreachable on a small window — each of its five sections scrolled on its own, but nothing let you scroll *between* them. Now wrapped in one outer scroll area, with Close pinned to the bottom regardless of window size.

## v0.4.1 - 2026-08-31

### Bug Fixes

- **Rules reference...** no longer shows a fixed, build-time snapshot of the built-in rules — it now reads whatever's actually active, so applying a downloaded rule pack (**File → Rule packs...**) updates it immediately instead of requiring a new Peach release. Also shows which tier is currently active (built-in baseline vs. a downloaded pack's version), and disables "Open on GitHub..." while a downloaded pack is active, since that link only ever matches the baseline.

## v0.4.0 - 2026-08-31

### New Features

- **Rule pack updates** (**File → Rule packs...**) — get a curated update to the built-in AUL/EVTX/journald tagging rules into a running Peach without waiting for the next app release. Three ways in: **Check for updates...** (the app's only network request, and only when you click it) against a new, dedicated [kalink0/peach-rules](https://github.com/kalink0/peach-rules) repo; **Browse...** via the native file dialog; or dragging a bundle onto the window (not supported on Linux/Wayland — a `winit` windowing-library limitation, not something Peach can work around; use Browse there). Every bundle is a complete, SHA-256-verified snapshot of every rule — never a partial update — previewed as a new/modified/removed diff (derived from each rule's own version number, not a hand-written changelog) before anything is applied, with an offer to immediately re-tag the current session afterward. Every rule now carries its own version, and the Activity Log records which rule version tagged each load/re-tag.
- AUL rule pack grown from 37 to 39 rules, sourced from Tim Korver's Thesis Friday research — USB active-charging state, AssistiveTouch-triggered sysdiagnose generation, on-screen-keyboard raw touch events, Emergency SOS's watch-side handshake, and macOS Touch-ID-vs-password unlock disambiguation.

### Improvements

- **Help → Rules reference...** now renders as an actual formatted table with clickable links, instead of a raw markdown text dump.

### Documentation

- Peach is now described as a "DFIR log workbench" rather than a "forensic log viewer" — it's grown well past viewing (README, in-app About, CLI help).
- Removed the winget install instructions from the README; the winget-forensics submission is still pending upstream approval.

## v0.3.0 - 2026-08-28

### New Features

- **Portable Case export/import** — **File > Export portable case...** bundles a whole session (or, with an active search filter, just the matching subset) into a single `.peachcase` file another analyst's Peach can open via **File > Import portable case...** as a brand-new, independent session. Unlike the existing row-level **Export (current filter)...** (CSV/JSON, no `raw`), a portable case is full-fidelity: `raw`, `fields`, analyst tags, notes, and the activity log all travel intact, and referenced text-parser TOML configs are bundled as reference copies. A filtered export still carries every analyst tag/note from the whole session, not just the filtered subset, so an annotation never silently disappears because of the filter used at export time. Integrity-checked (SHA-256, verified on import) and format-versioned, so a corrupted, tampered, or too-new bundle is refused with a clear error instead of imported anyway.
- **Case Summary** (**View > Case Summary...**) — an at-a-glance breakdown of the loaded case: total entries, entries per source and per sourcetype, level breakdown, tag coverage (tagged vs. untagged), the covered time range, and a daily-activity histogram (with real gap days shown as zero, not silently skipped), each count-based section as a small bar chart. The same view now also appears as a preview before **Export portable case...** actually runs (scoped to the active filter, so it shows exactly what's about to be bundled, with Cancel/Export... buttons) and automatically after a successful **Import portable case...**, so the result is visible without an extra click.
- **"Skip bad records instead of failing"** — an opt-in checkbox next to **Load**, off by default. Every parser (Text, EVTX, AUL, journald) used to abort a file's entire load the moment it hit one unparseable line/record, even if the rest of the file was fine. With this on, a bad record is skipped and counted instead, and the rest of the file still loads — visible afterward both in the load summary and, per file, in the Activity Log, along with whether skip mode was even used for that load. journald's one truly unrecoverable case (a corrupted object header, where there's no safe way to find the next record without guessing) still keeps everything parsed up to that point as a normal result rather than discarding it, with a note explaining where and why it stopped.

## v0.2.1 - 2026-08-24

### Documentation

- macOS release/nightly builds are now a single universal (arm64+x86_64) binary via `lipo`, instead of two separate architecture-specific downloads — each architecture still builds natively (no cross-compiling the bundled DuckDB/SQLite), only the final packaging step changed.

## v0.2.0 - 2026-08-24

### New Features

- **"Define format..." dialog** for building a text-log parser config interactively (regex, timestamp format, multiline pattern, level/message field mapping) instead of hand-editing TOML — a live preview against the picked file's first 20 lines shows exactly what a real load would parse, or the exact error, per line. Configs save to a per-user library (`Save`/`Save & Use`/`Load`).
- **Built-in text-log format library** — starter configs for Generic timestamp, Syslog (RFC 3164), Android Logcat, Pacman log, and, new this release, **Apache Common/Combined** and **Nginx access log** (HTTP status → `level`, request line → `message`). Selectable from a **Built-in formats** dropdown in "Define format...".
- **`assume_year`** config field for text-log sources whose timestamp format carries no year at all (classic syslog, logcat) — same explicit, never-guessed approach as the existing `assume_offset`.
- **Timezone settings** — a session-wide fallback timezone for sources with none of their own, and a separate **Display timezone** controlling how the timeline/exports render timestamps. Internal UTC storage, sorting, and filtering are unaffected either way; every rendered/exported timestamp always carries its own explicit offset.
- **Level/Tag/Sources filters as dropdowns** with per-value event counts (e.g. `wifi_status (1234)`, a whole-timeline snapshot, not a live filtered count) instead of ever-growing button rows. **Sources** is new — unchecking one hides that source's rows without unloading it (backed by a new `source_id=` search field). Every dropdown has a per-row **only** and a **Show all**.
- **Time range picker** — a calendar-and-clock way to set `after=`/`before=` instead of typing an ISO timestamp by hand.
- **Per-column filter chips** — the row context menu's **Filter by...** (Sourcetype/Host/Process/Event ID/Subsystem/Category) adds a removable chip under the search box.
- **"Tag all matching (advanced)..."** can now match on any populated field on the clicked row (Sourcetype/Host/Process/Event ID/Subsystem/Category), not just a message substring.
- **Configurable rules directory** (Settings) — `.toml` rule files placed there load automatically on startup, same as the built-in packs, for building a personal rule collection over time.
- **AUL rule pack** grown from 33 to 37 rules (dialed-number recovery, device orientation, Watch Crown button, CarPlay connection, plus two extended predicates), sourced from Tim Korver's Thesis Friday research.
- **EVTX rule pack** grown from 15 to 35 rules, and a **new journald rule pack** (0 → 15 rules) — SSH/sudo/su, account/group lifecycle, PowerShell Script Block Logging, process exit, Kerberos ticket requests, SMB share access, service install, reboot/shutdown, cron execution, kernel boot markers, sourced from Microsoft's own docs and JPCERT/CC's lateral-movement research. Along the way, fixed a bug where `event_id`/`provider` rule conditions never actually matched real EVTX data.
- **Per-rule built-in rule picker** — enable/disable each built-in AUL/EVTX/journald rule individually instead of only the whole pack; doubles as an in-app reference.
- **Help > Rules reference...** — the full built-in rule table (match condition, tag, description), embedded in the binary so it works fully offline.
- **Activity Log** (View menu) — every load/re-tag this session has run (status, counts, per-file and per-rule breakdown), persisted across restarts.
- **Abort button** for a running load — partial results already inserted are kept, not rolled back.
- **File > New session** — starts a fresh, empty session without restarting Peach.
- **App icon** — Peach now has its own icon (window icon on Linux/macOS, embedded `.exe` icon on Windows; Wayland `.desktop`/macOS `.app` packaging still pending).
- Settings dialog: long explanatory text now collapses behind a **?** button per setting, decluttering the dialog.

### Bug Fixes

- **Every dialog could hang the app on Wayland** — opening any dialog (reproduced down to About, the simplest one) sent CPU usage into a continuous climb, and the window's own close (X) button would sometimes stop responding until the main window was refocused first. Root cause: dialogs briefly became independent OS windows via egui's multi-viewport support, which has a documented, still-open Wayland repaint-scheduling cost. Reverted to the previous, always-reliable embedded-window approach — the tradeoff (dialogs can no longer be dragged onto a second monitor) is worth a forensic tool that doesn't hang.
- Adding/editing a note or manual tag no longer briefly re-filters the whole timeline.
- Notes now actually show on hover (previously silently never fired).
- Fixed a crash closing the file picker via the window's X button (instead of Cancel) on Linux.
- Fixed the Activity Log and "Define format..." dialogs' buttons rendering below the visible window area on tall content.

### Documentation

- README: project banner, Download section (Homebrew/Winget/Scoop, nightly builds), badge row, and an expanded Acknowledgements section.
- About dialog's Acknowledgements tab updated to cite every rule-pack source (Microsoft's Security Auditing reference, OpenSSH/sudo/shadow-utils, Thesis Friday, iLEAPP).
- `docs/user-guide.md`: documented Export, View > Theme, and the Columns picker.
- Removed "Finding-Nemo ecosystem" wording (trademark).

## v0.1.0 - 2026-08-14

First release — beta quality. Rudimentary AUL support (with a built-in
pattern-of-life tagging rule pack), plus EVTX, journald, and
TOML-configurable text log parsing, all on top of a Splunk-inspired
search/filter, three-mode tagging engine, session persistence, CSV/JSON
export, and CLI handoff from crush
(`--add-source`/`--cleanup-dir`/`--ephemeral-session`). See
[docs/supported-sources.md](docs/supported-sources.md) for exactly what each
sourcetype does and doesn't cover today.
