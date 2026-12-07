# NetGuard 1.1 User Guide

NetGuard is an educational TCP port scanner with a desktop GUI and a command-line interface. Use it only on systems you own or have explicit permission to test.

## Installation

NetGuard requires Python 3.10 or newer. The scanner and CLI use the Python standard library. The desktop GUI also requires `customtkinter`.

On Windows, install the GUI dependency from the project directory:

```powershell
py -m pip install customtkinter
```

## Desktop GUI

Start the GUI from the project directory:

```powershell
py run_gui.py
```

Enter a single IP address or hostname. Choose the first and last ports, timeout in seconds, and worker count, then select **Start scan**. Confirm that you are authorized to scan the target when prompted.

The port range is inclusive. For example, ports `1–1024` means 1,024 ports per resolved IP address.

### DNS and result counts

When the target is a hostname, NetGuard resolves it to unique IPv4 and IPv6 addresses and scans each returned address. The **Scanned** count is the number of address-and-port checks, not just the number of ports.

For example, if DNS returns two unique addresses and the selected range is `1–1024`, the total is:

```text
2 addresses × 1,024 ports = 2,048 checks
```

The **Host** column shows the IP address associated with each result.

### Results and status

SSH banner identification is attempted only on TCP port 22. SSH services running on other ports are reported as open, but are not identified as SSH.

- **Open** — a TCP connection was established.
- **Closed** — the connection was refused.
- **Filtered** — the connection timed out.
- **Error** — another connection or scanning error occurred.

The summary cards show how many checks have completed and how many results fall into each state. The progress bar updates as results arrive.

### Cancelling a scan

Select **Cancel** to stop scheduling further checks. Connections already in progress may take up to the configured timeout to finish. Results received before cancellation are kept in the table.

## Command-Line Interface

Run a scan with a target, an inclusive port range, and an optional timeout:

```powershell
py -m netguard authorized-host.example --ports 1-1024 --timeout 2
```

Replace `authorized-host.example` with a host you are permitted to scan. The CLI resolves hostnames to unique IP addresses, scans the requested range on each address, and reports the open ports.

Display the available CLI options with:

```powershell
py -m netguard --help
```

### Exporting results

Add `--output` to write every address-and-port result to a file. JSON is the default format:

```powershell
py -m netguard authorized-host.example --ports 1-1024 --output scan-results.json
```

To export CSV instead:

```powershell
py -m netguard authorized-host.example --ports 1-1024 --output scan-results.csv --format csv
```

## Project Structure

The repository is organized into the following directories and files:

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

## Troubleshooting

- **The target cannot be resolved:** check the hostname or IP address and verify your DNS or network connection.
- **The port range is rejected:** use integers from 1 to 65535, with the first port less than or equal to the last.
- **The timeout or worker count is rejected:** use a positive timeout and, in the GUI, a worker count from 1 to 200.
- **Many ports show as filtered:** timeouts can occur when a host or network does not respond within the configured timeout. Try a longer timeout only when appropriate and authorized.
- **The GUI does not start:** confirm that `customtkinter` is installed in the Python environment used to launch `run_gui.py`.

## Running Tests

From the project directory, run:

```powershell
py -m unittest discover -s tests -v
```

## Security and Ethical Use

Only scan systems and networks that you own or have explicit permission to test. Unauthorized scanning may violate laws or organizational policies.