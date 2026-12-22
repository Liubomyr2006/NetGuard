"""Per-user preferences and local report history."""

import json
import logging
import os
import sqlite3
import sys
import time
from dataclasses import asdict, dataclass
from logging.handlers import RotatingFileHandler
from pathlib import Path
from tempfile import NamedTemporaryFile

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


def data_dir():
    if sys.platform == "win32":
        return (
            Path(os.getenv("LOCALAPPDATA") or Path.home() / "AppData/Local")
            / "NetGuard"
        )
    return Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share") / "netguard"


def setup_logs(folder):
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        handlers=[
            RotatingFileHandler(
                folder / "netguard.log",
                maxBytes=1_000_000,
                backupCount=2,
                encoding="utf-8",
            )
        ],
    )


@dataclass
class Settings:
    theme: str = "dark"
    language: str = "uk"
    interval: int = 2
    retention: int = 30
    notifications: bool = True

    @classmethod
    def load(cls, path):
        if not path.exists():
            return cls()
        try:
            values = tomllib.loads(path.read_text(encoding="utf-8"))
            result = cls()
            allowed = {
                "theme": ("dark", "light"),
                "language": ("uk", "en", "de", "ru"),
                "interval": range(1, 31),
                "retention": range(1, 3651),
                "notifications": (True, False),
            }
            for key, choices in allowed.items():
                value = values.get(key)
                if type(value) is type(getattr(result, key)) and value in choices:
                    setattr(result, key, value)
            return result
        except (ValueError, OSError):
            logging.warning("Invalid settings, using defaults", exc_info=True)
            return cls()

    def save(self, path):
        content = "".join(
            f"{key} = {json.dumps(value)}\n" for key, value in asdict(self).items()
        )
        tmp = None
        try:
            with NamedTemporaryFile(
                "w", dir=path.parent, encoding="utf-8", delete=False
            ) as out:
                tmp = Path(out.name)
                out.write(content)
            tmp.replace(path)
        finally:
            if tmp:
                tmp.unlink(missing_ok=True)


class History:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS reports (
              id INTEGER PRIMARY KEY, created INTEGER, kind TEXT, title TEXT, rows TEXT);
            CREATE TABLE IF NOT EXISTS events (
              id INTEGER PRIMARY KEY, created INTEGER, category TEXT, message TEXT);
            CREATE TABLE IF NOT EXISTS baseline (name TEXT PRIMARY KEY, value TEXT);
            CREATE INDEX IF NOT EXISTS reports_time ON reports(created);
            CREATE INDEX IF NOT EXISTS events_time ON events(created);
        """)

    def save(self, kind, title, rows):
        with self.db:
            return self.db.execute(
                "INSERT INTO reports VALUES(NULL,?,?,?,?)",
                (int(time.time()), kind, title, json.dumps(rows, ensure_ascii=False)),
            ).lastrowid

    def list(self):
        return self.db.execute(
            "SELECT id,created,kind,title FROM reports ORDER BY id DESC"
        ).fetchall()

    def get(self, key):
        row = self.db.execute(
            "SELECT kind,rows FROM reports WHERE id=?", (key,)
        ).fetchone()
        if row is None:
            raise ValueError("Report no longer available")
        return row[0], json.loads(row[1])

    def event(self, category, message):
        with self.db:
            self.db.execute(
                "INSERT INTO events VALUES(NULL,?,?,?)",
                (int(time.time()), category, message),
            )

    def events(self, limit=500):
        return self.db.execute(
            "SELECT created,category,message FROM events ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()

    def observe(self, name, value):
        """Keep the last known state across restarts. Missing data is not a transition."""
        if value is None:
            return None
        with self.db:
            old = self.db.execute(
                "SELECT value FROM baseline WHERE name=?", (name,)
            ).fetchone()
            encoded = json.dumps(value, sort_keys=True, ensure_ascii=False)
            if old and old[0] == encoded:
                return None
            self.db.execute(
                "INSERT OR REPLACE INTO baseline VALUES(?,?)", (name, encoded)
            )
            return json.loads(old[0]) if old else None

    def prune(self, days):
        cutoff = int(time.time()) - days * 86400
        with self.db:
            self.db.execute("DELETE FROM reports WHERE created < ?", (cutoff,))
            self.db.execute("DELETE FROM events WHERE created < ?", (cutoff,))

    def close(self):
        self.db.close()


def compare(kind, before, after):
    """Match by check name or by address and port. Ignore timing noise."""

    def index(rows):
        if kind == "scan":
            return {
                f"{r['host']} / {r['port']}": (
                    r["state"],
                    r.get("service"),
                    r.get("error"),
                )
                for r in rows
            }
        return {r["check"]: (r["status"], r["detail"]) for r in rows}

    left, right = index(before), index(after)

    def display(value):
        return " · ".join(str(item) for item in value if item) if value else "∅"

    return [
        (key, display(left.get(key)), display(right.get(key)))
        for key in sorted(left.keys() | right.keys())
        if left.get(key) != right.get(key)
    ]
