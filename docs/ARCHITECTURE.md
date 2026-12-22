# NetGuard Architecture

NetGuard is an educational TCP port scanner with a CLI and desktop GUI. It requires Python 3.10 or newer. The GUI uses `customtkinter`.

## Modules

- `netguard.models.scan_result` defines the shared scan-result model and scan states.
- `netguard.scanner.host_resolver` resolves a hostname to unique IP addresses.
- `netguard.scanner.port_scanner` validates scan options, checks TCP ports concurrently, and reports results. SSH banner identification is attempted only on TCP port 22.
- `netguard.cli` provides the command-line interface.
- `netguard.gui` provides the desktop interface, progress reporting, and cancellation.

## Scan flow

The CLI and GUI resolve the target to IP addresses, then scan the selected inclusive port range on each address. The scanner returns results with a state, response time, and optional service or error details. The GUI displays results as they arrive and stops scheduling new checks after cancellation; active connections may finish or time out.

## Reports

Both interfaces use `netguard.reports.export_results`. Each writer creates a temporary file in the destination directory and replaces the destination after closing the new file. JSON and CSV keep the existing field order. HTML escapes text and embeds the styles in the document.

The GUI reads JSON in a worker thread. `load_results` validates the complete array and returns `ScanResult` objects. The Tk event loop replaces the current table only after validation, adding up to 200 rows per callback. File operations never call the resolver or scanner.

## Tests

Tests in `tests/` cover input validation, DNS resolution, scanner results, SSH identification, and progress and cancellation behavior. Report tests cover import errors, round trips, export failures, format selection and desktop actions with mocked widgets.
