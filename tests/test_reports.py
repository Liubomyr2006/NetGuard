import csv
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from netguard import __version__
from netguard.cli import main
from netguard.models import ScanResult, ScanState
from netguard.reports import FIELDS, export_results, load_results


class ReportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "звіт.json"
        self.rows = [
            ScanResult("::1", 22, ScanState.OPEN, 0.125, service="SSH"),
            ScanResult("127.0.0.1", 22, ScanState.CLOSED, 0.0),
            ScanResult("::1", 23, ScanState.FILTERED, error="Час вийшов"),
            ScanResult("::1", 24, ScanState.ERROR, error="<script>alert(1)</script>"),
        ]

    def test_round_trip_preserves_fields_and_order(self):
        export_results(self.path, "json", self.rows)
        self.assertEqual(load_results(self.path), self.rows)
        raw = json.loads(self.path.read_text(encoding="utf-8"))
        self.assertEqual(tuple(raw[0]), FIELDS)
        self.assertEqual(raw[0]["state"], "open")
        self.assertIsNone(raw[0]["error"])

    def test_minimal_legacy_record_with_bom(self):
        self.path.write_text(
            '[{"host":"::1","port":1,"state":"closed"}]', encoding="utf-8-sig"
        )
        self.assertEqual(
            load_results(self.path), [ScanResult("::1", 1, ScanState.CLOSED)]
        )

    def test_bad_rows_are_rejected_with_row_number(self):
        valid = {"host": "::1", "port": 22, "state": "open"}
        invalid = [
            None,
            [],
            {},
            {"port": True},
            {"port": 0},
            {"port": 65536},
            {"state": "unknown"},
            {"state": []},
            {"response_time": float("nan")},
            {"response_time": 10**400},
            {"response_time": -1},
            {"response_time": True},
            {"service": 123},
            {"host": " "},
            {"error": ["x"]},
            {"host": "a\x00b"},
            {"error": "\udfff"},
        ]
        for value in invalid:
            row = valid | value if isinstance(value, dict) and value else value
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "row 2"):
                self.path.write_text(json.dumps([valid, row]), encoding="utf-8")
                load_results(self.path)

    def test_invalid_documents(self):
        for raw in ("{", "null", "{}", "[" * 2000 + "]" * 2000):
            with self.subTest(raw=raw[:10]), self.assertRaises(ValueError):
                self.path.write_text(raw, encoding="utf-8")
                load_results(self.path)

    def test_empty_report(self):
        export_results(self.path, "json", [])
        self.assertEqual(load_results(self.path), [])

    def test_printable_report_escapes_text_and_counts_each_row(self):
        export_results(self.path, "html", self.rows)
        html = self.path.read_text(encoding="utf-8")
        self.assertIn("Total<strong>4</strong>", html)
        self.assertEqual(html.count("<strong>1</strong>"), 4)
        self.assertIn("<td>0.000</td>", html)
        self.assertIn("Час вийшов", html)
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("https://", html)

    def test_csv_quotes_formula_prefixes_and_multiline_text(self):
        rows = [
            ScanResult("=1+2", 22, ScanState.ERROR, error=" \t@x", service='x,"y"\nz')
        ]
        export_results(self.path, "csv", rows)
        with self.path.open(encoding="utf-8", newline="") as stream:
            row = next(csv.DictReader(stream))
        self.assertEqual(row["host"], "'=1+2")
        self.assertEqual(row["error"], "' \t@x")
        self.assertEqual(row["service"], rows[0].service)

    def test_write_failure_preserves_previous_file_and_cleans_temp(self):
        self.path.write_text("original", encoding="utf-8")
        with (
            patch("netguard.reports.json.dump", side_effect=OSError("disk full")),
            self.assertRaises(OSError),
        ):
            export_results(self.path, "json", self.rows)
        self.assertEqual(self.path.read_text(encoding="utf-8"), "original")
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_unknown_format_creates_no_file(self):
        with self.assertRaises(ValueError):
            export_results(self.path, "yaml", self.rows)
        self.assertFalse(self.path.exists())

    def test_cli_export_inference_and_explicit_format(self):
        for suffix, options, prefix in (
            (".HTML", [], "<!doctype html>"),
            (".csv", [], "host,port,state"),
            (".txt", [], "["),
            (".csv", ["--format", "json"], "["),
        ):
            path = self.path.with_suffix(suffix)
            argv = [
                "netguard",
                "::1",
                "--ports",
                "22-22",
                "--output",
                str(path),
                *options,
            ]
            with (
                self.subTest(suffix=suffix, options=options),
                patch("sys.argv", argv),
                patch("netguard.cli.resolve_addresses", return_value=["::1"]),
                patch("netguard.cli.scan_ports", return_value=self.rows[:1]),
                redirect_stdout(StringIO()),
            ):
                main()
                self.assertTrue(path.read_text(encoding="utf-8").startswith(prefix))

    def test_version_needs_no_target(self):
        with (
            patch("sys.argv", ["netguard", "--version"]),
            redirect_stdout(StringIO()) as output,
            self.assertRaises(SystemExit) as exit_code,
        ):
            main()
        self.assertEqual(exit_code.exception.code, 0)
        self.assertEqual(output.getvalue().strip(), f"NetGuard {__version__}")

    def test_format_requires_output(self):
        with (
            patch("sys.argv", ["netguard", "::1", "--ports", "1-1", "--format", "csv"]),
            patch("netguard.cli.resolve_addresses") as resolve,
            redirect_stderr(StringIO()) as error,
            self.assertRaises(SystemExit),
        ):
            main()
        resolve.assert_not_called()
        self.assertIn("--format requires --output", error.getvalue())
