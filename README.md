# NetGuard

NetGuard is an educational TCP port scanner built with Python's standard library. It can scan a port range concurrently, validate inputs, and return structured results for each port.

Use it only on systems you own or have explicit permission to test.

## Features

- Scan a hostname or IP address over a specified TCP port range.
- Resolve hostnames and scan their unique addresses.
- Scan ports concurrently.
- Set a connection timeout.
- Represent results with `ScanResult` and `ScanState`.
- Distinguish open, closed, timed-out, and error results.
- Run from the command line or use the scanner from Python.
- Test the scanner and CLI with `unittest`.

> NetGuard currently checks TCP connectivity. Service identification, UDP scanning, and network discovery are not implemented.

## Requirements

- Python 3.10 or later
- No third-party packages are required

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/Liubomyr2006/NetGuard.git
cd NetGuard
```

Create and activate a virtual environment on Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

## Usage

Run NetGuard as a Python module:

```powershell
py -m netguard 127.0.0.1 --ports 1-1024
```

Specify a connection timeout in seconds with `--timeout`:

```powershell
py -m netguard example.com --ports 80-443 --timeout 0.5
```

`--ports` is required. The range must be between `1` and `65535`, with the start port less than or equal to the end port. The default timeout is `1.0` second.

Example output:

```text
target: 127.0.0.1
ports: 1-1024
open ports: 22,80,443
```

If no ports respond as open, NetGuard prints:

```text
NO OPEN ports found
```

The command-line interface reports open ports. The Python API provides the full result state for each scanned port.

## Python API

```python
from netguard.models import ScanState
from netguard.scanner.port_scanner import scan_ports

results = scan_ports(
    host="127.0.0.1",
    start_port=80,
    end_port=443,
    timeout=1.0,
)

for result in results:
    print(result.port, result.state.value, result.error)
```

`scan_ports` returns a list of `ScanResult` objects sorted by port. Each result includes the host, port, state, response time, and an optional error message.

Possible states:

| State | Meaning |
| --- | --- |
| `OPEN` | A TCP connection was established. |
| `CLOSED` | The connection was refused. |
| `FILTERED` | The connection attempt timed out. |
| `ERROR` | Another socket or operating-system error occurred. |

The scanner uses up to 100 worker threads by default. The Python API accepts a `max_workers` value from 1 to 200.

## Running tests

Run the test suite from the repository root:

```powershell
py -m unittest discover -s tests -v
```

The tests cover scanner behavior, input validation, and CLI behavior. Network-dependent scanner tests use a local test socket; other connection outcomes are mocked.

## Project structure

```text
NetGuard/
├── netguard/
│   ├── __main__.py
│   ├── cli.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── scan_result.py
│   └── scanner/
│       └── port_scanner.py
├── tests/
│   ├── test_cli.py
│   └── test_port_scanner.py
├── main.py                 # Legacy backup; use `py -m netguard`
└── README.md
```

## Roadmap

- [x] TCP port scanning
- [x] Concurrent scanning
- [x] Structured scan results and scan states
- [x] CLI with target, port range, and timeout arguments
- [x] Scanner and CLI tests
- [ ] Improve error messages and logging
- [ ] Export results as JSON
- [ ] Add service identification
- [ ] Explore network discovery

## Ethical use

Only scan devices and networks that you own or have explicit authorization to test. Unauthorized scanning may violate laws, policies, or terms of service.

## Author

**LiboDar** — [@Liubomyr2006](https://github.com/Liubomyr2006)