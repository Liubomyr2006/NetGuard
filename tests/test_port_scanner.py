import socket
import unittest
import threading
from unittest.mock import MagicMock, patch

from concurrent.futures import Future
from netguard.models import ScanResult, ScanState
from netguard.scanner.port_scanner import scan_port, scan_ports


class ScanPortTests(unittest.TestCase):


    def test_scan_ports_reports_results_to_progress_callback(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind(("127.0.0.1", 0))
            server.listen()
            port = server.getsockname()[1]
            reported = []

            results = scan_ports(
                "127.0.0.1",
                port,
                port,
                progress_callback=reported.append,
            )

        self.assertEqual(reported, results)


    def test_scan_ports_skips_ports_when_cancelled_before_start(self):
        cancel_event = threading.Event()
        cancel_event.set()

        with patch("netguard.scanner.port_scanner.scan_port") as scan:
            results = scan_ports(
                "127.0.0.1",
                80,
                82,
                cancel_event=cancel_event,
            )

        scan.assert_not_called()
        self.assertEqual(results, [])


    def test_limits_pending_scans_and_stops_submitting_after_cancellation(self):
        cancel_event = threading.Event()
        submitted_ports = []
        pending_counts = []
        wait_calls = 0

        def submit_scan(_scan_function, port):
            submitted_ports.append(port)
            future = Future()
            future.set_result(
                ScanResult(
                    host="127.0.0.1",
                    port=port,
                    state=ScanState.CLOSED,
                )
            )
            return future

        def complete_one(futures, return_when):
            nonlocal wait_calls
            wait_calls += 1
            pending_counts.append(len(futures))

            if wait_calls == 2:
                cancel_event.set()

            future = next(iter(futures))
            return {future}, set(futures) - {future}

        with (
            patch("netguard.scanner.port_scanner.ThreadPoolExecutor") as pool,
            patch("netguard.scanner.port_scanner.wait", side_effect=complete_one),
        ):
                executor = pool.return_value.__enter__.return_value
                executor.submit.side_effect = submit_scan

                results = scan_ports(
                    "127.0.0.1",
                    80,
                    89,
                    max_workers=2,
                    cancel_event=cancel_event,
                )

        self.assertEqual(submitted_ports, [80, 81, 82])
        self.assertLessEqual(max(pending_counts), 2)
        self.assertEqual(
            [result.port for result in results],
            [80, 81, 82],
        )


    def test_detects_ssh_from_server_banner(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.recv.return_value = b"SSH-2.0-OpenSSH_9.6\r\n"

        with patch(
            "netguard.scanner.port_scanner.socket.create_connection",
            return_value=connection,
        ):
            result = scan_port("127.0.0.1", 22)

        self.assertEqual(result.state, ScanState.OPEN)
        self.assertEqual(result.service, "SSH")
        self.assertIsNone(result.error)
        connection.sendall.assert_not_called()


    def test_does_not_identify_non_ssh_banner_as_ssh(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.recv.return_value = b"HTTP/1.1 200 OK\r\n"

        with patch(
            "netguard.scanner.port_scanner.socket.create_connection",
            return_value=connection,
        ):
            result = scan_port("127.0.0.1", 22)

        self.assertEqual(result.state, ScanState.OPEN)
        self.assertIsNone(result.service)
        self.assertIsNone(result.error)

    def test_identifies_ssh_banner_split_across_chunks(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.recv.side_effect = [b"SS", b"H-", b"2.0-OpenSSH_9.6\r\n"]

        with patch(
            "netguard.scanner.port_scanner.socket.create_connection",
            return_value=connection,
        ):
            result = scan_port("127.0.0.1", 22)

        self.assertEqual(result.state, ScanState.OPEN)
        self.assertEqual(result.service, "SSH")
        self.assertIsNone(result.error)


    def test_ssh_banner_timeout_keeps_port_open(self):
        connection = MagicMock()
        connection.__enter__.return_value = connection
        connection.recv.side_effect = TimeoutError

        with patch(
            "netguard.scanner.port_scanner.socket.create_connection",
            return_value=connection,
        ):
            result = scan_port("127.0.0.1", 22)

        self.assertEqual(result.state, ScanState.OPEN)
        self.assertIsNone(result.service)
        self.assertIsNone(result.error)

    
    def test_returns_open_for_open_local_port(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind(("127.0.0.1", 0)) 
            server.listen()

            port = server.getsockname()[1]

            result = scan_port("127.0.0.1", port)

            self.assertIsInstance(result, ScanResult)
            self.assertEqual(result.state, ScanState.OPEN)
            self.assertEqual(result.port, port)
            self.assertIsNotNone(result.response_time)


    def test_returns_closed_for_closed_local_port(self):
        with patch(
            "netguard.scanner.port_scanner.socket.create_connection",
            side_effect=ConnectionRefusedError
        ):
            result = scan_port("127.0.0.1", 12345)

        self.assertEqual(result.state, ScanState.CLOSED)
        self.assertIsNone(result.error)


    def test_returns_filtered_for_timed_out_port(self):
        with patch(
            "netguard.scanner.port_scanner.socket.create_connection",
            side_effect=TimeoutError,
        ):
            result = scan_port("127.0.0.1", 80)

        self.assertEqual(result.state, ScanState.FILTERED)
        self.assertEqual(result.error, "Connection timed out")


    def test_returns_error_for_os_error(self):
        with patch(
            "netguard.scanner.port_scanner.socket.create_connection",
            side_effect=OSError("network down"),
        ):
            result = scan_port("127.0.0.1", 80)

        self.assertEqual(result.state, ScanState.ERROR)
        self.assertEqual(result.error, "OSError: network down")


    def test_scan_ports_returns_scan_results(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind(("127.0.0.1", 0))
            server.listen()

            port = server.getsockname()[1]

            results = scan_ports("127.0.0.1", port, port)

            self.assertEqual(len(results), 1)
            self.assertIsInstance(results[0], ScanResult)
            self.assertEqual(results[0].state, ScanState.OPEN)


    def test_scan_ports_returns_sorted_results(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
            server.bind(("127.0.0.1", 0))
            server.listen()

            port = server.getsockname()[1]

            results = scan_ports("127.0.0.1", port, port + 1)

            ports = [result.port for result in results]

            self.assertEqual(ports, sorted(ports))


    def test_scan_ports_rejects_non_integer_start_port(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80.5, 81)


    def test_scan_ports_rejects_non_integer_end_port(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 81.5)


    def test_scan_ports_rejects_boolean_start_port(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", True, 80)


    def test_scan_ports_rejects_boolean_end_port(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 1, True)


    def test_scan_port_rejects_empty_host(self):
        with self.assertRaises(ValueError):
            scan_port("", 80)


    def test_scan_ports_rejects_empty_host(self):
        with self.assertRaises(ValueError):
            scan_ports("", 80, 80)


    def test_invalid_port_raises_value_error(self):
        with self.assertRaises(ValueError):
            scan_port("127.0.0.1", 0)


    def test_scan_port_rejects_port_above_maximum(self):
        with self.assertRaises(ValueError):
            scan_port("127.0.0.1", 65536)


    def test_scan_port_rejects_non_integer_port(self):
        with self.assertRaises(ValueError):
            scan_port("127.0.0.1", 80.5)


    def test_scan_port_rejects_boolean_port(self):
        with self.assertRaises(ValueError):
            scan_port("127.0.0.1", True)


    def test_invalid_timeout_raises_value_error(self):
        with self.assertRaises(ValueError):
            scan_port("127.0.0.1", 80, timeout=0)


    def test_scan_port_rejects_infinite_timeout(self):
        with self.assertRaises(ValueError):
            scan_port("127.0.0.1", 80, timeout=float("inf"))


    def test_scan_ports_rejects_invalid_workers(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 80, max_workers=0)


    def test_scan_ports_rejects_too_many_workers(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 80, max_workers=201)


    def test_scan_ports_rejects_non_integer_workers(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 80, max_workers=1.5)


    def test_scan_ports_rejects_boolean_workers(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 80, max_workers=True)


    def test_scan_ports_rejects_invalid_port_range(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 0, 80)


    def test_scan_ports_rejects_reversed_port_range(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 79)


    def test_scan_ports_rejects_port_above_maximum(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 65536)


    def test_scan_ports_rejects_infinite_timeout(self):
        with self.assertRaises(ValueError):
            scan_ports("127.0.0.1", 80, 80, timeout=float("inf"))


    def test_scan_ports_handles_exception_from_worker(self):
        with patch(
            "netguard.scanner.port_scanner.scan_port",
            side_effect=RuntimeError("worker failed"),
        ):
            results = scan_ports("127.0.0.1", 80, 80)

        self.assertEqual(results[0].state, ScanState.ERROR)
        self.assertEqual(results[0].error, "RuntimeError: worker failed")



if __name__ == "__main__":
    unittest.main()