# Rule-Pack Source Review Log

Peach's built-in tagging rule packs (`rules/examples/*.toml`) are curated from external
research — blog series, published references, official documentation — rather than
written from scratch. Some of these sources publish new material over time (a recurring
blog series, an updated PDF edition), and nothing in the repo says which entries have
already been checked for a new rule and which haven't.

**Purpose of this file:** a maintainer/research log, per source, of what has been
reviewed and what came of it — so the same article never gets checked twice, and so
gaps (published but not yet reviewed) stay visible instead of silently falling through.
This is *not* a citation list — the citation for each shipped rule still lives in that
rule file's own header comment, and the generated, user-facing index of those citations
is [docs/rules-reference.md](../docs/rules-reference.md).

**One section per source**, added as sources get tracked — starting with Thesis Friday.
Each entry needs:

- **Reviewed** — date it was checked (YYYY-MM-DD), or `—` if not yet reviewed
- **Outcome** — `rule added` (name the rule file), `no new rule` (state *why* — already
  covered, out of scope, insufficient evidence), or `pending`
- **Notes** — anything a future review should know (methodology caveats, deferred
  follow-ups, version/build the finding was tested on)

When picking something up: add a row (or fill in a `pending` one) — don't just edit a
rule file and leave this log stale. A source with no `pending` rows left simply means
"fully caught up as of the newest reviewed entry", not "nothing more will ever appear."

---

## Thesis Friday (Tim Korver) — https://thesisfriday.com/

Recurring AUL/forensic-research blog series; frequently the origin of higher-precision
predicates than the iLEAPP-PDF baseline the rest of the AUL pack is sourced from (see
that baseline's own note in `aul_*.toml` header comments generally, and
[docs/rules-reference.md](../docs/rules-reference.md) for which rules cite which).

| # | Title | Reviewed | Outcome | Rule file(s) | Notes |
|---|---|---|---|---|---|
| 1 | AUL – FaceID authentication | 2026-08-30 | no new rule | `aul_biometric_sensor_events.toml` | Predicates (`PearlCamFrameReceived`, `getFaceDetectInfo`) already in `aul_biometric_sensor_events.toml` from the iLEAPP baseline. |
| 2 | AUL – Device orientation | 2026-08-16 | rule added | `aul_device_orientation.toml` | |
| 3 | AUL – Phone Application | 2026-08-30 | no new rule | `aul_app_launch.toml` | "Allowing tap for icon view" already in `aul_app_launch.toml`. Two finer predicates seen (`"Icon tapped:"`, `"Executing request: <SBMainWorkspaceTransitionRequest"`) aren't literally covered but describe the same tap→launch event already tagged — low value, not added. |
| 4 | Proces-flow Apple Unified Log | 2026-08-30 | no new rule | | Methodology only (Sysdiagnose-vs-AUL decision flowchart), no predicates in the post body. |
| 5 | AUL pattern of the native iOS application (Mail) | 2026-08-30 | no new rule | `aul_app_launch.toml` | All three predicates already covered by `aul_app_launch.toml`'s generic substrings — confirms that rule generalizes across apps. |
| 6 | Acquiring the Apple Unified Log – Terminal | 2026-08-30 | no new rule | | Acquisition methodology (`log collect`, chain-of-custody), no detection predicates. |
| 7 | Apple Unified Log or Sysdiagnose? | 2026-08-30 | no new rule | | Comparative study (event counts/TTL), no detection predicates. |
| 8 | AUL – Physical Buttons Volume | 2026-08-30 | no new rule | `aul_audio_volume.toml` | All predicates already in `aul_audio_volume.toml`. |
| 9 | AUL connecting a USB cable | 2026-08-30 | rule added | `aul_usb_power_connections.toml` | Verbatim log line confirmed `"pluggedIn 1"` (RestrictedPerfMode's `evaluatePowerMode`, a second independent subsystem from the existing predicates) — added. `"display 1"` from the same line was left out: it's the screen-on state, not charging-specific by itself, and Peach's OR-only `message_contains` can't require display+pluggedIn together in one predicate. |
| 10 | AUL – Artefacts on a iPhone 6 (iOS 12.5.7) | 2026-08-30 | no new rule | `aul_biometric_sensor_events.toml`, `aul_screen_lock_state.toml` | Touch ID / Home Button predicates already covered (`kAppleBiometricFinger`, `Home Button Was Pressed`). `"passcodeLocked = NO"` (iOS 12-era `softwareupdateservicesd`) not covered — old-OS-specific, low priority, not added. |
| 11 | How to – CLI – Cheatsheet | 2026-10-04 | no new rule | | PDF read in full on 2026-10-04 (`CheatSheet_CLI_AUL_ENG-2.pdf`, "Cheatsheet CLI 2025-06", 6 pages): `log` command reference plus five example predicates — keybag `locking -> unlocked`, `kAppleBiometricFingerOn/OffEvent`, `rawVolumeIncrease/DecreasePress`, `tapToWake`, `Received orientation` — all already covered by `aul_unlock_keybag_transitions`, `aul_biometric_sensor_events`, `aul_audio_volume`, `aul_touchscreen_events` and `aul_device_orientation`. Two of the examples put a subsystem:category pair (`com.apple.chrono:keybag`) or a category (`Orientation`) in the `subsystem` field. This is not the "search term and process cheatsheet" iLEAPP cites. |
| 12 | AUL – First Glance at iOS 26 | 2026-08-30 | no new rule | `aul_biometric_sensor_events.toml`, `aul_unlock_sessions.toml` | Corrected after a verbatim re-check: `"FD Distance"`/`"ER Distance"` live *inside* the same `getFaceDetectInfo` log line already matched by `aul_biometric_sensor_events.toml`, and `handle_async_keybag_unlock` is on the same line as the already-matched `"apfs is being UN-locked"`. Both apparent gaps were an artifact of the first, coarser summary reading fields out of context — a useful example of why the verbatim-quote pass matters. |
| 13 | AUL – Detecting Airplane Mode Activation in iOS 26 Beta | 2026-08-16 | rule added | `aul_airplane_mode.toml` | extended an existing rule, not a new file |
| 14 | AUL – Touch Events | 2026-08-30 | no new rule | `aul_touchscreen_events.toml` | `"received tapToWake"` and contact-presence already covered by `aul_touchscreen_events.toml`. `"Dispatching digitizer event"` (raw digitizer flags) not covered — low value on top of what's already tagged, not added. Tested on iOS 18.5. |
| 15 | Generating a Sysdiagnose via AssistiveTouch | 2026-08-30 | rule added | `aul_sysdiagnose_generation.toml` (new file) | Genuinely new event, not covered by any existing rule — new tag `sysdiagnose_generation`. Verbatim check confirmed both OS-generation message variants share the `"Generating sysdiagnose"` substring. Tested iOS 18.2.1 and iOS 12.5.7. |
| 16 | Unlocking a MacBook with the Touch ID Sensor | 2026-08-16 | rule added | `aul_biometric_sensor_events.toml` | extended an existing rule (`setFingerOnState: FingerON`), not a new file |
| 17 | Touch Events on the iOS On-Screen Keyboard | 2026-08-30 | rule added | `aul_keyboard_activity_touch.toml` (new file) | `appTouchDown`/`appTouchUp`/`appTouchDragged` under category `KeyboardSignposts` already covered. The separate `"touch down"`/`"touch drag"` pair under category `KeyboardTouch` (verbatim-confirmed as its own subsystem/category, distinct log lines) was added as a companion rule, same pattern and same tag as `aul_keyboard_activity_signposts.toml`. |
| 18 | Apple Watch Crown and side button interactions | 2026-08-16 | rule added | `aul_watch_crown_button.toml` | |
| 19 | Emergency SOS – Decoding the Cross-Device "Help" Handshake | 2026-08-30 | rule added | `aul_emergency_sos.toml` | iPhone-side predicates already covered. Added the two locationd-side predicates (`EmergencyEnablementAssertion`, `kCLEmergencyEnablementAssertion`) — earlier in the chain than sosd's own broadcasts. The post's third predicate, the watch-side `"Description: Button long-held"`, turned out on cross-check to be the *exact* generic long-hold predicate already in `aul_watch_crown_button.toml` (#18) — deliberately left out of this rule rather than double-tagging every ordinary long hold as `emergency_sos`; correlate the two rules' tags by timestamp instead. Tested watchOS 26.2. |
| 20 | Project Stark — Forensic Reconstruction of the CarPlay Handshake | 2026-08-16 | rule added | `aul_carplay_connection.toml` | |
| 21 | Why a single artifact never tells the whole story | 2026-08-30 | no new rule | | ALR-method essay (part of a 6-week series); uses existing Face ID predicates purely as illustration, explicitly "not casework". |
| 22 | Reading the Unified Log by evidential strength, not by timestamp | 2026-08-30 | no new rule | | ALR-method essay, series intro; same illustrative Face ID example as #21/#25, no new predicates. |
| 23 | The anchor comes from outside the log | 2026-08-30 | no new rule | | ALR-method essay; no predicates, discusses investigative-window sizing as methodology only. |
| 24 | Recovering a dialed number from the Unified Log | 2026-08-16 | rule added | `aul_dialed_number_recovery.toml` | tested on iOS 26.6 (build 23G71) |
| 25 | Proximity is not causality | 2026-08-30 | no new rule | | ALR-method essay; contrasts `prewarmCamera` vs. actual auth as a reasoning example, no new predicates. |
| 26 | Same unlock, three different stories | 2026-08-30 | rule added | `aul_unlock_sessions.toml`, `aul_biometric_sensor_events.toml` | macOS Touch-ID-vs-password disambiguation, verbatim-confirmed against six actual log lines. `"Transition: locked ->"` already covered. Added to `aul_unlock_sessions.toml`: `"matchResult:timestamp: MATCH"`, `"has received no-match"`, `"lockScreenImmediateFromTouchIDPress"`, `"authenticated as user"`, `"right 'system.login.screensaver'"`. Added to `aul_biometric_sensor_events.toml`: `"TouchID button pressed: 1"` (hardware press, macOS counterpart to the existing iOS "Home Button Was Pressed"). `"Attempt #:"` left out as too generic/collision-prone on its own. Tested macOS 26.6.2 (build 25G83), Mac16,8/M4 Pro. |
| 27 | Backward reasoning from a provable endpoint | 2026-09-04 | no new rule | | ALR-method essay (principle 4); discusses FileVault/Touch ID/session-state reasoning conceptually, no quoted log lines or predicates. |
| 25 (re-read) | Proximity is not causality | 2026-10-04 | 2 rules added | `aul_wake_gesture.toml`, `aul_lift_to_wake.toml` (new files) | Re-read for iLEAPP's new orientation artifact. Verbatim `Gesture notification: 1(Detected), Mode:Normal, Start:FaceUp, End:Level, …` (`com.apple.locationd.Motion:WakeGesture`) and SpringBoard's `Transition received: (sleep -> wake)` (`com.apple.SpringBoard:LiftToWake`) are one lift-to-wake event; the `prewarmCamera` line after them is not Face ID. Both added, same tag `wake_gesture`; the LiftToWake rule is scoped to that subsystem/category. Only `sleep -> wake` is documented. |
| 27 (re-read) | Backward reasoning from a provable endpoint | 2026-10-04 | caveats added | `aul_biometric_match.toml`, `aul_unlock_sessions.toml`, `aul_unlock_keybag_transitions.toml` | A successful Touch ID match with the machine already unlocked changes nothing (→ match lines get their own tag); password-verification/authentication-failure lines appear where no password was typed (strings not named); several processes relaying one keybag transition are one message. |
| 28 | What a busy phone forgets | 2026-10-04 | rules changed | `aul_unlock_sessions.toml` (v2), `aul_unlock_keybag_transitions.toml` (new file) | Five "families" with their predicates: `handle_async_keybag_unlock`, `Sending notification for volume` (both kernel, the unlock endpoint — both added), `subsystem == "com.apple.chrono" AND category == "keybag"` (added as its own rule, narrowed to `Transition:` lines as iLEAPP/DLEAPP do), `PearlCamFrameReceived` (already in `aul_biometric_sensor_events.toml`), process `biometrickitd` (a whole process, not a tag). Kernel lines gone within 13.2 h on a phone in daily use, keybag lines survived — written into the rule comments as an absence caveat. iOS 26.6.2. |
| — | The stop rule: absence needs proven coverage (listed as #29 on the ALR page) | 2026-10-04 | caveat added | `aul_unlock_sessions.toml` | No new predicates. 158 kernel keybag unlock lines and 370 keybag transition lines in a 67-minute acquisition window with no unlock in the reference session — added as an acquisition caveat. |
| — | ALR method page, https://thesisfriday.com/alr | 2026-10-04 | no new rule | | Describes the method (six principles, CC BY-NC-ND 4.0 wording), no search terms. iLEAPP/DLEAPP cite "Tim Korver, 'Apple Unified Log search term and process cheatsheet' (thesisfriday.com/alr)" — as of 2026-10-04 that cheatsheet was not published there or anywhere else on the site (checked all 40 sitemap URLs); the "CLI cheatsheet" is #11 (commands only). **Superseded 2026-10-17:** the cheatsheet was published with #31, see that row. |
| — | How to investigate the Apple Unified Log | 2026-10-04 | no new rule | | Workflow page; lists the artifacts the author has validated (#8, #10, #13, #14, #16-#20, #24, #26, #28), all already reviewed here. |
| 30 | From device to searchable text: how I work with the Unified Log (https://thesisfriday.com/unified-log-first-workflow/, 2026-10-02) | 2026-10-17 | no new rule | | Beginner workflow: secure the log the same day (unlock traces gone within about a day on a busy device), hash every file of the `.logarchive` and the hash list, `log show --info --debug` (hidden levels otherwise make an empty result ambiguous), always give `--start`/`--end` rather than `--last`, iLEAPP for known traces, own reference actions for unknown ones. No search terms. |
| 31 | A hit is not a trace: search terms that mislead (https://thesisfriday.com/unified-log-search-terms-cheatsheet/, 2026-10-16) | 2026-10-17 | rules changed + citations corrected | `aul_unlock_sessions.toml` (v3), `aul_touchscreen_events.toml` (v4), `aul_biometric_sensor_events.toml` (v2), `aul_usb_power_connections.toml` (v2), `aul_keyboard_activity_touch.toml` (v2), `aul_passcode_field.toml` (v2), `aul_system_gestures.toml` (v2), `aul_app_launch.toml` (v2), `aul_app_focus_lifecycle.toml` (v2), `aul_usb_host.toml` (v2); citations/caveats only (no version change) in `aul_device_orientation`, `aul_wake_gesture`, `aul_system_gestures`, `aul_system_gestures_springboard`, `aul_biometric_match`, `aul_passcode_field`, `aul_hardware_buttons`, `aul_hardware_buttons_springboard`, `aul_usb_host`, `aul_screen_lock_state` | Publishes the "Apple Unified Log — search term and process cheatsheet" (PDF `AUL_cheatsheet_search_terms_EN_v2.pdf`, 5 pages, CC BY-NC-ND 4.0; measured on iOS 12.5.7, 18.2.1, 26.0, 26.6.1 and macOS 26.6.2 unless stated otherwise) — the source iLEAPP cites and this log listed as unpublished. PDF read in full, every term compared against the rule files. **Citations:** each rule that cited iLEAPP because the cheatsheet was unpublished now cites the cheatsheet where its term is verbatim in v2. Not in v2, so iLEAPP stays the source: `gestureRecognizerShouldBegin` (`aul_system_gestures_springboard`), `launching clients due to connectType` (`aul_usb_host`; v2 gives `connectType: 2`), and the two exact `SBUIPasscodeTextField` message forms (`aul_passcode_field`; v2 lists the class name). **Misleading terms (the post's four groups):** bare `tapToWake`, `SBSOSClawGestureObserver`, `SS disabled: YES, reason: SOSTriggered`, `success=YES`, `Prewarming`, `HIDEvent Power`/`Volume`, `homeButton` and the iOS 12 SpringBoard/CoreMotion orientation name are matched by no rule. `Gesture notification: 1(Detected)` (three processes) and one `system gesture stealing the touches` line (an edge touch, not a swipe) were already caveated. Caveats added: `Transition: locked ->` counts processes (3-5 per unlock) and is absent on a biometric unlock; `Touch entered` carries the screen size, not the finger position; `FD Distance 0` means no detection; four USB levels give four counts; `Device unlocked` is the iOS unlock-count line. **Added:** `Unlock succeeded, with password` (macOS; closes the row-17 deferral below), `send tapToWake`, `tapToWakeDidRecognize`, `isFaceDetected=1`, `AppleUSBCableDetect`, `Suppress Scanning State` (passcode field row), `SBGrabberTongue` (edge-swipe row), `SBIconLocationDock`/`SBIconLocationRoot` and `AppSandbox request successful` (`aul_app_launch`), `Icon touch began` (`aul_app_focus_lifecycle`, next to `Icon tapped` as in the cheatsheet row), `handleChargingStateUpdate`/`State:Charging`/`State:Disconnected` (`aul_usb_power_connections`), `connectType: 2` (`aul_usb_host`) — each into the rule of the cheatsheet row it is listed in, as given there; `touch up` was already covered by the `KeyboardTouch` category match (description only). **Not added:** `Timestamp` — the cheatsheet itself calls it a join key, not an event; `Prewarming` — the cheatsheet says a prewarmed app is not a launched app. **Open:** `Dispatching` and `LAUNCH:` — the cheatsheet uses them inside a cut marker window ("a count over a whole file is meaningless"), while a rule tags the whole archive; adopting them is a maintainer decision, not yet taken. **Inconsistency in the source:** for `is now UN-locked` the PDF gives one line per unlock on macOS, the post three — written into `aul_unlock_sessions.toml`. Not checked against real AUL data (the processed reference session from 2026-09-20 no longer exists). |

| 32 | From hits to a reconstruction: search term sets for the Unified Log (https://thesisfriday.com/unified-log-search-term-sets/, 2026-10-23) | 2026-11-07 | 1 term added | `aul_audio_volume.toml` (v2) | Publishes the companion "search term sets" sheet (PDF `AUL_cheatsheet_search_term_sets_EN.pdf`, 3 pages, 12 sets, CC BY-NC-ND 4.0; same measured builds as v2). Every term in the sets compared against the rule files. Only gap: `VolumeDecrement`. It is also in the v2 search term sheet next to `VolumeIncrement` and was missed in the #31 pass. Added, and seen on the reference load (row 19 below). Not added: `inBioUnlock` (already tagged where it appears in a keybag `Transition:` line), `finished:` and `Start:FaceUp` (on the same lines as matched `firstDown:` / `Gesture notification:`), `LAUNCH:` and `Dispatching` (still the open marker-window question from #31). **New caveat, not yet written into a rule:** the post's iOS 18.2.1 Face ID chain carries `Transition: locking -> unlocked`, while the sheet says `Transition:` is absent on a biometric unlock. `aul_unlock_keybag_transitions` tags that line; the absence caveat in `aul_unlock_sessions.toml` refers to the `locked ->` form. **On #31's open inconsistency:** the sets sheet also gives one `is now UN-locked` line per unlock on macOS, siding with the PDF over the post. The #31 post page was modified on 2026-10-18; its PDF is unchanged (Last-Modified 2026-10-14). |

**Gaps:** none left within #1–32 as of 2026-11-07. New episodes start as `pending` when
published. Also tracked from the same review: Lionel Notari's
[unlock post](https://www.ios-unifiedlogs.com/post/ios-unified-logs-unlock), source of
`Unlock attempt succeeded` and `Base unlock behavior received biometric event` (both added
2026-10-04); the rest of ios-unifiedlogs.com has not been reviewed.

**Methodology note on this batch:** the first read of each post used an AI-summarized
extraction, which surfaced two false positives (#12's two "gaps" both turned out to
already be on the same log line as an already-matched predicate, just described out of
context by the summary). Every row marked `rule added` above was re-checked with a
second, verbatim-quote-only pass before anything was written into a `.toml` file — but
that is still a blog post's own quoted log lines, not an independent read of a real raw
device record. Per [[aul_pattern_of_life_categorization]]'s own lesson: treat these as a
solid first cut, not a substitute for spot-checking against real AUL data if/when that
becomes available.

---

## Android Intrusion Logging — AOSP / MVT / ALEAPP

Not a blog series — tracked as a single entry. The Intrusion Logging feature itself
comes from [Amnesty International Security Lab's
announcement](https://securitylab.amnesty.org/latest/2026/05/android-intrusion-logging-as-a-new-source-of-data-for-consensual-forensic-analysis/)
(built by Google with Amnesty for spyware/"consensual" forensic analysis). Primary
source for the rule content is AOSP's own `SecurityLogTags.logtags`/`SecurityLog.java`
(Apache-2.0), for tag ID, event name and meaning in all 46 `security_event` rules
(`rules/examples/intrusion_log_*.toml`, 48 files with `dns_event`/`connect_event`).
The JSON key names were checked against two independent tools: Amnesty's own [Mobile
Verification Toolkit](https://github.com/mvt-project/mvt) (`SECURITY_EVENT_TAGS`) and
[ALEAPP](https://github.com/abrignoni/ALEAPP) — for validation only, not as a text
source. ALEAPP's `_SECURITY_TAGS` uses AOSP's names, which differ from the JSON key for
nine tags; its notes name three of the export spellings (`adb_shell_cmd`,
`adb_sync_send_file`, `key_destruction`).

**Texts rewritten 2026-12-29:** display names and descriptions were close to MVT's,
which is under the MVT License 1.1 (not compatible with Apache-2.0). All 46 were written
anew from the AOSP Javadoc, the display names replaced by AOSP's constants. No `match` or
`tag` change, so no version change.

**Open:** current MVT lists `media_mounted`, `media_unmounted` and `key_imported` for
exports; our rules match `media_mount`, `media_unmount` and `key_import`. Needs a real
export to settle.

Android's own docs describe this feature as still being expanded, so worth re-checking against a fresh AOSP/MVT state when a new SecurityLog tag ships.

**Reviewed:** 2026-09-02.

---

## iLEAPP `logarchive` — Alexis Brignoni et al. — https://github.com/abrignoni/iLEAPP

The rest of the AUL pack is sourced from the reference post ["Apple Unified Log
Predicates in iLEAPP: The Reference"](https://leapps.org/blog-post?post=2026-08-01-unified-log-predicate-reference)
(2026-08-01), a snapshot of iLEAPP's `scripts/artifacts/logarchive.py` at that date.
iLEAPP has kept changing since, so the pack is only as current as that snapshot.

**Compared:** 2026-09-20, against iLEAPP `3de3aa0d` (2026-09-17), `message_contains`
lists only (static text comparison — no rule was run against real AUL data). 24 of the
32 artifacts that map onto an `aul_*.toml` rule have an identical predicate set; the
rows below are everything that differs. Where a row cites the reference post or a
Thesis Friday episode it was re-read verbatim (post body, not a summary).

Rows 1-4 and 8 were additionally checked on 2026-09-20 against one processed AUL load
(6,414,050 records, 2024-11-02 to 2024-12-03, a single device, OS version not
determined), read-only. That is one image: it can show that a predicate does or does
not fire there, not how it behaves on other OS releases.

| # | Artifact / rule file | Reviewed | Outcome | Notes |
|---|---|---|---|---|
| 1 | Navigation — `aul_navigation.toml` | 2026-09-20 | rule changed (v2) | Our 15 English guidance phrases are the reference post's navigation list, which (unlike the other sections) carries no `Observed:`/`Sources:` line. iLEAPP replaced it on 2026-08-25 (commits `88ef812a`, `e1f68bf2`) with `subsystem LIKE 'com.apple.Navigation%'` after the phrases returned 0 rows across six en-US images (117,678,121 records, iOS 16.5–26.5.2); iLEAPP states that spoken-guidance text during live navigation is untested. Real-data check: the 15 phrases matched 0 rows; subsystem `com.apple.Navigation` matched 77 (six categories: MNLocationProvider, MNNavigationXPC, MNNavigationService, MNNavigationStateManager, MNRouteStorage, Navd); `com.apple.corenavigation` (5,239 rows) is a different framework and is not matched. Rule now uses the new `subsystem_prefix` match key (exact-case prefix, string or list); `com.apple.navigation.VirtualGarage` (lowercase `n`, from iLEAPP's images, absent here) is listed explicitly. The tag value is now `maps_navigation_activity` (was `navigation`, which never matched on real data): it means framework activity, not a followed route. |
| 2 | Airplane mode — `aul_airplane_mode.toml` | 2026-09-20 | no change (kept) | `isAirplaneMode = 0/1` (from Thesis Friday #13) is a `Calling _CTServerConnectionGetCellularDataSettings()` getter call, logged by SpringBoard on the way on and by `wifid` on the way off; #13 documents one toggle sequence on one iPhone 12, iOS 26 beta 1. The reference post lists these reads under "not events" ("present by the tens of thousands"). Real-data check: only 15 such rows in the whole load (9 with `= 1`, 6 with `= 0`), from several different callers (`sharingd`, `routined`, `siriactionsd`, SpringBoard) — so the volume claim did not reproduce, but the reads are clearly not toggle events: `= 0` appears from other processes hours before, and again seconds before, the one real toggle. That toggle is logged separately by lines the rule already matches (`Toggle AirPlane Mode state to on`, `Airplane Mode is now 1`, `Airplane mode changed from false to true`). On this OS the two needles add reads, not events; whether iOS 26 still logs the toggle lines is untested. Kept as is: the needles are not wrong, they record a state read rather than an event, and the rule's real toggle detection is unaffected. |
| 3 | USB — `aul_usb_power_connections.toml` | 2026-09-20 | no change (kept) | `pluggedIn 1` (Thesis Friday #9) is the RestrictedPerfMode `evaluatePowerMode` line. The reference post names `evaluatePowerMode` as a state poll present by the tens of thousands and does not collect it. Real-data check: 4,359 `evaluatePowerMode` rows, every one redacted to `evaluatePowerMode resources <private>`, so `pluggedIn 1` matched 0 rows — neither harmful nor useful on this load, and the poll-volume claim could not be tested. The cable-detect predicates (`IOAccessoryUSBConnectShim`, 32 rows) fire as documented; they also catch the `PMRD: Added/Removed IOAccessoryUSBConnectShim … idle sleep preventers` bookkeeping lines around each plug/unplug. Kept as is: the poll concern is untestable on the available load, so nothing supports removing it. Revisit if a load with unredacted `evaluatePowerMode` lines is available. |
| 4 | Touchscreen — `aul_touchscreen_events.toml` | 2026-09-20 | rule changed (v2) | We match `" presence:"`; iLEAPP matches `contact _ presence:` (`_` = one character). Thesis Friday #14's verbatim line is `contact 0 presence: touching`. Real-data check: ours 281 rows, iLEAPP's 181, iLEAPP-only 0 — so ours adds 100 rows (36%) and every one of them is a CommCenter modem line (`… emergency numbers presence: N`, categories `pb.qmi.1`/`pb.qmi.2`), false positives. Contact indices seen were 0–6, so `contact 0`…`contact 9` needles reproduce iLEAPP's set exactly. Note both patterns also tag the `none` (66) and `withinRange` (39) states, not only `touching` (76). Changed: `" presence:"` replaced by `contact 0`…`contact 9 presence:`; on the same load that gives 181 rows, identical to iLEAPP's wildcard pattern (0 disagreements), and drops the 100 modem lines. The `none`/`withinRange` note stays: the rule description now says digitizer state changes rather than fingers on glass. |
| 5 | Dialed numbers — `aul_dialed_number_recovery.toml` (v2), new `aul_call_status_update.toml`, new `aul_dialpad_entry.toml` | 2026-09-20 | rule changed + 2 rules added | Re-read Thesis Friday #24 verbatim. Real-data check: all 10 `kPhoneNumber` matches in the load were `#EmergCon,EMERGENCY:notification,kPhoneNumberStatusNotification` (category `Emergency`) — false positives of the v1 bare-substring rule; scoped to category `call.provider` it matches 0 there. `kActionType` (hang-up block, shares `kUuid`) added to the scoped rule. `Call(StatusUpdate)` (category `call`) and the `ContactSearchManager` "Searching for"/"Search cancelled for" chain became their own rules, since one rule cannot OR across categories. Neither `kActionType`, `Call(StatusUpdate)` nor `ContactSearchManager` occurs in the local load, so those three predicates rest on Thesis Friday #24 (iOS 26.6, one device) and iLEAPP's counts, not on local validation. `ContactSearchManager` is narrowed to the two documented message forms; iLEAPP matches the whole category. |
| 6 | CarPlay — `aul_carplay_connection.toml` (v2) | 2026-09-20 | rule changed | Re-read Thesis Friday #20 verbatim. Added `Found USB DirectLink` (airplayd; the post's wired-session discriminator, reproduced in 3/3 runs). iLEAPP's `CarPlay session vehicle inform` is the same wifid line our `WiFiDeviceManagerSetCarPlaySessionState` needle already matches — no change. iLEAPP's `CarPlay Connection Event` does not occur in the post and its provenance was not found — not added. iLEAPP's broad `session isAuthenticated` also matches the ~70-per-run `:0, isActivated:0` variant; ours stays the `:1, isActivated:1` form. iLEAPP's generic filter lists `…accessories.endpoint.accessroryInfoChanged` (sic) — as spelled it cannot match the real `accessoryInfoChanged` event. No CarPlay session exists in the local load, so nothing here is locally validated. |
| 7 | Uncovered "wide net" patterns | 2026-09-20 | pending | ~25 patterns in iLEAPP's `logarchive_artifacts` catch-all have no rule here (screenshot, walking bout, ringer state, brightness, SOS claw gesture, Siri speech request, accessory connections, charger state, …). The reference post says they have no dedicated report yet; no per-pattern provenance was read. Candidate pool, not validated rules. |
| 8 | Case sensitivity (all `aul_*` rules) | 2026-09-20 | no change needed on this load | iLEAPP's `LIKE` is case-insensitive for ASCII; Peach's `message_contains` is a case-sensitive substring test. Checked on the one concrete pair, iLEAPP `Received Orientation` vs. our `Received orientation.`: 0 rows for the capitalized form, 51 for ours. A case-insensitive scan finds 7 more rows, but those are a different FrontBoard message (`Received orientation update: <FBSOrientationUpdate …>`), not a capitalization variant. No case-driven loss was observed here. |

**Not a gap:** `USB Power (VBUS) Present` — iLEAPP itself calls it version insurance;
every VBUS line on its images already carried the `IOAccessoryUSBConnectShim` prefix
that `aul_usb_power_connections.toml` matches.

**Caveat on this whole section:** iLEAPP's own counts and "poll" classifications are
the maintainer's claims, partly produced with AI assistance (per its commit trailers and
artifact authorship lines); none of them were re-derived here. Rows 1–3 in particular
should be settled against real AUL data before a rule is changed or removed.

### Compared 2026-10-04 — iLEAPP `13ceabc`, DLEAPP `426e91d`

Diff of iLEAPP `scripts/artifacts/logarchive.py` from `3de3aa0d` to `13ceabc` (commits
`055b35a` and `5d3b32f`, 2026-10-03) and DLEAPP's new `scripts/artifacts/macosUnifiedLogs.py`
(commits `1b3b447`, `1c83779`, `d5fb022`, 2026-10-03). Both repositories are MIT-licensed.
Static comparison only: no rule was run against AUL data in this pass; every rule file says
which source each predicate rests on and where it was observed.

iLEAPP's new search terms come from Tim Korver's "Apple Unified Log search term and process
cheatsheet", which was not public at the time of this pass (see the Thesis Friday section).
Where a term also appeared in a public post (Thesis Friday or Lionel Notari) that post was
cited; otherwise iLEAPP's commit was. Since 2026-10-17 the rules cite the published
cheatsheet (Thesis Friday #31) wherever their term is verbatim in it, with iLEAPP kept as
the route of adoption and for its image counts; the "Cheatsheet only" notes below refer
to that.

| # | Artifact / rule file | Reviewed | Outcome | Notes |
|---|---|---|---|---|
| 9 | Touch — `aul_touchscreen_events.toml` (v3) | 2026-10-04 | rule changed | `Touch entered` (backboardd) added. Cheatsheet only; iLEAPP saw it on iOS 26.5.2 only. |
| 10 | Unlock — `aul_unlock_sessions.toml` (v2), `aul_unlock_keybag_transitions.toml` (new) | 2026-10-04 | rule changed + 1 rule added | Added `is now UN-locked` (cheatsheet), `Unlock attempt succeeded` (Notari), `Sending notification for volume` and `handle_async_keybag_unlock` (Thesis Friday #28; the latter is not in iLEAPP). All keybag `Transition:` lines in `com.apple.chrono:keybag` as a separate rule, same tag. `matchResult:timestamp: MATCH` / `has received no-match` moved out to row 11 — after a re-tag, entries tagged `unlock_sessions` for those two by v1 carry `biometric_match` instead. |
| 11 | Biometric match — `aul_biometric_match.toml` (new) | 2026-10-04 | rule added | `matchResult:timestamp:` (now including NO-MATCH) and `has received no-match` (#26), `Base unlock behavior received biometric event` (Notari), `matchResultHandler: MATCH` (cheatsheet). Own tag `biometric_match` because a match is not an unlock (#27). |
| 12 | Passcode field — `aul_passcode_field.toml` (new) | 2026-10-04 | rule added | Both `SBUIPasscodeTextField` forms, cheatsheet only. The process column separates the lock screen from other authentication prompts. |
| 13 | Hardware buttons — `aul_hardware_buttons.toml`, `aul_hardware_buttons_springboard.toml` (new) | 2026-10-04 | 2 rules added | Category `Button` + `firstDown:`; subsystem `com.apple.SpringBoard.buttons` + `press count:` / `Lock button single press recognized` / `SOS button gesture: press type=`. Cheatsheet only. iLEAPP anchors the SpringBoard texts at the message start; Peach matches them as substrings within the subsystem. |
| 14 | Orientation — `aul_device_orientation.toml` (v2), `aul_wake_gesture.toml` (new) | 2026-10-04 | rule changed + 1 rule added | `[TTW] Orientation changed` added (cheatsheet). `Gesture notification:` (#25) as its own rule with tag `wake_gesture`. iLEAPP's broader `Received orientation` (no period) is not adopted: it also takes FrontBoard's `Received orientation update:` (row 8). |
| 15 | System gestures — `aul_system_gestures.toml`, `aul_system_gestures_springboard.toml` (new) | 2026-10-04 | 2 rules added + engine key `category_prefix` | `system gesture stealing the touches` (backboardd) and iLEAPP's `category LIKE 'SystemGesture%' AND event_message LIKE '%gestureRecognizerShouldBegin%'` (SpringBoard's recognizers: DeckGrabberTongue, Control Center, Cover Sheet). The source gives only the category stem, so the new `category_prefix` key was added to match it as written. Cheatsheet only. |
| 16 | USB host — `aul_usb_host.toml` (new) | 2026-10-04 | rule added | `AppleUSBCableType`, `launching clients due to connectType`, `usb_host_connected`, `bump_connection_count`. Cheatsheet only. An acquisition produces the same lines. |
| 17 | DLEAPP macOS Screen Unlock — `aul_unlock_sessions.toml` (v2) | 2026-10-04 | rule changed | `LWDefaultScreenLockUI loginPressed:]`, `password is CORRECT`, `ODRecordVerifyPassword failed`, `pam_authenticate failed` added — all verbatim in #26, so they rest on Thesis Friday, not on DLEAPP. `Unlock succeeded, with password` (DLEAPP only: macOS 11.2.1 and 15.4) not added, deferred with row 18 — added 2026-10-17 (v3) once the published cheatsheet documented it for macOS 26.6.2, see Thesis Friday #31. DLEAPP scopes them to the writing process (`process_image_path LIKE '%/loginwindow'` etc.); Peach's `process` key compares the full path exactly, so the distinctive message texts are matched unscoped. |
| 18 | DLEAPP macOS, other 11 artifacts | 2026-10-04 | deferred → adopted 2026-12-24 (row 32) | Not adopted at the time: DLEAPP's notes and selections have been corrected often in recent commits (e.g. `d5fb022`, `ae53769`), so these wait until the modules settle. Artifacts: Authorization rights, TCC requests, Gatekeeper, Disk Arbitration, XProtect/MRT, shutdown/reboot, sudo, screencapture, sleep/wake, USB mass storage, login window sessions, iOS device connections. Sourced from DLEAPP's own test images (macOS 11.2.1, 14.6.1, 15.4), not from Thesis Friday. Most need process scoping (`sudo` + `COMMAND=`, `screencapture` + `launched with`), i.e. a process-name match key. Candidate pool. |

### Compared 2026-11-07 — iLEAPP `035f0f2` (2026-11-04), including Hexordia's contribution

Diff of `scripts/artifacts/logarchive.py` from `13ceabc` to `035f0f2`. It adds 22
artifacts (42 → 64) and extends 9. Hexordia's contribution was announced in
[Hexordia's blog post](https://www.hexordia.com/blog/ileapp-sysdiagnose-unified-log-parsers)
(Kevin Pagano, 2026-11-05) and landed in commits from 2026-10-06 to 2026-10-21. The
announcement describes several artifacts more strongly than iLEAPP's own artifact notes
do, so rules cite the notes:

- `wake_source`: the post says it "pinpoints the exact event that triggered the screen to
  turn on". The notes say what each name means, and whether the screen turned on, is not
  established.
- `app_snapshots`: the post says the snapshots preview what was on screen. The notes say a
  row records that a file was written. Only 19 of 233, 83 of 429 and 67 of 187 logged paths
  were present in the extraction.
- `weather`: the post mentions coordinates. The notes find them in clear only on the
  iOS 14.3 image.
- AirDrop: the post mentions validation-record hashes. The notes found no such entry on 14
  images.
- `app_state`: the search terms are "provided by Hexordia as part of private R&D work". What
  the entries mean "is not sourced here".

Hexordia's sysdiagnose parsers (`sdl_*.py`: FDR report, remotectl dump state, spindump,
transparency log, disks, preferences, user settings, Bluetooth and Wi-Fi status) read plist
and text files, not log entries, so they are out of scope for the rule pack. The Unified Log
parser is unchanged: iLEAPP pins `unifiedlog_iterator` v0.7.0, the same `macos-unifiedlogs`
release Peach uses. The changes in `scripts/unifiedlogs.py` only speed up filtering and
report progress.

**Real-data check:** one processed load, iOS 18.0.1 (22A3370) per locationd's `system
version` line, 6,414,050 records, 2024-11-02 to 2024-12-03, one device. It is the same
device as the 2026-09-20 check, now with the OS version determined. The new rules were run
through Peach's own `Rule::matches` on that load: every change only added matches, and no
existing match was lost.

| # | Artifact / rule file | Reviewed | Outcome | Notes |
|---|---|---|---|---|
| 19 | Audio status — `aul_audio_volume.toml` (v2) | 2026-11-07 | rule changed | `VolumeDecrement` added (Thesis Friday cheatsheet v2 and #32; iLEAPP lists only `VolumeIncrement`). 4 lines on the load, backboardd `Button`, down/up pairs with usage `0xEA`. iLEAPP's own change from `rawVolume…Press` to the unanchored `VolumeIncreasePress` / `VolumeDecreasePress` (commit `69a8859d`) matches exactly the same 10 lines on this load (all `RECEIVED rawVolume…Press`), so it was not adopted. |
| 20 | Tethering — `aul_tethering.toml` (v2) | 2026-11-07 | rule changed | `Tethering is now disabled with` (`3e238043`) added. 2 bluetoothd lines, 9 ms apart, for one change. |
| 21 | Wi-Fi — `aul_wifi_status.toml` (v2) | 2026-11-07 | rule changed | `Auto join association succeeded` (`bf5126a0`) added. 1 wifid line with the SSID in clear, 0.6 s after the already matched `Attempting auto join association`. |
| 22 | Wake source — `aul_wake_source.toml` (new) | 2026-11-07 | rule added + engine key `message_prefix` | `subsystem = com.apple.SpringBoard` plus a message starting with `wake source:`, as in iLEAPP (`5b993a46`). 33 lines on the load: Notification 15, LockButton 11, ACPowerChange 5, LiftToWake 1, Touch 1. 8 of the Notification lines fall on the full second at 10:48:00 or 17:00:00 UTC on five days. Own tag `wake_source`. |
| 23 | Lock status — `aul_screen_lock_springboard.toml` (new) | 2026-11-07 | rule added | `UILocked:` anchored at the message start within `com.apple.SpringBoard` (`bf5126a0`). iLEAPP anchors it because the text also occurs mid-message on iOS 14.3. On this load all 12 lines start the message (`UILocked: 0` / `1`, category `Common`), so the anchor changes nothing here. Same tag as `aul_screen_lock_state`. |
| 24 | Remaining new artifacts | 2026-11-07 | pending | Candidates, not adopted. Counts on this load: installd `TransactionLog` 0, `Made container live for` 1, CommCenter `App state` 50, IMS incoming calls 0, `Launch application` in UserNotifications 0. Not counted here: capture sessions, recording indicator, URL opens, app snapshots, VPN state, Lockdown flag, passkey store, shortcut actions, Family Hotspot. Weather, Data Usage, Battery Center, device identifiers and the TCC/location statedumps (states, not events, with values iLEAPP parses into columns) are lower value as tags. Per iLEAPP's notes `Hashes in validation record:` had 0 entries on 14 images. |
| 25 | Anchored search terms (all `aul_*` rules) | 2026-11-07 | engine key added | iLEAPP anchors several terms at the message start: `UILocked:`, `wake source:`, `App state`, `Discoverable mode changed from`, `press count:`, `Lock button single press recognized`, `SOS button gesture:`. Peach could only match substrings. The new `message_prefix` key is used by rows 22 and 23. The SpringBoard button rule (row 13) still uses substrings; switching it was not checked against data. |

### Compared 2026-12-24 — iLEAPP `60c65f71` (2026-12-20), DLEAPP `db95328` (2026-11-25)

Diff of iLEAPP `scripts/artifacts/logarchive.py` from `035f0f2` to `60c65f71`: four
commits touch it (`8ba3b5d5`, `e5be4aa6`, `dcc59f9b`, `2491ac3a`). DLEAPP
`scripts/artifacts/macosUnifiedLogs.py` read in full at its last change `db95328`
(upstream `abrignoni/DLEAPP` at `ecc2e77`, 2026-12-23; quiet for a month), covering the
artifacts row 18 deferred plus those added since `426e91d`.

Both sources now select AirDrop and media entries by Apple's log format strings with each
argument as a `LIKE` wildcard, scoped by process path (`LIKE '%/sharingd'`), subsystem and
category, and DLEAPP selects every macOS artifact the same way. Neither form fits
`message_contains`/`message_prefix`, so the engine gained `message_like` (whole message,
`%` wildcard) and `process_name` / `process_name_not` (last path segment). Both fold ASCII
case like SQLite's `LIKE`, which DLEAPP states as part of its selection (it changes row
8's premise for these keys; the older keys stay case-sensitive). `_` is literal and there is
no escape character. A source `OR` of differently scoped branches becomes several rule files
with the same tag. Pattern lists were copied from the sources by script (Python `ast`), not
retyped; the 73 sharingd AirDrop formats are identical in both.

**Real-data check:** the same iOS 18.0.1 load as above (6,414,050 records), every changed
and new rule run through Peach's own `Rule::matches`. It holds no AirDrop, CarPlay or
interaction-delete activity (sharingd logs only ShareSheet cache lines there), so those
rules rest on the sources' own measurements. No macOS data was available; the `aul_macos_*`
rules rest on DLEAPP's images (macOS 11.2.1, 14.6.1, 15.4).

| # | Artifact / rule file | Reviewed | Outcome | Notes |
|---|---|---|---|---|
| 26 | AirDrop — `aul_airdrop.toml` (v2) + 10 new `aul_airdrop_*.toml` | 2026-12-24 | rule replaced + 10 rules added | iLEAPP `e5be4aa6` and DLEAPP: 73 sharingd formats (sharingd, `com.apple.sharing`, category `AirDrop%`), `Discoverable mode changed to %` (any process), `Everyone mode expired - setting to %` (sharingd, `Daemon`), the AirDropUI accept format, the `SharingDaemon State` dump (empty subsystem/category); iLEAPP only: share sheet (7 sharingd formats, 7 any-process formats, `Activating com.apple.sharing.sharesheet` from a process other than sharingd); DLEAPP only: sharingd `SDAirDropSendService`/`discovered endpoint:`/... terms and `%transfer%` in category `AirDrop` or `AirDropUI`. Version 1's substrings (in any process) are gone. On the load: 0 for every branch, and 0 for version 1 too. |
| 27 | Media playback — `aul_media_playback.toml` (v2), new `aul_media_playback_any_process.toml` | 2026-12-24 | rule replaced + 1 rule added | iLEAPP `e5be4aa6`: 9 mediaremoted formats, 3 MediaRemote library formats from any process, subsystem `com.apple.amp.mediaremote`. Version 1 (`category = "MediaRemote"`) matched 3,489 entries on the load, mostly mediaremoted `POWER: ... power callback`; version 2 matches 2 (YouTube `ActiveNowPlayingPlayer` and `PlaybackState` changes), the any-process rule 0. |
| 28 | CarPlay — new `aul_carplay_accessory_disconnect.toml` | 2026-12-24 | rule added | iLEAPP `dcc59f9b`: three ExternalAccessory disconnect formats from the CarPlay process carrying a connection ID. `CarPlay Connection Event` not adopted (iLEAPP: legacy filter, meaning unconfirmed). 0 on the load (no CarPlay session). |
| 29 | App interaction deletes — new `aul_app_interaction_deletes.toml` | 2026-12-24 | rule added | iLEAPP `8ba3b5d5`: the request line in `com.apple.corespotlight` from a process other than searchd, `protectionClass:(null)` with an identifier count. The coreduetd count line and searchd's bundle line are not tagged: iLEAPP pairs them by time and bundle, which a per-entry rule cannot. 0 on the load. |
| 30 | Degraded import without uuidtext (iLEAPP `2491ac3a`) | 2026-12-24 | no rule; parser changed | Not rule content. iLEAPP now imports tracev3 data without a uuidtext directory, marks the run DEGRADED and counts the entries whose message is the parser's placeholder note. Peach's AUL parser refuses a raw `diagnostics` extraction without a sibling `uuidtext` folder with an error naming the missing folder (`select_provider` in `src/parsers/aul.rs`), iLEAPP's former behaviour. Changed the same day: Peach now loads such an extraction and counts, per file, the entries whose message is the parser's note, which also catches a uuidtext folder that is present but empty or incomplete (iLEAPP checks the folder only); see `docs/supported-sources.md`. |
| 31 | Kernel unlock lines — `aul_unlock_sessions.toml` (v4), new `aul_unlock_kernel_volume.toml` | 2026-12-24 | rule split | DLEAPP Screen Unlock scopes `apfs is being UN-locked`, `is now UN-locked` and `Sending notification for volume` to `/kernel`: the `log` command writes the latter two in its arguments when searching. Moved to the new rule with `process = "/kernel"`. On the load all 59 such entries come from `/kernel`; 67 + 59 entries, union 96, same as version 3 (30 lines also carry `handle_async_keybag_unlock`, which stays in `aul_unlock_sessions`). DLEAPP's other Screen Unlock terms were already in the rule (row 17) and are left unscoped. |
| 32 | DLEAPP macOS artifacts (row 18 + App Sandbox + BatteryCenter) — 16 `aul_macos_*.toml`, `aul_tcc_requests.toml`, `aul_battery_center.toml` | 2026-12-24 | 18 rules added | Authorization rights, TCC requests, Gatekeeper, Disk Arbitration, XProtect, MRT, shutdown, reboot, sudo, screencapture, App Sandbox, sleep/wake (kernel and powerd), USB mass storage, login sessions, iOS devices (usbmuxd and any-process "attached"), BatteryCenter. Each scoped to DLEAPP's process; `/kernel` as `process = "/kernel"`. TCC and BatteryCenter also fire on iOS (12,037 and 1,624 on the load, the latter 1,610 SpringBoard + 14 BatteriesAvocadoWidgetExtension), so they carry no `macos` prefix; all other macOS rules match 0 there. DLEAPP's column extraction (TCC request grouping, BatteryCenter key/value split, App Sandbox name/PID) is not ported: a rule tags the entry. `AppSandbox request successful` is also in `aul_app_launch.toml` (cheatsheet), so those lines carry both tags. Closes row 18. |

---

## EVTX — Remote Desktop / Terminal Services, kernel events, DLEAPP cross-check

Compared 2026-09-20. **Sources:** the providers' own manifest message texts and field
names (OS message resources, as listed in nasbench's
[EVTX-ETW-Resources](https://github.com/nasbench/EVTX-ETW-Resources)), EricZimmerman's
[EvtxECmd maps](https://github.com/EricZimmerman/evtx) (MIT), Microsoft's Security
Auditing reference, ponderthebits' RDP event-log article (2018), and DLEAPP's
`windows*.py` modules at `697333a` (2026-09-20) as an independent cross-check — DLEAPP is
partly AI-authored and itself cites secondary sources, so it pointed at events but was not
used as a citation.

**Real-data check:** one Windows VM's exported `winevt` folder (LocalSessionManager/
Operational, System, Security; 168 / 2,531 / 24,157 records), read-only, run through
Peach's own EVTX parser and the embedded rules. That is one machine: it shows what fires
and how messages render there, not how a rule behaves on other Windows builds. It contains
no `RemoteConnectionManager`, `RdpCoreTS` or `RDPClient` log and no type-10 logon.

| # | Event(s) | Reviewed | Outcome | Notes |
|---|---|---|---|---|
| 1 | RemoteConnectionManager 1149 — `evtx_1149_rdp_connection_established.toml` | 2026-09-20 | rule added | Manifest text is "User authentication succeeded" (fields `Param1`-`Param3` in `UserData`). ponderthebits reports from testing that it is logged for a successful RDP *network* connection before credentials are entered, so the tag is `rdp_connection_established`, not an authentication. Not validated locally. |
| 2 | RdpCoreTS 131 — `evtx_131_rdp_connection_accepted.toml` | 2026-09-20 | rule added | "The server accepted a new {ConnType} connection from client {ClientIP}." Not validated locally. The EvtxECmd map for 98 of the same provider carries PowerShell fields and was not used. |
| 3 | ClientActiveXCore 1024 — `evtx_1024_rdp_client_connect.toml` | 2026-09-20 | rule added | Outbound RDP attempt. The provider is `Microsoft-Windows-TerminalServices-ClientActiveXCore`, not "RDPClient" (that is the channel name). Not validated locally. |
| 4 | LocalSessionManager 21-25 — `evtx_21_..` to `evtx_25_ts_*.toml` | 2026-09-20 | 5 rules added | Fields are in `UserData/EventXML`, `SessionID` is a JSON number. 21/22/23/24 checked on real records (all `Address = LOCAL`, i.e. console sessions — the events do not imply RDP). 25 not present locally. 24/25 reuse the tags of 4779/4778. DLEAPP reports the same five events. |
| 5 | Security 4624/4625, `LogonType` 10 — `evtx_4624_rdp_logon.toml`, `evtx_4625_rdp_logon_failure.toml` | 2026-09-20 | 2 rules added + engine key `event_data` | Microsoft: 10 = RemoteInteractive ("remotely using Terminal Services or Remote Desktop"); 12 = same, for internal auditing; 7 = Unlock. Only 10 is matched. `LogonType` is a JSON integer. No type-10 record locally (types 0, 2, 5), so only the field path/type was validated. |
| 6 | Security 4647 — `evtx_4647_logoff_user_initiated.toml` | 2026-09-20 | rule added | Same tag as 4634. Checked on 20 real records. |
| 7 | Security 4729 / 4733 / 4757 | 2026-09-20 | 3 rules added | Removal counterparts of 4728/4732/4756, same tag. 4729 and 4733 checked on real records; 4757 not present. DLEAPP's account-management module lists them. |
| 8 | Kernel-General 12/13, Kernel-Power 109/42 | 2026-09-20 | 4 rules added | 12 (22 records), 13 (20), 109 (20) checked; 42 not present. Event ID 12 is also logged by `Microsoft-Windows-UserModePowerService` on the same machines, so the provider is part of every match. 12 shares `system_boot` with 6005; 13/109 share `system_shutdown` with 1074. |
| 9 | DLEAPP: 4634, 4648, 7045 | 2026-09-20 | no change | Already covered. DLEAPP's `windowsServices` reads the SYSTEM registry hive — not EVTX, out of scope. |
| 10 | Existing 4624/4625/4634 message templates | 2026-09-20 | bug fixed | On real records the templates showed a literal `{LogonType}`: the field is a JSON integer and the renderer only accepted strings. Now rendered (numbers and bools). Found by checking every built-in template against the real records; of the 18 templates then shipped, 12 had a real sample, and the other 9 of those rendered fully. |
| 11 | Group templates 4728/4732/4756 | 2026-09-20 | improved | `MemberName` is `-` for local accounts on every real record; the templates now also show `MemberSid`. |

**Deliberately not added:** LocalSessionManager 41/42 (session arbitration; 42's meaning
not verified) and 32/34/54 (meaning unknown); RemoteConnectionManager 261 and the other
RdpCoreTS/ClientActiveXCore events; Terminal Services Gateway events; templates for 4778/
4779; a Kernel-Power 42 template (two manifest variants). LocalSessionManager 39/40 render
a message but carry no tag.

**Observation, not acted on:** the 4625 message shows `failure reason: %%2313` — that is
the source value (a message-table reference), rendered faithfully; translating the common
`%%` codes would be a separate, sourced mapping.

