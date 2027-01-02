# Rule pack changelog

What changed in each rule pack, rule by rule. Rule packs are published at
[kalink0/peach-rules](https://github.com/kalink0/peach-rules/releases); the
built-in rules of a Peach release are the same files as the pack built from
that release. Use this file to see what a tag means in a given pack, and
what a re-tag with a newer pack changes. To look up one rule's versions,
use [docs/rule-history.md](../docs/rule-history.md), generated from this
file.

A re-tag replaces all rule-based tags of a session with the result of the
active rules. Analyst tags and notes are not affected. The Activity Log
records which version of each rule set tags in every load and re-tag.

Format, checked by a test against the shipped rule files:

- One `## vN - YYYY-MM-DD` section per pack, newest first. Changes not yet
  in a published pack go under `## Unreleased` at the top.
- `### Added`: every new rule with its version, `` `rule_name` v1 ``.
- `### Changed`: every rule whose version changed, `` `rule_name` v1 → v2 ``,
  with what it now matches differently. A version changes when the rule's
  match conditions or tag change.
- `### Removed`: every removed rule with its last version,
  `` `rule_name` (was v2) ``.
- `### Notes`: free text, for example changes to descriptions or comments,
  which don't change a rule's version.

## v5 - 2027-01-01

Built from peach-forensics `b10498e` (Peach 2027.1.0), 268 rules. Requires
Peach 2027.1.0 or newer, because rules use the new `message_like` and
`process_name` match keys.

### Added

- macOS rules ported from DLEAPP (authorization rights, Gatekeeper, Disk Arbitration, XProtect and MRT scans, shutdown and reboot, sudo, screen capture, App Sandbox, sleep/wake, USB mass storage, login sessions, iOS device connections). Not yet checked against macOS data in Peach: `aul_macos_app_sandbox_requests` v1, `aul_macos_authorization_rights` v1, `aul_macos_disk_arbitration` v1, `aul_macos_gatekeeper_scans` v1, `aul_macos_ios_device_attached` v1, `aul_macos_ios_device_usbmuxd` v1, `aul_macos_login_sessions` v1, `aul_macos_mrt_runs` v1, `aul_macos_reboot` v1, `aul_macos_screen_capture` v1, `aul_macos_shutdown` v1, `aul_macos_sleep_wake_kernel` v1, `aul_macos_sudo_commands` v1, `aul_macos_usb_mass_storage` v1, `aul_macos_wake_reason_powerd` v1, `aul_macos_xprotect_scans` v1
- AirDrop selections by log format string from iLEAPP and DLEAPP, same tag `airdrop` as `aul_airdrop`: `aul_airdrop_discoverable_mode` v1, `aul_airdrop_everyone_expired` v1, `aul_airdrop_share_sheet_activating` v1, `aul_airdrop_share_sheet_activity` v1, `aul_airdrop_share_sheet_sharingd` v1, `aul_airdrop_sharingd_terms` v1, `aul_airdrop_sharingd_transfer` v1, `aul_airdrop_sharingd_transfer_ui` v1, `aul_airdrop_state_dump` v1, `aul_airdrop_ui_accept` v1
- iOS interaction rules from iLEAPP and Tim Korver's Thesis Friday (biometric match results, keybag transitions, passcode field, hardware buttons, raise to wake, system gestures, USB host connections, wake source, SpringBoard lock state): `aul_biometric_match` v1, `aul_unlock_keybag_transitions` v1, `aul_passcode_field` v2, `aul_hardware_buttons` v1, `aul_hardware_buttons_springboard` v1, `aul_wake_gesture` v1, `aul_lift_to_wake` v1, `aul_system_gestures` v2, `aul_system_gestures_springboard` v1, `aul_usb_host` v2, `aul_wake_source` v1, `aul_screen_lock_springboard` v1
- TCC permission requests, BatteryCenter power sources, CoreSpotlight interaction deletes, CarPlay accessory disconnects, the kernel unlock lines from `/kernel` only (same tag `unlock_sessions`), and now-playing changes from any process (same tag `media_playback`): `aul_tcc_requests` v1, `aul_battery_center` v1, `aul_app_interaction_deletes` v1, `aul_carplay_accessory_disconnect` v1, `aul_unlock_kernel_volume` v1, `aul_media_playback_any_process` v1

### Changed

- `aul_airdrop` v1 → v2 — follows iLEAPP's and DLEAPP's selections by log format string, scoped by process, subsystem and category, instead of short message substrings. Tags fewer unrelated entries; the rest of the selection is in the new AirDrop rules above.
- `aul_app_focus_lifecycle` v1 → v2 — also matches `Icon touch began`.
- `aul_app_launch` v1 → v2 — also matches `SBIconLocationDock`, `SBIconLocationRoot` and macOS `AppSandbox request successful`.
- `aul_audio_volume` v1 → v2 — also matches `VolumeDecrement`.
- `aul_biometric_sensor_events` v1 → v2 — also matches the kernel's `isFaceDetected=1`.
- `aul_device_orientation` v1 → v2 — also matches the kernel's `[TTW] Orientation changed`.
- `aul_keyboard_activity_touch` v1 → v2 — new description only; what the rule matches is unchanged. An exception: description changes normally don't change a rule's version.
- `aul_media_playback` v1 → v2 — matches now-playing changes by log format string instead of the whole `MediaRemote` category. On a real iOS 18.0.1 archive it tags 2 entries instead of 3,489, which were mostly power callbacks.
- `aul_tethering` v1 → v2 — also matches `Tethering is now disabled with`.
- `aul_touchscreen_events` v2 → v4 — also matches backboardd's `Touch entered` (v3) and SpringBoard's `send tapToWake` and `tapToWakeDidRecognize` (v4).
- `aul_unlock_sessions` v1 → v4 — v2 adds the kernel lines that mark an unlock's endpoint, SpringBoard's `Unlock attempt succeeded` and the macOS lock screen's password attempts, and moves the Touch ID match lines to `aul_biometric_match` (those entries carry `biometric_match` after a re-tag). v3 adds macOS `Unlock succeeded, with password`. v4 moves `apfs is being UN-locked`, `is now UN-locked` and `Sending notification for volume` to `aul_unlock_kernel_volume`, which only matches entries from `/kernel`; searching for these strings with the `log` command writes entries that carry them in their arguments.
- `aul_usb_power_connections` v1 → v2 — also matches the kernel's `AppleUSBCableDetect` and powerd's charging state (`handleChargingStateUpdate`, `State:Charging`, `State:Disconnected`).
- `aul_wifi_status` v1 → v2 — also matches `Auto join association succeeded`.

### Notes

- The AUL rules added or changed in Peach v0.9.2, v0.10.0 and v0.11.0 reach a pack for the first time with v5; no pack was published for those releases.
- Three rules new in this pack are already at v2, because v1 was only built into Peach v0.9.2. What v2 added: `aul_passcode_field` also matches `Suppress Scanning State`, `aul_system_gestures` also matches `SBGrabberTongue`, `aul_usb_host` also matches `connectType: 2`.
- The descriptions of the 46 Android Intrusion Log `security_event` rules were rewritten from Android's documentation. What they match and which tags they set is unchanged, so their versions stay the same.
- Rule file comments now name iLEAPP's license correctly (MIT).
- The pack contains `LICENSE` and `THIRD-PARTY-NOTICES` for the first time.

## v4 - 2026-09-20

Built from peach-forensics `1fecad9` (Peach v0.9.0), 224 rules. Requires
Peach v0.9.0 or newer.

### Added

- AUL call state transitions and the Phone app's dial-field contact search: `aul_call_status_update` v1, `aul_dialpad_entry` v1
- EVTX Remote Desktop / Terminal Services (RDP connections, session lifecycle, outbound RDP, RDP logons), user-initiated logoff, group member removals and the kernel's boot, shutdown and sleep markers: `evtx_group_membership_removed_global` v1, `evtx_group_membership_removed_local` v1, `evtx_group_membership_removed_universal` v1, `evtx_kernel_general_os_shutdown` v1, `evtx_kernel_general_os_started` v1, `evtx_kernel_power_shutdown_transition` v1, `evtx_kernel_power_sleep` v1, `evtx_logoff_user_initiated` v1, `evtx_rdp_client_connect` v1, `evtx_rdp_connection_accepted` v1, `evtx_rdp_connection_established` v1, `evtx_rdp_logon_failure` v1, `evtx_rdp_logon_success` v1, `evtx_ts_session_disconnected` v1, `evtx_ts_session_logoff` v1, `evtx_ts_session_logon` v1, `evtx_ts_session_reconnected` v1, `evtx_ts_shell_start` v1
- Apple Biome (SEGB) rules, first pack with this family: `biome_airplane_mode_off_event` v1, `biome_airplane_mode_on_event` v1, `biome_app_activity` v1, `biome_app_infocus` v1, `biome_app_installation` v1, `biome_app_intent` v1, `biome_app_intent_instagram` v1, `biome_app_intent_safari` v1, `biome_app_intent_whatsapp` v1, `biome_carplay_connected` v1, `biome_carplay_connected_event` v1, `biome_carplay_disconnected_event` v1, `biome_cellular_data_disabled_event` v1, `biome_cellular_data_enabled_event` v1, `biome_clock_alarm` v1, `biome_deleted` v1, `biome_device_keybag_locked_event` v1, `biome_device_keybag_unlocked_event` v1, `biome_device_keybaglocked` v1, `biome_device_plugged_in_event` v1, `biome_device_power_batterylevel` v1, `biome_device_power_lowpowermode` v1, `biome_device_power_pluggedin` v1, `biome_device_screen_locked_event` v1, `biome_device_screen_unlocked_event` v1, `biome_device_screenlocked` v1, `biome_device_thermals_batterytemperature` v1, `biome_device_timezone` v1, `biome_device_unplugged_event` v1, `biome_device_wireless_airplanemode` v1, `biome_device_wireless_bluetooth` v1, `biome_device_wireless_cellulardataenabled` v1, `biome_device_wireless_wifi` v1, `biome_dkevent_app_infocus` v1, `biome_dkevent_app_locationactivity` v1, `biome_dkevent_device_islockedimputed` v1, `biome_dkevent_safari_history` v1, `biome_dkevent_wifi_connection` v1, `biome_emoji_engagement` v1, `biome_keyboard_tokenfrequency` v1, `biome_location_visit` v1, `biome_low_power_mode_off_event` v1, `biome_low_power_mode_on_event` v1, `biome_messages_read` v1, `biome_notification` v1, `biome_notification_usage` v1, `biome_proactiveharvesting_mail` v1, `biome_proactiveharvesting_messages` v1, `biome_safari_navigations` v1, `biome_screentime_appusage` v1, `biome_screentime_messages_usage` v1, `biome_screentime_safari_usage` v1, `biome_siri_remembers_audiohistory` v1, `biome_siri_remembers_callhistory` v1, `biome_siri_remembers_messagehistory` v1, `biome_wallet_transaction` v1, `biome_wifi_connected_event` v1, `biome_wifi_disconnected_event` v1

### Changed

- `aul_carplay_connection` v1 → v2 — also matches airplayd's `Found USB DirectLink`, the marker for a wired CarPlay session.
- `aul_dialed_number_recovery` v1 → v2 — scoped to the `call.provider` category, because the bare `kPhoneNumber` match also tagged an emergency-contact notification. Also tags the hang-up block (`kActionType`).
- `aul_navigation` v1 → v2 — matches the `com.apple.Navigation` subsystem instead of fifteen English spoken-guidance phrases, which matched nothing on real data. The tag is renamed from `navigation` to `maps_navigation_activity`.
- `aul_touchscreen_events` v1 → v2 — matches `contact 0` to `contact 9 presence:` instead of the bare fragment ` presence:`, which also tagged unrelated CommCenter modem lines.

## v3 - 2026-09-02

Built from peach-forensics `73680b2` (Peach v0.5.0), 146 rules. Requires
Peach v0.5.0 or newer.

### Added

- Android Intrusion Log rules, first pack with this family: `intrusion_log_adb_shell_cmd` v1, `intrusion_log_adb_shell_interactive` v1, `intrusion_log_adb_sync_recv_file` v1, `intrusion_log_adb_sync_send_file` v1, `intrusion_log_app_process_start` v1, `intrusion_log_backup_service_toggled` v1, `intrusion_log_bluetooth_connection` v1, `intrusion_log_bluetooth_disconnection` v1, `intrusion_log_camera_policy_set` v1, `intrusion_log_cert_authority_installed` v1, `intrusion_log_cert_authority_removed` v1, `intrusion_log_cert_validation_failure` v1, `intrusion_log_connect_event` v1, `intrusion_log_crypto_self_test_completed` v1, `intrusion_log_dns_event` v1, `intrusion_log_key_destruction` v1, `intrusion_log_key_generated` v1, `intrusion_log_key_import` v1, `intrusion_log_key_integrity_violation` v1, `intrusion_log_keyguard_disabled_features_set` v1, `intrusion_log_keyguard_dismiss_auth_attempt` v1, `intrusion_log_keyguard_dismissed` v1, `intrusion_log_keyguard_secured` v1, `intrusion_log_log_buffer_size_critical` v1, `intrusion_log_logging_started` v1, `intrusion_log_logging_stopped` v1, `intrusion_log_max_password_attempts_set` v1, `intrusion_log_max_screen_lock_timeout_set` v1, `intrusion_log_media_mount` v1, `intrusion_log_media_unmount` v1, `intrusion_log_nfc_disabled` v1, `intrusion_log_nfc_enabled` v1, `intrusion_log_os_shutdown` v1, `intrusion_log_os_startup` v1, `intrusion_log_package_installed` v1, `intrusion_log_package_uninstalled` v1, `intrusion_log_package_updated` v1, `intrusion_log_password_changed` v1, `intrusion_log_password_complexity_required` v1, `intrusion_log_password_complexity_set` v1, `intrusion_log_password_expiration_set` v1, `intrusion_log_password_history_length_set` v1, `intrusion_log_remote_lock` v1, `intrusion_log_user_restriction_added` v1, `intrusion_log_user_restriction_removed` v1, `intrusion_log_wifi_connection` v1, `intrusion_log_wifi_disconnection` v1, `intrusion_log_wipe_failure` v1

## v2 - 2026-09-02

Built from peach-forensics `cb8e308`, 98 rules. Requires Peach v0.4.1 or
newer.

### Added

- EVTX system time changes, Kerberos replay, object access, network share connections, service start type changes and PowerShell Module Logging: `evtx_kerberos_replay_attack` v1, `evtx_network_share_accessed` v1, `evtx_object_access_attempt` v1, `evtx_powershell_module_logging` v1, `evtx_service_start_type_changed` v1, `evtx_system_time_changed` v1
- journald login sessions via systemd-logind and a generic PAM authentication failure: `journald_logind_session_closed` v1, `journald_logind_session_opened` v1, `journald_pam_auth_failure_generic` v1

## v1 - 2026-08-31

Built from peach-forensics `f1884d8`, 89 rules. First rule pack. Requires
Peach v0.4.0 or newer.

### Added

- AUL pattern-of-life rules: `aul_airdrop` v1, `aul_airplane_mode` v1, `aul_app_focus_lifecycle` v1, `aul_app_launch` v1, `aul_audio_routes` v1, `aul_audio_volume` v1, `aul_battery_state` v1, `aul_biometric_sensor_events` v1, `aul_bluetooth_pairing` v1, `aul_bluetooth_status` v1, `aul_call_events` v1, `aul_camera_capture` v1, `aul_carplay_connection` v1, `aul_device_orientation` v1, `aul_dialed_number_recovery` v1, `aul_dictation` v1, `aul_driving_state` v1, `aul_emergency_sos` v1, `aul_flashlight` v1, `aul_interface_navigation` v1, `aul_keyboard_activity` v1, `aul_keyboard_activity_signposts` v1, `aul_keyboard_activity_touch` v1, `aul_media_playback` v1, `aul_motion_state` v1, `aul_navigation` v1, `aul_notification_interactions` v1, `aul_pocket_state` v1, `aul_power_events` v1, `aul_screen_lock_state` v1, `aul_sim_cellular_state` v1, `aul_sysdiagnose_generation` v1, `aul_tethering` v1, `aul_time_change` v1, `aul_touchscreen_events` v1, `aul_unlock_sessions` v1, `aul_usb_power_connections` v1, `aul_watch_crown_button` v1, `aul_wifi_status` v1
- EVTX Security auditing and system rules: `evtx_account_created` v1, `evtx_account_deleted` v1, `evtx_account_disabled` v1, `evtx_account_enabled` v1, `evtx_account_lockout` v1, `evtx_account_modified` v1, `evtx_account_unlocked` v1, `evtx_audit_log_cleared` v1, `evtx_auth_failure` v1, `evtx_credential_validation` v1, `evtx_explicit_credentials` v1, `evtx_group_membership_change_global` v1, `evtx_group_membership_change_local` v1, `evtx_group_membership_change_universal` v1, `evtx_kerberos_service_ticket_requested` v1, `evtx_kerberos_tgt_requested` v1, `evtx_kernel_power_unexpected_reboot` v1, `evtx_logoff` v1, `evtx_logon_success` v1, `evtx_network_share_access_check` v1, `evtx_password_change_self` v1, `evtx_password_reset_attempt` v1, `evtx_powershell_script_block` v1, `evtx_privileged_logon` v1, `evtx_process_creation` v1, `evtx_process_exited` v1, `evtx_scheduled_task_created` v1, `evtx_scheduled_task_deleted` v1, `evtx_service_install` v1, `evtx_service_install_system_log` v1, `evtx_session_disconnected` v1, `evtx_session_reconnected` v1, `evtx_system_boot` v1, `evtx_system_shutdown_requested` v1, `evtx_unexpected_shutdown_detected` v1
- journald login, account and privilege rules: `journald_account_created` v1, `journald_account_deleted` v1, `journald_account_lock_state_changed` v1, `journald_account_modified` v1, `journald_cron_command_cronie` v1, `journald_cron_command_debian` v1, `journald_group_membership_change` v1, `journald_kernel_boot` v1, `journald_password_changed` v1, `journald_ssh_logoff` v1, `journald_ssh_logon_failure` v1, `journald_ssh_logon_success` v1, `journald_su_session` v1, `journald_sudo_command` v1, `journald_sudo_denied` v1
