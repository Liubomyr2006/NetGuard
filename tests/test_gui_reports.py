"""Exercise the window's report actions without requiring a display."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from netguard.gui import LANGUAGES, TEXTS, NetGuardWindow
from netguard.models import ScanResult, ScanState
from netguard.reports import export_results, load_results


class WindowReportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "report.json"
        with patch("netguard.gui.ctk") as widgets, patch("netguard.gui.ttk"):
            widgets.CTkComboBox.side_effect = lambda *a, **k: MagicMock()
            widgets.CTkButton.side_effect = lambda *a, **k: MagicMock()
            self.window = NetGuardWindow(MagicMock())
        self.window.language_picker.get.return_value = "English"
        self.window.format_picker.get.return_value = "JSON"
        self.row = ScanResult("::1", 22, ScanState.OPEN, 0.01, service="SSH")

    def complete_job(self):
        # Wait for the worker, then let the normal Tk event handler consume its message.
        event = self.window.events.get(timeout=5)
        self.window.events.put(event)
        self.window._poll_events()

    def test_import_never_resolves_and_preserves_partial_rows(self):
        export_results(self.path, "json", [self.row])
        with (
            patch(
                "netguard.gui.filedialog.askopenfilename", return_value=str(self.path)
            ),
            patch("netguard.gui.resolve_addresses") as resolve,
            patch("netguard.gui.scan_ports") as scan,
        ):
            self.window._open_report()
            self.window.scan_button.configure.assert_called_with(state="disabled")
            self.complete_job()
        resolve.assert_not_called()
        scan.assert_not_called()
        self.assertEqual(self.window.report_rows, [self.row])
        self.assertEqual(self.window.status_key, "loaded")
        self.assertEqual(self.window.state_counts["open"], 1)
        self.window.save_button.configure.assert_called_with(state="normal")

    def test_cancelled_results_can_be_saved_and_cleared(self):
        self.window.total_attempts = 2
        self.window._add_result(self.row)
        self.window._finish_scan(cancelled=True)
        with patch(
            "netguard.gui.filedialog.asksaveasfilename", return_value=str(self.path)
        ):
            self.window._save_report()
            self.complete_job()
        self.assertEqual(load_results(self.path), [self.row])
        self.assertEqual(self.window.status_key, "saved")
        self.window._clear_results()
        self.assertEqual(self.window.report_rows, [])
        self.assertFalse(self.window.state_counts)
        self.window.progress.set.assert_called_with(0)
        self.window.save_button.configure.assert_called_with(state="disabled")

    def test_invalid_file_keeps_previous_results(self):
        self.window._add_result(self.row)
        self.path.write_text("[{}]", encoding="utf-8")
        with patch("netguard.gui.messagebox.showerror") as error:
            self.window._start_report_job(self.path)
            self.complete_job()
        error.assert_called_once()
        self.assertFalse(self.window.report_busy)
        self.assertEqual(self.window.report_rows, [self.row])
        self.window.save_button.configure.assert_called_with(state="normal")

    def test_batch_rendering_keeps_controls_locked_until_last_row(self):
        rows = [self.row] * 201
        self.window.report_busy = True
        self.window.total_attempts = len(rows)
        self.window._render_report("test.json", rows)
        self.assertTrue(self.window.report_busy)
        delay, callback, *args = self.window.root.after.call_args.args
        self.assertGreater(delay, 0)
        callback(*args)
        self.assertEqual(self.window.completed_attempts, 201)
        self.assertFalse(self.window.report_busy)
        self.window.progress.set.assert_called_with(1)

    def test_language_change_updates_existing_rows_and_report_labels(self):
        self.window._add_result(self.row)
        self.window.results.get_children.return_value = ("row1",)
        for language, key in LANGUAGES.items():
            with self.subTest(language=language):
                self.window.language_picker.get.return_value = language
                self.window._on_language_change()
                self.window.results.set.assert_called_with(
                    "row1", "state", TEXTS[key]["state_open"]
                )
                self.window.save_button.configure.assert_called_with(
                    text=TEXTS[key]["save_report"]
                )
                self.assertEqual(set(TEXTS[key]), set(TEXTS["en"]))

    def test_empty_file_resets_previous_results(self):
        self.window._add_result(self.row)
        self.window.events.put(("loaded", ("empty.json", [])))
        self.window._poll_events()
        self.assertEqual(self.window.completed_attempts, 0)
        self.window.save_button.configure.assert_called_with(state="disabled")
