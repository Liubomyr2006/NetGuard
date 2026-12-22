# NetGuard 2.0 user guide

## Overview and network

The overview shows the latest two transfer rates, TCP and UDP socket counts and up to 60 samples. Pick an interface above the chart to reset the graph for that adapter. The aggregate includes loopback and virtual adapters. A packet passing through multiple adapters may be counted more than once. The first interval establishes a baseline.

The network page lists cumulative bytes, current rates, local and remote addresses, socket states, process names and process IDs. Choose TCP, UDP or LISTEN to narrow the socket table. UDP rows show bound sockets. A question mark means the process could not be identified. Some operating systems omit rows for other users. Hover over truncated values to see their full text.

## Security audit

A full check runs at startup and when you select **Check now**. Select a row to see the details and recommendation. NetGuard reads settings without requesting elevation or changing the system.

- **Firewall.** Windows reports the enabled state of each available profile. Linux coverage depends on the local firewall tool. A running service does not establish that its rules meet your needs.
- **Antivirus.** Windows checks Defender and lists registered product names when available. Third-party registration alone cannot confirm active protection. Linux checks the ClamAV daemon on supported systems.
- **Updates.** A zero count means the local cache lists no pending updates. Refresh the OS updater for a current result.
- **Startup.** Review app names and entries marked as running from temporary or download directories. A location flag alone does not establish that an app is unsafe.
- **TCP listeners.** Review the local endpoints and owning processes visible to your account.

## History and events

Full audits, desktop scans and imported scan JSON files are saved in SQLite. A cancelled scan may contain only some results. Select one report to view or export. Hold Ctrl and select two reports of the same type to compare them. The older record appears first. Scan comparison ignores response-time changes and matches rows by address and port. Audit comparison matches checks by name.

Every minute while open, NetGuard checks local service registrations, startup apps, firewall and antivirus settings. The initial observation is a baseline. Later changes are logged. A firewall profile switching off or a newly observed service can trigger a system tray message. The OS may suppress notifications. The app does not run as a background service after you close it.

The event page displays the newest 500 entries. Settings control retention for reports and events, from 1 to 3650 days. Old entries are removed at launch, hourly and when you apply settings. The last known state is kept separately for change detection. Clearing the scanner table leaves saved reports intact.

## Local files and privacy

Windows stores data under `%LOCALAPPDATA%\NetGuard`. Linux uses `$XDG_DATA_HOME/netguard` or `~/.local/share/netguard`. The settings page shows the exact directory.

- `settings.toml` stores the theme, language, refresh interval, retention and notification preference.
- `history.sqlite3` holds reports, events and last known observations.
- `netguard.log` rotates at 1 MB with two backups.

These files are local and unencrypted. Reports can include addresses, process names, services and device names. Review exports before sharing them. Close the app before copying or removing its data directory.

## Scanner and reports

Enter one authorized host, an inclusive port range, timeout and worker count. Confirm permission to start. Cancel stops further scheduling. Existing connections may finish first. The desktop can reopen NetGuard 1.1 and 1.5 scan JSON files. Audit exports have a different schema and are viewed in History. PDF and HTML are intended for reading. CSV prefixes possible spreadsheet formulas with an apostrophe.

The CLI supports `--output` and `--format` with json, csv, html or pdf. It does not write desktop history.
