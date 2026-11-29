import unittest

from netguard.gui import parse_scan_options


class ParseScanOptionsTests(unittest.TestCase):

    def test_accepts_one_lab_hostname(self):
        options = parse_scan_options(
            "lab.example.edu",
            "1",
            "1024",
            "1.0",
            "100",
        )

        self.assertEqual(
            options,
            ("lab.example.edu", 1, 1024, 1.0, 100),
        )

    def test_trims_whitespace_around_target(self):
        options = parse_scan_options(
            " 192.0.2.10 ",
            "80",
            "80",
            "0.5",
            "8",
        )

        self.assertEqual(options[0], "192.0.2.10")

    def test_rejects_empty_target(self):
        with self.assertRaises(ValueError):
            parse_scan_options("", "1", "80", "1.0", "10")

    def test_rejects_target_lists_and_subnets(self):
        invalid_targets = (
            "lab.example.edu,other.example.edu",
            "192.0.2.0/24",
            "lab host",
        )

        for target in invalid_targets:
            with self.subTest(target=target):
                with self.assertRaises(ValueError):
                    parse_scan_options(target, "1", "80", "1.0", "10")

    def test_rejects_invalid_port_ranges(self):
        invalid_ranges = (
            ("0", "80"),
            ("80", "79"),
            ("1", "65536"), #er1
            ("not-a-port", "80"),
        )

        for start_port, end_port in invalid_ranges:
            with self.subTest(start=start_port, end=end_port):
                with self.assertRaises(ValueError):
                    parse_scan_options(
                        "lab.example.edu",
                        start_port,
                        end_port,
                        "1.0",
                        "10",
                    )

    def test_rejects_non_positive_or_non_finite_timeout(self):
        for timeout in ("0", "-1", "inf", "nan", "not-a-number"):
            with self.subTest(timeout=timeout):
                with self.assertRaises(ValueError):
                    parse_scan_options(
                        "lab.example.edu",
                        "1",
                        "80",
                        timeout,
                        "10",
                    )

    def test_rejects_worker_count_outside_range(self):
        for workers in ("0", "201", "not-a-number"):
            with self.subTest(workers=workers):
                with self.assertRaises(ValueError):
                    parse_scan_options(
                        "lab.example.edu",
                        "1",
                        "80",
                        "1.0",
                        workers,
                    )


if __name__ == "__main__":
    unittest.main()