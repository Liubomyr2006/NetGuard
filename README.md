# NetGuard 1.1

**An educational TCP port scanner with a command-line interface and a desktop GUI.**

NetGuard helps explore TCP connections, DNS resolution, concurrent scanning, and modular Python architecture. Use it only on systems you own or have explicit permission to test.

## Features

- **TCP port scanning** — scan an inclusive port range on a host.
- **DNS resolution** — resolve a hostname once per scan and check each unique IPv4 and IPv6 address returned.
- **Concurrent scanning** — configure the number of workers in the GUI.
- **Scan results** — distinguish open, closed, filtered, and error states; show the resolved host and response time for each result.
- **SSH identification** — SSH banner identification is attempted on TCP port 22; SSH on other ports is reported as open without service identification.
- **Desktop GUI** — configure the target, port range, timeout, and workers; view live progress and results; cancel a scan while retaining completed results.
- **CLI** — run scans from a terminal.
- **Automated tests** — validate scanner, DNS resolver, CLI, GUI input parsing, and cancellation/progress behavior.

## Requirements

- Python 3.10 or newer
- `customtkinter` for the desktop GUI

The scanner and CLI use the Python standard library. On Windows, install the GUI dependency with:

```powershell
py -m pip install customtkinter
```

## Run NetGuard

### Desktop GUI

From the project directory:

```powershell
py run_gui.py
```

Enter one IP address or hostname, choose an inclusive port range, timeout, and worker count, then confirm that you are authorized to scan the target. For a hostname, results are shown for every unique address returned by DNS.

### Command line

```powershell
py -m netguard example.com --ports 1-1024 --timeout 2
```

Use `--ports` to set the inclusive range and `--timeout` to set the connection timeout in seconds. Run `py -m netguard --help` for CLI options.

Export the complete scan result set with `--output`:

```powershell
py -m netguard example.com --ports 1-1024 --output scan-results.json
py -m netguard example.com --ports 1-1024 --output scan-results.csv --format csv
```

## Run Tests

From the project directory:

```powershell
py -m unittest discover -s tests -v
```

Check for whitespace errors in the current Git changes:

```powershell
git diff --check
```

## Project Structure

```text
NetGuard/
├── docs/
│   ├── ARCHITECTURE.md
│   └── USER_GUIDE.md
├── netguard/
│   ├── models/
│   │   ├── __init__.py
│   │   └── scan_result.py
│   ├── scanner/
│   │   ├── host_resolver.py
│   │   └── port_scanner.py
│   ├── __main__.py
│   ├── cli.py
│   └── gui.py
├── tests/
│   ├── test_cli.py
│   ├── test_gui.py
│   └── test_port_scanner.py
├── .gitignore
├── build_windows.ps1
├── README.md
├── requirements-build.txt
├── requirements.txt
└── run_gui.py
```

## Architecture

- **Models** — `ScanResult` stores the outcome of a port check; `ScanState` represents its state.
- **Host resolver** — resolves a hostname to unique IP addresses for the CLI and GUI.
- **Scanner** — validates scan options, checks TCP ports concurrently, and reports results and progress.
- **CLI and GUI** — provide terminal and desktop interfaces to the scanner.
- **Tests** — cover input validation, DNS resolution, scanner outcomes, SSH banner detection, and scan progress/cancellation.

For more details, see the [Architecture](docs/ARCHITECTURE.md) and the [User Guide](docs/USER_GUIDE.md).

## Security and Ethical Use

NetGuard is intended for education and authorized security testing. Only scan systems and networks that you own or have explicit permission to test. Unauthorized scanning may violate laws or organizational policies.

## Project Status

**Version 1.1 - Active Development**

SSH banner identification is attempted on TCP port 22; SSH on other ports is reported as open without service identification.

## Author

**LiboDar**

GitHub: [@Liubomyr2006](https://github.com/Liubomyr2006)