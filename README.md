<div align="center">

# 🛡️ NETGUARD

### Network Monitoring & Local Security Auditing

A cross-platform desktop application for network visibility, TCP port scanning, system security checks and historical analysis.

<br>

[![Version](https://img.shields.io/badge/version-2.0.0-00C896?style=for-the-badge)](https://github.com/Liubomyr2006/NetGuard/tree/release/2.0.0)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Qt](https://img.shields.io/badge/PySide6-Qt6-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://www.qt.io/qt-for-python)
[![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

![Windows](https://img.shields.io/badge/Windows-Supported-0078D4?style=flat-square)
![Linux](https://img.shields.io/badge/Linux-Supported-FCC624?style=flat-square&logo=linux&logoColor=black)
![Tests](https://img.shields.io/badge/Tests-87%20Passed-2EA44F?style=flat-square)
![Languages](https://img.shields.io/badge/Languages-4-8957E5?style=flat-square)
[![CI](https://github.com/Liubomyr2006/NetGuard/actions/workflows/netguard.yml/badge.svg?branch=release%2F2.0.0)](https://github.com/Liubomyr2006/NetGuard/actions/workflows/netguard.yml)

<br>

[**Download**](#-download) ·
[**Features**](#-features) ·
[**Installation**](#-installation) ·
[**Documentation**](#-documentation) ·
[**Roadmap**](#-roadmap)

</div>

---

## Overview

NetGuard is an open-source network monitoring and security auditing application built with Python and PySide6.

It started as a command-line TCP port scanner and has grown into a desktop application that brings network activity, local security configuration, system events and historical reports together.

NetGuard allows you to inspect network connections, identify processes using network resources, review security settings and track changes over time.

All application data is stored locally. No account, external database or cloud infrastructure is required.

## 📦 Download

### NetGuard 2.0.0

| Package | Platform | Description |
| :--- | :---: | :--- |
| **NetGuard Setup** | Windows x64 | Standard desktop installer |
| **NetGuard Portable** | Windows x64 | Standalone application without installation |
| **Source Code** | Windows / Linux | Run directly from Python |

<div align="center">

[![Download Windows](https://img.shields.io/badge/Download-Windows%20x64-0078D4?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Liubomyr2006/NetGuard/actions/runs/51169070594/artifacts/17592144486)
[![Source Code](https://img.shields.io/badge/Download-Source%20Code-24292F?style=for-the-badge&logo=github&logoColor=white)](https://github.com/Liubomyr2006/NetGuard/archive/refs/heads/release/2.0.0.zip)

</div>

> [!NOTE]
> Version 2.0.0 is available through the `release/2.0.0` branch. Windows binaries are distributed through GitHub Actions artifacts, which may require authentication and have a limited retention period.

---

## ⚡ Features

### Dashboard

Monitor network activity from a single desktop interface.

- Real-time download and upload speeds
- Live network traffic graphs
- TCP and UDP socket counters
- Network interface selection
- Recent system events
- Configurable refresh intervals
- Responsive desktop layout

### Network Monitor

Inspect network activity and the processes responsible for it.

| Capability | Description |
| :--- | :--- |
| TCP Connections | View active connections and their states |
| UDP Sockets | Inspect locally bound UDP sockets |
| Process Identification | Display process names and process IDs |
| Interface Statistics | Monitor received and transmitted bytes |
| Traffic Monitoring | Calculate transfer rates for each interface |
| Protocol Filtering | Filter TCP, UDP and listening sockets |
| IPv4 / IPv6 | Display both address families |

### TCP Port Scanner

Run authorized TCP connectivity checks through the desktop application or command line.

- Concurrent TCP connection checks
- Configurable port ranges
- IPv4 and IPv6 support
- DNS hostname resolution
- Configurable connection timeouts
- Adjustable worker count in the desktop interface
- Response time measurement
- SSH identification on TCP port 22
- Live progress tracking
- Scan cancellation
- Structured scan results

#### Port States

| State | Meaning |
| :---: | :--- |
| 🟢 `OPEN` | A TCP connection was established |
| 🔴 `CLOSED` | The connection was refused |
| 🟡 `FILTERED` | The connection attempt timed out |
| ⚪ `ERROR` | Another connection or system error occurred |

A timeout alone cannot determine whether a firewall is responsible.

### Local Security Audit

Review security settings on the current computer without modifying the operating system.

- Windows Firewall profile status
- Microsoft Defender real-time protection
- Registered antivirus product information
- Local TCP listening ports
- Startup application inspection
- Cached operating system update information
- Security configuration recommendations
- Detection of configuration changes

NetGuard performs these checks using the current user's permissions. Unavailable information is reported separately.

### History & Reports

Keep a local record of completed checks and compare results over time.

- SQLite database
- Scan and audit history
- Historical report comparison
- Security configuration change tracking
- Automatic history retention
- Offline JSON report viewing
- Partial results from cancelled scans

#### Supported Export Formats

| Format | Purpose | Import Support |
| :---: | :--- | :---: |
| `JSON` | Structured data and automation | ✅ Scan reports |
| `CSV` | Spreadsheet analysis | ❌ |
| `HTML` | Standalone browser reports | ❌ |
| `PDF` | Printable documentation | ❌ |

### Event Monitoring

NetGuard periodically reviews local system state while the application is running.

- Firewall configuration changes
- Antivirus status changes
- Newly registered system services
- Startup application changes
- Local event history
- Desktop notifications for selected events

The first observation establishes a baseline for subsequent checks.

### User Interface

- PySide6 and Qt6
- Dark and light themes
- Responsive sidebar navigation
- Native desktop controls
- Custom traffic charts
- Persistent TOML configuration
- Multilingual interface

#### Available Languages

| Language | Code | Status |
| :--- | :---: | :---: |
| 🇺🇦 Ukrainian | `uk` | ✅ |
| 🇬🇧 English | `en` | ✅ |
| 🇩🇪 German | `de` | ✅ |
| 🇷🇺 Russian | `ru` | ✅ |

---

## 🖥️ Platform Compatibility

| Feature | Windows | Linux |
| :--- | :---: | :---: |
| Desktop GUI | ✅ | ✅ |
| TCP Port Scanner | ✅ | ✅ |
| IPv4 / IPv6 | ✅ | ✅ |
| Network Traffic Monitoring | ✅ | ✅ |
| Process Identification | ✅ | ✅ |
| Local TCP / UDP Sockets | ✅ | ✅ |
| Firewall Inspection | ✅ | ⚠️ |
| Antivirus Inspection | ✅ | ⚠️ |
| Startup Applications | ✅ | ✅ |
| Cached System Updates | ✅ | ⚠️ |
| Service Monitoring | ✅ | ⚠️ |
| Desktop Notifications | ✅ | ⚠️ |
| SQLite History | ✅ | ✅ |
| Report Export | ✅ | ✅ |
| Native Installer | ✅ | ❌ |

**✅ Supported** · **⚠️ Environment dependent** · **❌ Unavailable**

Linux security checks depend on installed components such as UFW, firewalld, ClamAV, systemd and APT.

---

## 🚀 Installation

### Requirements

| Component | Requirement |
| :--- | :--- |
| Python | 3.10 or newer |
| Architecture | 64-bit recommended |
| GUI Framework | PySide6 |
| System Monitoring | psutil |
| Database | SQLite |
| Configuration | TOML |

### Windows

Clone the repository.

```powershell
git clone --branch release/2.0.0 https://github.com/Liubomyr2006/NetGuard.git
cd NetGuard
```

Create a virtual environment.

```powershell
py -m venv .venv
```

Install dependencies.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Launch NetGuard.

```powershell
.\.venv\Scripts\python.exe run_gui.py
```

### Linux

```bash
git clone --branch release/2.0.0 https://github.com/Liubomyr2006/NetGuard.git
cd NetGuard

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt
python run_gui.py
```

A graphical desktop session and the required Qt runtime libraries must be available.

---

## ⌨️ Command Line Interface

NetGuard includes a command-line interface for TCP connectivity checks and report generation.

### Check the installed version

```bash
python -m netguard --version
```

```text
NetGuard 2.0.0
```

### Display available options

```bash
python -m netguard --help
```

### Local connectivity check

```bash
python -m netguard 127.0.0.1 --ports 8000-8010
```

### Export a local report

```bash
python -m netguard 127.0.0.1 --ports 8000-8010 --output report.json
```

### CLI Arguments

| Argument | Description | Default |
| :--- | :--- | :--- |
| `target` | Authorized hostname or IP address | Required |
| `--ports` | Inclusive TCP port range | Required |
| `--timeout` | Connection timeout in seconds | `1.0` |
| `--output` | Destination report file | None |
| `--format` | Export format override | Automatic |
| `--version` | Display application version | |
| `--help` | Display available options | |

JSON, CSV and HTML exports use the Python standard library. PDF generation requires PySide6.

---

## 📄 Example Report

NetGuard stores scan results as structured records.

```json
[
  {
    "host": "192.0.2.10",
    "port": 22,
    "state": "open",
    "response_time": 0.012,
    "error": null,
    "service": "SSH"
  },
  {
    "host": "192.0.2.10",
    "port": 23,
    "state": "closed",
    "response_time": 0.008,
    "error": null,
    "service": null
  }
]
```

An example report is included in the repository.

[View Sample Report](docs/sample-report.json)

Open the sample through the Scanner page to explore report viewing and export functionality without initiating a network scan.

---

## 🏗️ Architecture

NetGuard separates desktop presentation, system monitoring, scanning, security auditing and persistent storage.

```mermaid
flowchart TD
    GUI[PySide6 Desktop]
    CLI[Command Line Interface]

    GUI --> Monitor[Network Monitor]
    GUI --> Audit[Security Audit]
    GUI --> Scanner[TCP Scanner]
    CLI --> Scanner

    Monitor --> PS[psutil]
    Audit --> OS[Operating System]
    Scanner --> Models[Scan Results]

    GUI --> Storage[Storage Manager]
    Storage --> DB[(SQLite)]
    Storage --> Config[TOML Configuration]

    Models --> Reports[Report Generator]
    Audit --> Reports

    Reports --> Export[JSON / CSV / HTML / PDF]
```

### Design Principles

- Separate system operations from the graphical interface.
- Run blocking system checks in background workers.
- Keep application data under local user control.
- Preserve completed results when operations are cancelled.
- Handle unavailable system information explicitly.
- Maintain compatibility between desktop and command-line reports.

## 📁 Project Structure

```text
NetGuard/
│
├── .github/
│   └── workflows/
│       └── netguard.yml
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── USER_GUIDE.md
│   └── sample-report.json
│
├── netguard/
│   ├── models/
│   │   ├── __init__.py
│   │   └── scan_result.py
│   │
│   ├── scanner/
│   │   ├── host_resolver.py
│   │   └── port_scanner.py
│   │
│   ├── __init__.py
│   ├── __main__.py
│   ├── audit.py
│   ├── cli.py
│   ├── gui.py
│   ├── i18n.py
│   ├── monitor.py
│   ├── options.py
│   ├── reports.py
│   ├── storage.py
│   └── widgets.py
│
├── tests/
│   ├── test_cli.py
│   ├── test_desktop.py
│   ├── test_gui.py
│   ├── test_gui_reports.py
│   ├── test_port_scanner.py
│   └── test_reports.py
│
├── .gitignore
├── build_windows.ps1
├── installer.iss
├── requirements-build.txt
├── requirements.txt
├── run_gui.py
└── README.md
```

### Core Modules

| Module | Responsibility |
| :--- | :--- |
| `gui.py` | Main application window and desktop navigation |
| `widgets.py` | Charts, icons, tables and visual components |
| `monitor.py` | Network statistics and socket monitoring |
| `audit.py` | Local security checks and change detection |
| `storage.py` | Database, configuration and logging |
| `reports.py` | Report generation and file validation |
| `i18n.py` | Interface translations |
| `options.py` | Input validation and language resources |
| `cli.py` | Command-line interface |
| `port_scanner.py` | Concurrent TCP connection checks |
| `host_resolver.py` | Hostname and address resolution |

---

## 🧰 Technology Stack

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Qt](https://img.shields.io/badge/Qt6-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![PowerShell](https://img.shields.io/badge/PowerShell-5391FE?style=for-the-badge&logo=powershell&logoColor=white)

</div>

| Technology | Purpose |
| :--- | :--- |
| Python | Application logic |
| PySide6 | Desktop interface |
| psutil | System and network monitoring |
| SQLite | Persistent local storage |
| TOML | Application configuration |
| ThreadPoolExecutor | Concurrent TCP checks |
| PowerShell | Windows security information |
| unittest | Automated testing |
| PyInstaller | Windows application packaging |
| Inno Setup | Windows installer generation |
| GitHub Actions | Continuous integration and build verification |

---

## ⚙️ Configuration

NetGuard saves application preferences in `settings.toml`.

### Default Configuration

```toml
theme = "dark"
language = "uk"
interval = 2
retention = 30
notifications = true
```

| Parameter | Description |
| :--- | :--- |
| `theme` | Dark or light appearance |
| `language` | Interface language |
| `interval` | Monitoring refresh interval in seconds |
| `retention` | History retention period in days |
| `notifications` | Desktop notification preference |

### Application Data

**Windows**

```text
%LOCALAPPDATA%\NetGuard\
```

**Linux**

```text
~/.local/share/netguard/
```

Linux installations also respect the `XDG_DATA_HOME` environment variable.

| File | Content |
| :--- | :--- |
| `settings.toml` | User preferences |
| `history.sqlite3` | Reports, events and system baselines |
| `netguard.log` | Application logs and diagnostic information |

Application logs rotate automatically at 1 MB, retaining two backups.

---

## 🧪 Testing & Continuous Integration

NetGuard includes automated tests for application logic, desktop behavior and system monitoring.

### Test Coverage Areas

- TCP connection handling
- DNS resolution
- Input validation
- Scan cancellation
- Network counter calculations
- Security audit providers
- SQLite persistence
- Configuration validation
- Report generation
- Historical comparison
- GUI navigation
- Notification behavior
- Error handling

### Run Tests

```bash
python -m unittest discover -s tests -v
```

### Verified Test Matrix

| Operating System | Python | Tests | Result |
| :--- | :---: | :---: | :---: |
| Windows | 3.10 | 87 | ✅ Passed |
| Windows | 3.13 | 87 | ✅ Passed |
| Ubuntu | 3.10 | 87 | ✅ Passed |
| Ubuntu | 3.13 | 87 | ✅ Passed |

### Windows Build Verification

| Operation | Status |
| :--- | :---: |
| Dependency Installation | ✅ |
| Automated Tests | ✅ |
| GUI Startup | ✅ |
| Windows Provider Check | ✅ |
| Executable Build | ✅ |
| Installer Generation | ✅ |
| Installation Test | ✅ |
| Installed Application Startup | ✅ |
| Uninstallation Test | ✅ |
| Artifact Upload | ✅ |

[View Verified GitHub Actions Run](https://github.com/Liubomyr2006/NetGuard/actions/runs/51169070594)

---

## 🔨 Building from Source

### Windows Executable

Install the build dependencies inside an activated virtual environment.

```powershell
python -m pip install -r requirements-build.txt
```

Build the portable application.

```powershell
.\build_windows.ps1 -SkipInstaller
```

### Windows Installer

Install [Inno Setup 6](https://jrsoftware.org/isinfo.php), then run the full build.

```powershell
.\build_windows.ps1
```

### Build Output

```text
dist/
├── NetGuard/
│   ├── NetGuard.exe
│   └── _internal/
├── NetGuard-portable.zip
└── NetGuard-2.0.0-Setup.exe
```

The portable executable requires its accompanying `_internal` directory.

Windows binaries are currently unsigned.

---

## 🔐 Security & Privacy

NetGuard stores application data locally and performs system checks using the permissions of the current user.

- No mandatory authentication
- No external database
- No cloud synchronization
- No built-in analytics or telemetry
- No automatic modification of security policies
- No automatic privilege elevation

Reports and local database records may contain sensitive information, including IP addresses, process names, system services and device identifiers.

Local storage is currently unencrypted. Review exported reports before sharing them.

### Responsible Use

NetGuard is developed for educational purposes, personal system administration and authorized security assessments.

Only perform active network checks against systems you own or have explicit permission to assess.

NetGuard does not replace dedicated antivirus software, endpoint protection or professional vulnerability management systems.

---

## 🗺️ Roadmap

### v1.0 | Core Scanner

- [x] TCP port scanning
- [x] Concurrent execution
- [x] Structured scan results
- [x] Command-line interface
- [x] Automated testing

### v1.1 | Desktop Interface

- [x] Graphical interface
- [x] IPv4 and IPv6 resolution
- [x] Live scan progress
- [x] Scan cancellation
- [x] SSH identification on port 22

### v1.5 | Reporting

- [x] JSON report import
- [x] Desktop report export
- [x] HTML report generation
- [x] Report validation
- [x] Atomic report replacement

### v2.0 | Network Monitoring & Security

- [x] PySide6 desktop redesign
- [x] Live network traffic visualization
- [x] Local process identification
- [x] Security configuration auditing
- [x] SQLite history
- [x] Historical report comparison
- [x] PDF export
- [x] Desktop notifications
- [x] Persistent application settings
- [x] Cross-platform CI
- [x] Windows installer

### Future Development

- [ ] Historical traffic visualization
- [ ] Custom notification rules
- [ ] Configurable dashboard widgets
- [ ] Encrypted local storage
- [ ] Extended Linux compatibility
- [ ] Native Linux distribution packages
- [ ] Digitally signed Windows releases
- [ ] Application update notifications
- [ ] Expanded integration testing

---

## 📚 Documentation

| Document | Description |
| :--- | :--- |
| [User Guide](docs/USER_GUIDE.md) | Installation, configuration and everyday usage |
| [Architecture](docs/ARCHITECTURE.md) | Internal application design |
| [Sample Report](docs/sample-report.json) | Example JSON report |
| [GitHub Actions](https://github.com/Liubomyr2006/NetGuard/actions) | Automated testing and builds |
| [Issues](https://github.com/Liubomyr2006/NetGuard/issues) | Bug reports and feature requests |

---

## 👨‍💻 Author

### LiboDar

Independent developer focused on cybersecurity, Python development, network infrastructure and DevSecOps.

[![GitHub](https://img.shields.io/badge/GitHub-Liubomyr2006-181717?style=for-the-badge&logo=github)](https://github.com/Liubomyr2006)

---

<div align="center">

**NetGuard 2.0**

Built with Python & Qt.

[Back to top](#️-netguard)

</div>
