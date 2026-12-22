"""Read local OS counters and socket tables. No packet capture."""

import logging
import socket
import sys
import time
from pathlib import Path

import psutil

log = logging.getLogger(__name__)


def rate(value):
    if value is None:
        return "…"
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    for unit in units:
        if value < 1024 or unit == units[-1]:
            return f"{value:.1f} {unit}"
        value /= 1024


class Traffic:
    def __init__(self):
        self.last = {}
        self.when = None

    def update(self, counters, now):
        elapsed = now - self.when if self.when is not None else 0
        rows = []
        for name, current in sorted(counters.items()):
            old = self.last.get(name)
            speeds = [None, None]
            if old and elapsed > 0:
                speeds = [max(0, c - p) / elapsed for c, p in zip(current, old)]
            rows.append((name, *speeds, *current))
        self.when, self.last = now, counters
        return rows


def counters():
    stats = psutil.net_io_counters(pernic=True, nowrap=False)
    return {
        name: (io.bytes_recv, io.bytes_sent) for name, io in stats.items()
    }, time.monotonic()


def endpoint(address):
    if not address:
        return ""
    ip, port = address[:2]
    return f"[{ip}]:{port}" if ":" in ip else f"{ip}:{port}"


def sockets():
    names = {}
    rows = []
    for item in psutil.net_connections(kind="inet"):
        if not item.laddr:
            continue
        if item.pid not in names:
            try:
                names[item.pid] = psutil.Process(item.pid).name() if item.pid else "?"
            except (psutil.Error, OSError):
                names[item.pid] = "?"
        proto = "TCP" if item.type == socket.SOCK_STREAM else "UDP"
        status = item.status if proto == "TCP" else "BOUND"
        rows.append(
            (
                proto,
                endpoint(item.laddr),
                endpoint(item.raddr),
                status,
                names[item.pid],
                str(item.pid or ""),
            )
        )
    return sorted(rows)


def listeners(rows):
    return sorted({f"{r[1]} · {r[4]}" for r in rows if r[3] == "LISTEN"})


def services():
    if sys.platform == "win32":
        return sorted(s.name() for s in psutil.win_service_iter())
    roots = [
        Path(p)
        for p in (
            "/etc/systemd/system",
            "/usr/lib/systemd/system",
            "/lib/systemd/system",
        )
    ]
    if not any(root.is_dir() for root in roots):
        return None
    return sorted({f.name for root in roots for f in root.glob("*.service")})


def sample():
    values = {}
    errors = []
    for key, read in (("traffic", counters), ("sockets", sockets)):
        try:
            values[key] = read()
        except (OSError, psutil.Error, NotImplementedError) as exc:
            log.warning("%s: %s", key, exc)
            errors.append(f"{key} ({type(exc).__name__})")
    values["errors"] = errors
    return values
