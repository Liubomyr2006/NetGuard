# NetGuard

**NetGuard 1.0 — TCP Port Scanner for Windows**

NetGuard is an educational network diagnostic tool for checking TCP ports on a single authorized host. It provides a graphical interface for interactive scans and a command-line interface for terminal use.

> **Authorization required:** Scan only systems you own or have explicit permission to test.

## Features

- Scan a selected TCP port range on a hostname or IP address.
- View a result for each scanned port.
- Run checks concurrently.
- Identify SSH by reading the server identification string on TCP port 22. NetGuard does not attempt authentication.
- Use the GUI in Ukrainian, English, German, or Russian.
- Build a standalone Windows executable.

## How scan results work

| State | Meaning |
| --- | --- |
| `OPEN` | A TCP connection was established. |
| `CLOSED` | The connection was refused by the remote host. |
| `FILTERED` | No response arrived before the timeout. Filtering is one possible cause; this result alone does not prove a firewall is present. |
| `ERROR` | Another socket or operating-system error occurred. |

Response time measures the TCP connection attempt. SSH identification is checked separately after a connection to port 22 is established.

## Requirements

- Python 3.10 or later
- Windows to run the provided PowerShell build script

The GUI requires `customtkinter`, which is installed from the project's requirements file.

## Installation

Open PowerShell in the project directory and install the application dependencies:

```powershell
py -m pip install -r requirements.txt
```

## Run the GUI

```powershell
py run_gui.py
```

Enter one hostname or IP address, set the port range and scan options, then confirm that you are authorized to scan the target. The GUI displays results and counts by state when the scan completes.

The GUI accepts one target at a time; it does not accept a target list or CIDR subnet.

## Run the CLI

Scan ports 1 through 1024 on the local computer:

```powershell
py -m netguard.cli 127.0.0.1 --ports 1-1024
```

Set a custom connection timeout in seconds:

```powershell
py -m netguard.cli 127.0.0.1 --ports 1-1024 --timeout 2.0
```

### CLI arguments

| Argument | Required | Description |
| --- | --- | --- |
| `target` | Yes | One hostname or IP address. |
| `--ports START-END` | Yes | Inclusive TCP port range, from 1 to 65535. |
| `--timeout SECONDS` | No | Positive connection timeout; defaults to `1.0` second. |

The CLI prints each port's state and a summary of open ports.

## Project structure

```text
NetGuard/
├── netguard/
│   ├── models/
│   │   └── scan_result.py
│   ├── scanner/
│   │   └── port_scanner.py
│   ├── cli.py
│   └── gui.py
├── tests/
├── build_windows.ps1
├── requirements.txt
├── requirements-build.txt
└── run_gui.py
```

- `netguard/scanner/port_scanner.py` contains the TCP connection and concurrent scanning logic.
- `netguard/models/scan_result.py` defines scan states and the result model.
- `netguard/cli.py` implements the command-line interface.
- `netguard/gui.py` implements the localized graphical interface.
- `run_gui.py` is the GUI entry point.

## Run tests

```powershell
py -m unittest discover -s tests -v
```

## Build the Windows executable

Install the build dependencies:

```powershell
py -m pip install -r requirements-build.txt
```

Then run the build script:

```powershell
.\build_windows.ps1
```

The executable is created at:

```text
dist\NetGuard.exe
```

The build script creates an unsigned executable. Windows may show a security warning for unsigned applications.

## Troubleshooting

### Relative import error when starting the GUI

Do not launch `netguard/gui.py` directly. Start the GUI from the project root instead:

```powershell
py run_gui.py
```

### `customtkinter` is missing

Install the application dependencies:

```powershell
py -m pip install -r requirements.txt
```

### Many ports show as `FILTERED`

A timeout means no response arrived within the configured interval. Try a shorter port range and a suitable timeout against a host you are authorized to test.

## Scope and limitations

NetGuard performs TCP connection checks only. It does not scan UDP ports, guarantee service identification, or attempt authentication. SSH identification is limited to TCP port 22. Results depend on the target's availability, network path, and timeout settings.