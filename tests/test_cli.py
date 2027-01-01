import csv
import json
import socket
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from netguard.cli import export_results, main, resolve_addresses
from netguard.models import ScanResult, ScanState


class ResolveAddressesTests(unittest.TestCase):


    def test_trims_whitespace_from_target(self):
        records = [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 0)),
        ]

        with patch("netguard.scanner.host_resolver.socket.getaddrinfo", return_value=records) as getaddrinfo:
            addresses = resolve_addresses("  lab.example.edu  ")

        getaddrinfo.assert_called_once_with(
            "lab.example.edu",
            0,
            type=socket.SOCK_STREAM,
        )
        self.assertEqual(addresses, ["192.0.2.1"])


    def test_rejects_empty_target(self):
        with self.assertRaisesRegex(ValueError, "Host cannot be empty"):
            resolve_addresses("   ")


    def test_removes_duplicate_addresses(self):
        records = [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.2", 0)),
        ]

        with patch("netguard.scanner.host_resolver.socket.getaddrinfo", return_value=records):
            addresses = resolve_addresses("lab.example.edu")

        self.assertEqual(addresses, ["192.0.2.1", "192.0.2.2"])


    def test_raises_value_error_for_dns_failure(self):
        with patch(
            "netguard.scanner.host_resolver.socket.getaddrinfo",
            side_effect=socket.gaierror("DNS lookup failed"),
        ):
            with self.assertRaisesRegex(ValueError, "Could not resolve target"):
                resolve_addresses("invalid.example")


    def test_raises_value_error_when_dns_returns_no_addresses(self):
        with patch("netguard.scanner.host_resolver.socket.getaddrinfo", return_value=[]):
            with self.assertRaisesRegex(ValueError, "No IP addresses found"):
                resolve_addresses("empty.example")


class ExportResultsTests(unittest.TestCase):


    def setUp(self):
        self.results = [
            ScanResult(
                "192.0.2.10",
                22,
                ScanState.OPEN,
                response_time=0.125,
                service="SSH",
            ),
            ScanResult(
                "192.0.2.10",
                23,
                ScanState.CLOSED,
            ),
        ]


    def test_exports_json_results(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.json"
            export_results(path, "json", self.results)

            with open(path, "r", encoding="utf-8") as output:
                rows = json.load(output)

        self.assertEqual(rows[0]["host"], "192.0.2.10")
        self.assertEqual(rows[0]["port"], 22)
        self.assertEqual(rows[0]["state"], "open")
        self.assertEqual(rows[0]["service"], "SSH")


    def test_exports_csv_results(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "results.csv"
            export_results(path, "csv", self.results)

            with open(path, "r", encoding="utf-8", newline="") as output:
                rows = list(csv.DictReader(output))

        self.assertEqual(rows[0]["host"], "192.0.2.10")
        self.assertEqual(rows[0]["port"], "22")
        self.assertEqual(rows[0]["state"], "open")
        self.assertEqual(rows[1]["state"], "closed")


class MainTests(unittest.TestCase):


    def test_rejects_invalid_port_ranges(self):
        for port_range in ("wrong", "80-79", "0-80", "1-65536"):
            with self.subTest(port_range=port_range):
                with patch(
                    "sys.argv",
                    ["netguard", "lab.example.edu", "--ports", port_range],
                ):
                    with redirect_stderr(StringIO()) as stderr:
                        with self.assertRaises(SystemExit) as error:
                            main()

                self.assertEqual(error.exception.code, 2)
                self.assertIn("--ports", stderr.getvalue())


    def test_rejects_invalid_timeouts(self):
        for timeout in ("0", "-1", "inf", "nan"):
            with self.subTest(timeout=timeout):
                with patch(
                    "sys.argv",
                    [
                        "netguard",
                        "lab.example.edu",
                        "--ports",
                        "80-80",
                        "--timeout",
                        timeout,
                    ],
                ):
                    with redirect_stderr(StringIO()) as stderr:
                        with self.assertRaises(SystemExit) as error:
                            main()

                self.assertEqual(error.exception.code, 2)
                self.assertIn(
                    "--timeout must be a positive, finite number",
                    stderr.getvalue(),
                )


    def test_logs_each_port_and_prints_sorted_open_summary(self):
        results = [
            ScanResult("192.0.2.10", 443, ScanState.OPEN),
            ScanResult("192.0.2.10", 80, ScanState.OPEN),
            ScanResult("192.0.2.10", 81, ScanState.CLOSED),
            ScanResult(
                "192.0.2.10",
                82,
                ScanState.FILTERED,
                error="Connection timed out",
            ),
            ScanResult(
                "192.0.2.10",
                83,
                ScanState.ERROR,
                error="OSError: network is unreachable",
            ),
        ]

        with (
            patch(
                "sys.argv",
                ["netguard", "lab.example.edu", "--ports", "80-443"],
            ),
            patch(
                "netguard.cli.resolve_addresses",
                return_value=["192.0.2.10"],
            ),
            patch("netguard.cli.scan_ports", return_value=results) as scan,
            redirect_stdout(StringIO()) as stdout,
        ):
            main()

        scan.assert_called_once_with(
            "192.0.2.10",
            80,
            443,
            timeout=1.0,
        )

        output = stdout.getvalue()
        self.assertIn("80/tcp: open", output)
        self.assertIn("81/tcp: closed", output)
        self.assertIn("82/tcp: filtered", output)
        self.assertIn("83/tcp: error", output)
        self.assertIn("open ports: 80,443", output)


    def test_reports_when_no_ports_are_open(self):
        with (
            patch(
                "sys.argv",
                ["netguard", "lab.example.edu", "--ports", "80-80"],
            ),
            patch(
                "netguard.cli.resolve_addresses",
                return_value=["192.0.2.10"],
            ),
            patch("netguard.cli.scan_ports", return_value=[]),
            redirect_stdout(StringIO()) as stdout,
        ):
            main()

        self.assertIn("NO OPEN ports found", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()