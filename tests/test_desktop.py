import json
import os
import socket
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import psutil

from netguard import audit, monitor, reports
from netguard.storage import History, Settings, compare

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class StorageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.db = History(self.folder / "history.db")
        self.addCleanup(self.db.close)


    def test_roundtrip_invalid_ranges_and_corrupt_toml(self):
        path = self.folder / "settings.toml"
        settings = Settings("light", "de", 3, 90, False)
        settings.save(path)
        self.assertEqual(Settings.load(path), settings)
        path.write_text(
            'interval = true\nretention = 0\ntheme = "blue"\n', encoding="utf-8"
        )
        self.assertEqual(Settings.load(path), Settings())
        path.write_text("invalid", encoding="utf-8")
        with self.assertLogs(level="WARNING"):
            self.assertEqual(Settings.load(path), Settings())


    def test_retention_and_history(self):
        with patch("netguard.storage.time.time", return_value=1):
            self.db.save("audit", "older", [])
            self.db.event("audit", "older")
        key = self.db.save("scan", "newer", [{"port": 22}])
        self.db.event("audit", "newer")
        self.db.prune(1)
        self.assertEqual([x[-1] for x in self.db.events()], ["newer"])
        self.assertEqual([x[-1] for x in self.db.list()], ["newer"])
        self.assertEqual(self.db.get(key), ("scan", [{"port": 22}]))


    def test_baseline_survives_restart_and_missing_checks(self):
        path = self.folder / "repeat.db"
        first = History(path)
        self.assertEqual(audit.transitions(first, {"firewall": {"Private": True}}), [])
        first.close()
        second = History(path)
        self.addCleanup(second.close)
        self.assertEqual(audit.transitions(second, {"firewall": None}), [])
        self.assertEqual(
            audit.transitions(second, {"firewall": {"Private": False}}),
            [("firewall", "disabled", "Private", True)],
        )


    def test_compare_scans_ignores_response_time(self):
        row = {"host": "::1", "port": 12, "state": "open"}
        self.assertEqual(compare("scan", [row], [dict(row, response_time=0.22)]), [])
        self.assertEqual(len(compare("scan", [row], [dict(row, state="closed")])), 1)
        self.assertEqual(len(compare("scan", [row], [dict(row, host="127.0.0.1")])), 2)


    def test_compare_audits(self):
        rows = audit.findings({"updates": 2})
        changes = compare("audit", rows, audit.findings({"updates": 3}))
        self.assertEqual([x[0] for x in changes], ["updates"])


    def test_pdf_and_audit_exports(self):
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance() or QApplication([])
        self.assertIsNotNone(app)
        rows = audit.findings({"startup": ["<test>"]})
        for fmt in reports.FORMATS:
            path = self.folder / f"report.{fmt}"
            reports.export_table(
                path, fmt, "Перевірка", ("check", "status", "detail"), rows
            )
            if fmt == "html":
                self.assertIn("&lt;test&gt;", path.read_text(encoding="utf-8"))
            if fmt == "json":
                self.assertEqual(json.loads(path.read_text(encoding="utf-8")), rows)
            if fmt == "csv":
                self.assertIn("check,status,detail", path.read_text(encoding="utf-8"))
            if fmt == "pdf":
                self.assertTrue(path.read_bytes().startswith(b"%PDF-"))
        path = self.folder / "scan.pdf"
        reports.export_results(
            path,
            "pdf",
            reports.load_results(
                Path(__file__).resolve().parents[1] / "docs/sample-report.json"
            ),
        )
        self.assertTrue(path.read_bytes().startswith(b"%PDF-"))


class ProviderTests(unittest.TestCase):
    def test_windows_profile_state_and_startup(self):
        raw = {
            "firewall": {
                "Private": "False",
                "Domain": "True",
                "Public": "NotConfigured",
            },
            "defender": False,
            "products": ["Product"],
            "startup": [{"name": "foo", "review": True}],
        }
        with patch("netguard.audit.powershell", return_value=raw):
            result = audit.windows_status()
        self.assertEqual(result["firewall"], {"Private": False, "Domain": True})
        self.assertEqual(result["startup"], ["foo [Temp/Downloads]"])
        self.assertEqual(audit.findings(result)[1]["status"], "review")


    def test_unavailable_never_reports_enabled(self):
        self.assertTrue(all(r["status"] == "unknown" for r in audit.findings({})))
        with patch("netguard.audit.powershell", return_value={"products": ["vendor"]}):
            self.assertEqual(
                audit.findings(audit.windows_status())[1]["status"], "unknown"
            )


    def test_cached_update_check_is_offline(self):
        with (
            patch("netguard.audit.sys.platform", "win32"),
            patch("netguard.audit.powershell", return_value=5) as read,
        ):
            self.assertEqual(audit.pending_updates(), 5)
            self.assertIn("Online = $false", read.call_args.args[0])


    def test_linux_cached_updates(self):
        with (
            patch("netguard.audit.sys.platform", "linux"),
            patch("netguard.audit.shutil.which", return_value="/usr/bin/apt"),
            patch(
                "netguard.audit.run",
                return_value="Listing...\nlib/pkg 1 arch [upgradable from: 0]",
            ),
        ):
            self.assertEqual(audit.pending_updates(), 1)


    def test_per_interface_rate_and_reset(self):
        sample = monitor.Traffic()
        self.assertIsNone(sample.update({"a": (12, 9)}, 1)[0][1])
        self.assertEqual(sample.update({"a": (22, 5)}, 3)[0][1:3], (5, 0))
        self.assertIsNone(sample.update({"b": (0, 0)}, 4)[0][1])


    def test_ipv6_and_process_access_denied(self):
        row = SimpleNamespace(
            type=socket.SOCK_STREAM,
            status="LISTEN",
            laddr=("::1", 30),
            raddr=(),
            pid=132,
        )
        with (
            patch("psutil.net_connections", return_value=[row]),
            patch("psutil.Process", side_effect=psutil.AccessDenied(132)),
        ):
            rows = monitor.sockets()
        self.assertEqual(monitor.listeners(rows), ["[::1]:30 · ?"])


    def test_partial_failure_does_not_hide_other_data(self):
        with (
            patch("netguard.monitor.sockets", side_effect=psutil.AccessDenied(1)),
            patch("netguard.monitor.counters", return_value=({}, 1)),
            self.assertLogs(level="WARNING"),
        ):
            data = monitor.sample()
        self.assertIn("traffic", data)
        self.assertNotIn("sockets", data)
        self.assertTrue(data["errors"])
