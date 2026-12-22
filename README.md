# NetGuard 2.0.0

NetGuard is a PySide6 desktop app for monitoring the computer it runs on. View traffic by interface, inspect local sockets and processes, review system settings and compare saved checks. The existing TCP scanner and CLI remain available for authorized systems.

## Run from source

Use 64-bit Python 3.10 or newer. From the project directory on Windows, run

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_gui.py
```

On Linux, use a graphical session with Qt runtime libraries.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_gui.py
```

The desktop starts in Ukrainian with a dark theme. Open **Налаштування** to switch to English, German or Russian. Restart after changing the language. The theme and refresh interval update when you apply the settings.

## Platform support

| Feature | Windows | Linux |
| --- | --- | --- |
| Traffic, TCP connections, UDP sockets, process names | psutil | psutil |
| Firewall | Windows Firewall profiles | UFW status or running firewalld |
| Antivirus | Defender real-time protection and registered product names when available | ClamAV daemon on supported systemd hosts |
| Updates | Cached Windows Update results | Local APT package metadata |
| Startup apps | Win32_StartupCommand | XDG autostart entries |
| New services | Windows service registrations | System service unit filenames |
| Notifications | System tray when supported | Desktop tray when supported |
| History and exports | SQLite, PDF, HTML, JSON, CSV | SQLite, PDF, HTML, JSON, CSV |

Checks use current user permissions. Missing privileges, tools or providers can leave results unavailable. The dashboard reads local counters. Only the operator-initiated scanner contacts a selected target. Use it only with authorization.

## CLI and tests

```sh
python -m netguard --version
python -m netguard --help
python -m unittest discover -s tests -v
```

JSON, CSV and HTML CLI reports use the standard library. PDF requires PySide6. To try the report viewer offline, open [sample-report.json](docs/sample-report.json) from the Scanner page.

## Windows packaging

Install Inno Setup 6 and use an activated Python virtual environment with 64-bit Python.

```powershell
python -m pip install -r requirements-build.txt
.\build_windows.ps1
```

The build produces `dist/NetGuard/NetGuard.exe`, `dist/NetGuard-portable.zip` and `dist/NetGuard-2.0.0-Setup.exe`. Keep the portable directory together. Use `-SkipInstaller` for a portable build alone. The installer targets the current user. Binaries are unsigned.

See the [user guide](docs/USER_GUIDE.md) and [architecture](docs/ARCHITECTURE.md).

## Author

[LiboDar](https://github.com/Liubomyr2006)
