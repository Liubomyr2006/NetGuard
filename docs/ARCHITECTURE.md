# NetGuard architecture

## Desktop

The PySide6 main window owns the UI, timers, tray and SQLite connection. Each system sampler runs in a worker that posts results through a queue. The main thread drains the queue and updates Qt models. Each job type allows one outstanding operation. Full audits include the local update cache and TCP listeners. Periodic checks read the smaller state used for change detection.

- `monitor.py` reads psutil byte counters and socket tables. Transfer rates use elapsed monotonic time and clamp counter resets to zero.
- `audit.py` normalizes provider results and compares known observations. Windows uses fixed PowerShell scripts with timeouts. Linux providers use local tools and desktop entries. Unavailable observations do not replace the previous baseline.
- `storage.py` validates TOML preferences, rotates logs and manages SQLite reports, events and baselines.
- `widgets.py` draws the native chart and icons and implements the table model. Text comes from `i18n.py` and `options.py`.
- `reports.py` writes temporary files alongside the destination and replaces it on success. PDF uses Qt on the application thread.
- `scanner/` retains the 1.5 engine. Both interfaces use the same result model.

## Verification

Run the unit tests from the project directory. GUI tests use offscreen Qt with temporary data directories and fixture observations. The packaging check starts the frozen executable with `--smoke-test` and opens all pages without running a scan. The Windows build uses PyInstaller directory mode and Inno Setup. CI also queries Windows providers, installs the resulting package in the runner’s temporary directory, launches the installed executable and verifies removal before uploading the artifacts.

For a native release check, inspect the Windows profile and antivirus values against the system UI, confirm the update cache is readable, verify tray behavior, install the package in a clean user account and exercise uninstall. Use the same user permissions for comparisons.
