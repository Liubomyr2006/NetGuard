import socket
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from unittest.mock import patch

from netguard.cli import main, resolve_addresses
from netguard.models import ScanResult, ScanState


class ResolveAddressesTests(unittest.TestCase):

    def test_resolve_addresses_removes_duplicates(self):
        records = [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 0)),
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.2", 0)),
        ]

        with patch("netguard.cli.socket.getaddrinfo", return_value=records):
            addresses = resolve_addresses("example.test")

        self.assertEqual(addresses, ["192.0.2.1", "192.0.2.2"])

    def test_resolve_addresses_rejects_dns_error(self):
        with patch(
            "netguard.cli.socket.getaddrinfo",
            side_effect=socket.gaierror("DNS lookup failed"),
        ):
            with self.assertRaisesRegex(ValueError, "Could not resolve target"):
                resolve_addresses("invalid.example")

    def test_resolve_addresses_rejects_empty_result(self):
        with patch("netguard.cli.socket.getaddrinfo", return_value=[]):
            with self.assertRaisesRegex(ValueError, "No IP addresses found"):
                resolve_addresses("empty.example")


class MainTests(unittest.TestCase):

    def test_main_rejects_invalid_port_ranges(self):
        for port_range in ("wrong", "80-79", "0-80", "1-65536"):
            with self.subTest(port_range=port_range):
                with patch(
                    "sys.argv",
                    ["netguard", "127.0.0.1", "--ports", port_range],
                ):
                    with redirect_stderr(StringIO()) as stderr:
                        with self.assertRaises(SystemExit) as error:
                            main()

                self.assertEqual(error.exception.code, 2)
                self.assertIn("Invalid port range", stderr.getvalue())

    def test_main_rejects_invalid_timeouts(self):
        for timeout in ("0", "-1", "inf", "nan"):
            with self.subTest(timeout=timeout):
                with patch(
                    "sys.argv",
                    [
                        "netguard",
                        "127.0.0.1",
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
                self.assertIn("--timeout must be a positive number", stderr.getvalue())

    def test_main_reports_sorted_open_ports(self):
        results = [
            ScanResult("192.0.2.1", 443, ScanState.OPEN),
            ScanResult("192.0.2.1", 80, ScanState.OPEN),
        ]

        with (
            patch("sys.argv", ["netguard", "example.test", "--ports", "80-443"]),
            patch(
                "netguard.cli.resolve_addresses",
                return_value=["192.0.2.1"],
            ),
            patch("netguard.cli.scan_ports", return_value=results) as scan,
            redirect_stdout(StringIO()) as stdout,
        ):
            main()

        scan.assert_called_once_with("192.0.2.1", 80, 443, timeout=1.0)
        self.assertIn("open ports: 80,443", stdout.getvalue())

    def test_main_reports_when_no_ports_are_open(self):
        with (
            patch("sys.argv", ["netguard", "example.test", "--ports", "80-80"]),
            patch(
                "netguard.cli.resolve_addresses",
                return_value=["192.0.2.1"],
            ),
            patch("netguard.cli.scan_ports", return_value=[]),
            redirect_stdout(StringIO()) as stdout,
        ):
            main()

        self.assertIn("NO OPEN ports found", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()