# NetGuard 1.5.0

**An educational TCP port scanner with a command-line interface and a desktop GUI.**

NetGuard helps explore TCP connections, DNS resolution, concurrent scanning, and modular Python architecture. Use it only on systems you own or have explicit permission to test.

## Try the report viewer

Run the desktop app and choose **Open JSON**. Select [docs/sample-report.json](docs/sample-report.json) to view four fictional results offline. Choose **HTML** and click **Save** for a printable report, or choose **CSV** for a spreadsheet. JSON keeps the original values and can be reopened in NetGuard.

## Features

- **TCP port scanning**. Scan an inclusive port range on a host.
- **DNS resolution**. Resolve a hostname once per scan and check each unique IPv4 and IPv6 address returned.
- **Concurrent scanning**. Configure the number of workers in the GUI.
- **Scan results**. Distinguish open, closed, filtered, and error states and show the resolved host and response time for each result.
- **SSH identification**. SSH banner identification is attempted on TCP port 22. SSH on other ports is reported as open without service identification.
- **Desktop GUI**. Configure the target, port range, timeout, and workers. View live progress and results. Cancel a scan while retaining completed results.
- **CLI**. Run scans from a terminal.
- **Automated tests**. Validate scanner, DNS resolver, CLI, GUI input parsing, and cancellation/progress behavior.

## Requirements

- Python 3.10 or newer
- `customtkinter` for the desktop GUI

The scanner and CLI use the Python standard library. On Windows, install the GUI dependency with:

```powershell
py -m pip install -r requirements.txt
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
py -m netguard 127.0.0.1 --ports 1-1024 --timeout 2
```

Use `--ports` to set the inclusive range and `--timeout` to set the connection timeout in seconds. Run `py -m netguard --help` for CLI options.

Export the complete scan result set with `--output`:

```powershell
py -m netguard 127.0.0.1 --ports 1-1024 --output scan-results.json
py -m netguard 127.0.0.1 --ports 1-1024 --output scan-results.csv
py -m netguard 127.0.0.1 --ports 1-1024 --output scan-results.html
```

The CLI uses the file extension unless you specify `--format`. Unrecognized extensions default to JSON. Check your installation with `py -m netguard --version`.

## Run Tests

From the project directory:

```powershell
py -m unittest discover -s tests -v
```

Check for whitespace errors in the current Git changes:

```powershell
git diff --check
```

## Documentation

See the [user guide](docs/USER_GUIDE.md) for report formats and the [architecture notes](docs/ARCHITECTURE.md) for module responsibilities.

Use NetGuard only on systems you own or have permission to test. Reports may contain private addresses and service information. Review the file before sharing it.

## Author

**LiboDar**

GitHub: [@Liubomyr2006](https://github.com/Liubomyr2006)
