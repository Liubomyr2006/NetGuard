# NetGuard 1.5.0 User Guide

NetGuard is an educational TCP port scanner with a desktop GUI and a command-line interface. Use it only on systems you own or have explicit permission to test.

## Installation

NetGuard requires Python 3.10 or newer. The scanner and CLI use the Python standard library. The desktop GUI also requires `customtkinter`.

On Windows, install the GUI dependency from the project directory:

```powershell
py -m pip install -r requirements.txt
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

- **Open**. A TCP connection was established.
- **Closed**. The connection was refused.
- **Filtered**. The connection timed out.
- **Error**. Another connection or scanning error occurred.

The summary cards show how many checks have completed and how many results fall into each state. The progress bar updates as results arrive.

### Cancelling a scan

Select **Cancel** to stop scheduling further checks. Connections already in progress may take up to the configured timeout to finish. Results received before cancellation are kept in the table.

### Saving and reopening reports

Once a scan finishes or stops, choose a format above the table and select **Save**. Cancelled runs include only the rows already received. The files contain results only, so they cannot show how many checks were originally planned.

| Format | Use | Reopen in NetGuard |
| --- | --- | --- |
| JSON | Keep all six fields and their original values | Yes |
| CSV | Import into a spreadsheet as UTF-8 | No |
| HTML | Open in a browser and print or save as PDF | No |

Select **Open JSON** to read an existing report, including JSON saved by version 1.1. Try `docs/sample-report.json` for a fictional example. Opening a report makes no connections and leaves scan settings unchanged. A valid file replaces the table, so save any results you want to keep first. An invalid file leaves the previous table intact.

HTML reports show the export time in UTC and count each recorded row. CSV prefixes text beginning with a formula character with an apostrophe. Use JSON for lossless storage.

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

Use `--output` with a filename ending in `.json`, `.csv` or `.html`. For example, append `--output results.html` to the command above to save a single HTML file. The optional `--format json`, `--format csv` or `--format html` overrides the extension. Without a recognized extension, the default is JSON.

Use `py -m netguard --version` to check the installed version.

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
