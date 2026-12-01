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

## Tests

Tests in `tests/` cover input validation, DNS resolution, scanner results, SSH identification, and progress and cancellation behavior.