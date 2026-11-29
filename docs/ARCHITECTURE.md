# NetGuard Architecture

## Purpose

NetGuard is an educational TCP port scanner for checking one authorized host. It includes a command-line interface (CLI), a graphical user interface (GUI), a shared scanning module, and a result model.

## Project structure

- `netguard\models\scan_result.py` — port states (`OPEN`, `CLOSED`, `FILTERED`, `ERROR`) and the `ScanResult` model.
- `netguard\scanner\port_scanner.py` — TCP port checks, input validation, concurrent scanning, and SSH identification.
- `netguard\cli.py` — CLI arguments, target DNS resolution, and result output.
- `netguard\gui.py` — CustomTkinter interface, localization, and scan controls.
- `run_gui.py` — GUI entry point.
- `tests\` — unit tests for the CLI, GUI input validation, and scanner.

## Data flow

### CLI

1. The CLI validates the port range and timeout.
2. The target hostname is resolved to IP addresses by `resolve_addresses`.
3. The shared `scan_ports` function runs for each address.
4. Results are printed for every port, with a summary of open ports.

### GUI

1. `run_gui.py` calls `netguard.gui.main()`.
2. The window validates the target and scan settings, then asks the user to confirm authorization.
3. Scanning runs in a background thread so the interface remains responsive.
4. Results are passed to the main thread through a queue and added to the table in batches.
5. When scanning finishes, the GUI displays a count for each port state.

## Scanner and results

`scan_ports` checks every port in the inclusive range using a thread pool. Results are returned sorted by port number.

- `OPEN` — a TCP connection was established.
- `CLOSED` — the connection was refused.
- `FILTERED` — no response arrived before the timeout.
- `ERROR` — another socket or operating-system error occurred.

`ScanResult` contains the host, port number, state, response time, and optional error and service fields. For TCP port 22, the scanner can read the server's SSH identification string. It does not attempt authentication.

## Tests and build

Run the tests:

```powershell
py -m unittest discover -s tests -v
```

Install build dependencies and create the Windows executable:

```powershell
py -m pip install -r requirements-build.txt
.\build_windows.ps1
```

The build output is created at `dist\NetGuard.exe`.