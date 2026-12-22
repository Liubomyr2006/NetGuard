"""Real Qt widgets, isolated from the user's desktop and data."""

import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QMessageBox

from netguard.gui import NetGuardWindow
from netguard.models import ScanResult, ScanState
from netguard.options import LANGUAGES
from netguard.reports import export_results, load_results
from netguard.storage import Settings


class WindowReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)
        self.path = self.folder / "test.json"
        self.window = NetGuardWindow(self.folder, start=False)
        self.window.show()
        self.app.processEvents()
        self.addCleanup(self.window.close)
        self.row = ScanResult("::1", 22, ScanState.OPEN, 0.01, service="SSH")

    def complete(self):
        limit = time.monotonic() + 5
        while self.window.jobs and time.monotonic() < limit:
            self.window.pump()
            self.app.processEvents()
            time.sleep(0.005)
        self.assertFalse(self.window.jobs)

    def load(self):
        with patch(
            "netguard.gui.QFileDialog.getOpenFileName",
            return_value=(str(self.path), "JSON"),
        ):
            self.window.open_btn.click()
            self.complete()

    def test_import_never_resolves_and_saves_history(self):
        export_results(self.path, "json", [self.row])
        with (
            patch("netguard.gui.resolve_addresses") as resolve,
            patch("netguard.gui.scan_ports") as scan,
        ):
            self.load()
        resolve.assert_not_called()
        scan.assert_not_called()
        self.assertEqual(self.window.scan_rows, [self.row])
        self.assertTrue(self.window.export_btn.isEnabled())
        self.window.show_page(4)
        self.assertEqual(self.window.selected_report()[0], "scan")

    def test_invalid_file_keeps_previous_results(self):
        self.window.scan_rows = [self.row]
        self.path.write_text("[{}]", encoding="utf-8")
        with self.assertLogs("netguard.gui", level="ERROR"):
            self.load()
        self.assertEqual(self.window.scan_rows, [self.row])
        self.assertTrue(self.window.export_btn.isEnabled())
        self.assertTrue(self.window.scan_button.isEnabled())

    def test_cancelled_results_can_be_saved_and_cleared(self):
        w = self.window
        w.scan_rows = [self.row]
        w.total = 2
        w.cancel.set()
        w.finish_scan("localhost")
        self.assertEqual(w.progress.value(), 50)
        with patch(
            "netguard.gui.QFileDialog.getSaveFileName",
            return_value=(str(self.path), "JSON"),
        ):
            w.save_scan()
        self.assertEqual(load_results(self.path), [self.row])
        w.clear_btn.click()
        self.assertEqual(w.progress.value(), 0)
        self.assertFalse(w.export_btn.isEnabled())
        self.assertEqual(w.scan_rows, [])

    def test_large_import_uses_model(self):
        export_results(self.path, "json", [self.row] * 1201)
        self.load()
        self.assertEqual(self.window.result_table.model().rowCount(), 1201)
        self.assertEqual(self.window.progress.value(), 100)

    def test_empty_file_resets_previous_results(self):
        self.window.scan_rows = [self.row]
        export_results(self.path, "json", [])
        self.load()
        self.assertFalse(self.window.scan_rows)
        self.assertFalse(self.window.export_btn.isEnabled())

    def test_language_after_restart_and_theme_persistence(self):
        w = self.window
        w.theme.setCurrentIndex(1)
        w.lang.setCurrentText("Deutsch")
        w.days.setValue(7)
        w.save_settings()
        self.assertEqual(Settings.load(self.folder / "settings.toml").retention, 7)
        for language in LANGUAGES.values():
            with tempfile.TemporaryDirectory() as d:
                Settings(theme="light", language=language).save(
                    Path(d) / "settings.toml"
                )
                second = NetGuardWindow(Path(d), start=False)
                try:
                    self.assertFalse(second.chart.dark)
                    self.assertEqual(second.settings.language, language)
                    second.show_audit({}, True)
                    self.assertEqual(second.checks.model().rowCount(), 5)
                finally:
                    second.close()

    def test_all_pages_and_compact_layout(self):
        w = self.window
        for width in (740, 1250):
            w.resize(width, 620)
            for i in range(len(w.pages)):
                w.group.button(i).click()
                self.app.processEvents()
                self.assertEqual(w.stack.currentIndex(), i)
                self.assertFalse(w.grab().isNull())
            self.assertEqual(w.rail.width(), 72 if width < 990 else 207)

    def test_traffic_rates_protocol_filter_and_missing_data(self):
        w = self.window
        rows = [
            ("TCP", "local", "", "LISTEN", "app", "123"),
            ("UDP", "local", "", "BOUND", "app", "123"),
        ]
        for n in range(3):
            w.display_sample(
                dict(
                    traffic=({"lan": (2048 * n, 500 * n)}, 2 * n),
                    sockets=rows,
                    errors=[],
                )
            )
        self.assertEqual(w.chart.points[-1][1:], (1024, 250))
        w.protocol.setCurrentText("UDP")
        self.assertEqual(len(w.connections.values.rows), 1)
        w.display_sample({"errors": ["traffic", "sockets"]})
        self.assertFalse(w.chart.points)
        self.assertFalse(w.connections.values.rows)

    def test_worker_progress_and_authorization(self):
        w = self.window

        def fake(*args, **kwargs):
            kwargs["progress_callback"](self.row)

        with (
            patch(
                "netguard.gui.QMessageBox.question", return_value=QMessageBox.No
            ) as confirm,
            patch("netguard.gui.resolve_addresses", return_value=["::1"]) as resolve,
            patch("netguard.gui.scan_ports", side_effect=fake),
        ):
            w.fields[1].setText("22")
            w.fields[2].setText("22")
            w.scan_button.click()
            resolve.assert_not_called()
            confirm.return_value = QMessageBox.Yes
            w.scan_button.click()
            self.complete()
        self.assertEqual(w.scan_rows, [self.row])
        self.assertEqual(w.progress.value(), 100)
        self.assertTrue(w.export_btn.isEnabled())

    def test_audit_history_and_event_notifications(self):
        w = self.window
        with (
            patch.object(w.tray, "isVisible", return_value=True),
            patch.object(w.tray, "showMessage") as alert,
        ):
            w.show_audit({"firewall": {"Private": True}, "services": ["one"]}, True)
            alert.assert_not_called()
            w.show_audit(
                {"firewall": {"Private": False}, "services": ["one", "two"]}, False
            )
            self.assertEqual(alert.call_count, 2)
            w.show_audit(
                {"firewall": {"Private": False}, "services": ["one", "two"]}, False
            )
            self.assertEqual(alert.call_count, 2)
        self.assertEqual(len(w.history.events()), 3)
        self.assertEqual(len(w.history.list()), 1)
