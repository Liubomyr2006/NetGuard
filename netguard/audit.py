"""Read-only, best-effort local checks. Never elevate or change policy."""

import configparser
import json
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

import psutil

from . import monitor

log = logging.getLogger(__name__)

WINDOWS_STATUS = r"""
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$data = @{}
try {
  $profiles = @{}
  foreach ($item in (Get-NetFirewallProfile -PolicyStore ActiveStore)) {
    $profiles[$item.Name] = [string]$item.Enabled
  }
  $data.firewall = $profiles
} catch {}
try {
  $mp = Get-MpComputerStatus
  $data.defender = $mp.AntivirusEnabled -and $mp.RealTimeProtectionEnabled
} catch {}
try {
  $data.products = @(Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntivirusProduct |
    ForEach-Object { $_.displayName })
} catch {}
try {
  $data.startup = @(Get-CimInstance Win32_StartupCommand | ForEach-Object {
    @{ name = $_.Name; review = [bool]($_.Command -match '\\(Temp|Downloads)\\') }
  })
} catch {}
$data | ConvertTo-Json -Compress -Depth 5
"""
WINDOWS_UPDATES = r"""
$ErrorActionPreference = 'Stop'
$session = New-Object -ComObject Microsoft.Update.Session
$finder = $session.CreateUpdateSearcher()
$finder.Online = $false
$result = $finder.Search("IsInstalled=0 and IsHidden=0")
if ($result.ResultCode -eq 2) { $result.Updates.Count }
"""


def run(args, timeout=12):
    result = subprocess.run(
        args,
        capture_output=True,
        timeout=timeout,
        check=True,
        encoding="utf-8",
        errors="replace",
        env={**os.environ, "LC_ALL": "C"},
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return result.stdout.strip()


def powershell(script, timeout=12):
    exe = (
        Path(os.environ["SystemRoot"])
        / "System32/WindowsPowerShell/v1.0/powershell.exe"
    )
    return json.loads(
        run(
            [str(exe), "-NoLogo", "-NonInteractive", "-NoProfile", "-Command", script],
            timeout,
        )
    )


def windows_status():
    data = powershell(WINDOWS_STATUS)
    profiles = {
        k: v.lower() == "true"
        for k, v in data.get("firewall", {}).items()
        if isinstance(v, str) and v.lower() in ("true", "false")
    }
    defender = data.get("defender")
    products = list(filter(None, data.get("products", [])))
    startup = data.get("startup")
    return {
        "firewall": profiles or None,
        "antivirus": {"Defender": defender, "products": sorted(products)}
        if defender is not None or products
        else None,
        "startup": sorted(
            {
                str(r["name"]) + (" [Temp/Downloads]" if r.get("review") else "")
                for r in startup
            }
        )
        if startup is not None
        else None,
    }


def linux_firewall():
    if shutil.which("ufw"):
        try:
            status = run(["ufw", "status"])
            if status.startswith(("Status: active", "Status: inactive")):
                return {"UFW": status.startswith("Status: active")}
        except (OSError, subprocess.SubprocessError):
            pass
    if shutil.which("firewall-cmd"):
        try:
            if run(["firewall-cmd", "--state"]) == "running":
                return {"firewalld": True}
        except (OSError, subprocess.SubprocessError):
            pass
    return None


def linux_antivirus():
    if shutil.which("systemctl") and shutil.which("clamd"):
        status = run(
            [
                "systemctl",
                "show",
                "clamav-daemon.service",
                "-p",
                "ActiveState",
                "--value",
            ]
        )
        if status in ("active", "inactive", "failed"):
            return {"ClamAV": status == "active", "products": ["ClamAV"]}
    return None


def linux_startup():
    entries = {}
    paths = [
        Path("/etc/xdg/autostart"),
        Path(os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config") / "autostart",
    ]
    for folder in paths:
        for path in folder.glob("*.desktop"):
            config = configparser.ConfigParser(interpolation=None, strict=False)
            try:
                config.read(path, encoding="utf-8")
                entry = config["Desktop Entry"]
                if entry.getboolean("Hidden", False) or not entry.getboolean(
                    "X-GNOME-Autostart-enabled", True
                ):
                    entries.pop(path.name, None)
                    continue
                command = entry.get("Exec", "")
                flag = (
                    " [tmp/Downloads]"
                    if any(p in command for p in ("/tmp/", "/Downloads/"))
                    else ""
                )
                entries[path.name] = entry.get("Name", path.stem) + flag
            except (KeyError, ValueError, configparser.Error, OSError):
                entries[path.name] = path.name + " [?]"
    return sorted(entries.values())


def pending_updates():
    if sys.platform == "win32":
        return int(powershell(WINDOWS_UPDATES, 30))
    if shutil.which("apt"):
        lines = run(["apt", "list", "--upgradable"]).splitlines()
        return sum(" [upgradable from:" in s for s in lines)
    return None


def attempt(key, fn):
    try:
        return fn()
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        subprocess.SubprocessError,
        psutil.Error,
        NotImplementedError,
    ):
        log.warning("Check unavailable: %s", key, exc_info=True)
        return None


def collect(full=True):
    if sys.platform == "win32":
        data = attempt("Windows", windows_status) or {}
        result = {k: data.get(k) for k in ("firewall", "antivirus", "startup")}
    else:
        result = {
            k: attempt(k, fn)
            for k, fn in (
                ("firewall", linux_firewall),
                ("antivirus", linux_antivirus),
                ("startup", linux_startup),
            )
        }
    result["services"] = attempt("services", monitor.services)
    if full:
        result["updates"] = attempt("updates", pending_updates)
        result["listeners"] = attempt(
            "listeners", lambda: monitor.listeners(monitor.sockets())
        )
    return result


def findings(data):
    rows = []
    for key in ("firewall", "antivirus", "updates", "startup", "listeners"):
        value = data.get(key)
        status, detail = "unknown", ""
        if value is not None:
            if key == "firewall" and value:
                status = "review" if not all(value.values()) else "enabled"
                if sys.platform == "win32" and status == "enabled" and len(value) < 3:
                    status = "unknown"
                detail = ", ".join(
                    f"{p} {'ON' if v else 'OFF'}" for p, v in sorted(value.items())
                )
            elif key == "antivirus":
                engine = "Defender" if "Defender" in value else "ClamAV"
                enabled = value.get(engine)
                if enabled is not None:
                    status = "enabled" if enabled else "review"
                    detail = engine + (" ON" if enabled else " OFF")
                products = ", ".join(value.get("products", []))
                if products:
                    detail = " · ".join(filter(None, [detail, products]))
            elif key == "updates":
                status, detail = ("review" if value else "cached"), str(value)
            elif key in ("startup", "listeners"):
                status = (
                    "review"
                    if key == "startup" and any(" [" in item for item in value)
                    else "info"
                )
                detail = f"{len(value)}\n" + "\n".join(value)
        rows.append(dict(check=key, status=status, detail=detail))
    return rows


def transitions(history, current):
    """Report differences only between known observations."""
    events = []
    for key in ("firewall", "antivirus", "startup", "services", "updates", "listeners"):
        value = current.get(key)
        previous = history.observe(key, value)
        if previous is None:
            continue
        if key in ("startup", "services", "listeners"):
            for name in sorted(set(value) - set(previous)):
                events.append((key, "added", name, key == "services"))
            for name in sorted(set(previous) - set(value)):
                events.append((key, "removed", name, False))
        elif key == "firewall":
            for profile, state in value.items():
                if profile in previous and previous[profile] != state:
                    events.append(
                        (key, "enabled" if state else "disabled", profile, not state)
                    )
        else:
            events.append((key, "changed", f"{previous} → {value}", False))
    return events
