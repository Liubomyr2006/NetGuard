import argparse
import math
from pathlib import Path

from . import __version__
from .models import ScanState
from .reports import FORMATS, export_results
from .scanner.host_resolver import resolve_addresses
from .scanner.port_scanner import scan_ports


def _parse_port_range(value: str) -> tuple[int, int]:
    try:
        start_text, end_text = value.split("-", maxsplit=1)
        start_port = int(start_text)
        end_port = int(end_text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "Expected a port range such as 1-1024"
        ) from exc

    if not (1 <= start_port <= end_port <= 65535):
        raise argparse.ArgumentTypeError(
            "Ports must form an ascending range between 1 and 65535"
        )

    return start_port, end_port


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="NetGuard",
        description="Scan a TCP port range on one authorized host.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "target",
        help="Target hostname or IP address",
    )
    parser.add_argument(
        "--ports",
        required=True,
        type=_parse_port_range,
        metavar="START-END",
        help="TCP port range, for example 1-1024",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="Connection timeout in seconds (default: 1.0)",
    )
    parser.add_argument(
        "--output",
        metavar="PATH",
        help="Export scan results to a JSON, CSV, PDF or HTML file",
    )
    parser.add_argument(
        "--format",
        choices=FORMATS,
        help="Override the output extension (fallback: json)",
    )

    args = parser.parse_args()

    if args.format and not args.output:
        parser.error("--format requires --output")

    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error("--timeout must be a positive, finite number")

    start_port, end_port = args.ports

    try:
        addresses = resolve_addresses(args.target)
    except ValueError as exc:
        parser.error(str(exc))

    open_ports = set()
    all_results = []

    for address in addresses:
        results = scan_ports(
            address,
            start_port,
            end_port,
            timeout=args.timeout,
        )

        print(f"\nResults for {address}:")
        for result in results:
            all_results.append(result)
            response_time = (
                f" | {result.response_time:.3f}s"
                if result.response_time is not None
                else ""
            )
            service = f" | service: {result.service}" if result.service else ""
            error = f" | {result.error}" if result.error else ""

            print(
                f"  {result.port}/tcp: "
                f"{result.state.value}{service}{response_time}{error}"
            )

            if result.state == ScanState.OPEN:
                open_ports.add(result.port)

    print(f"\ntarget: {args.target}")
    print(f"ports: {start_port}-{end_port}")

    if open_ports:
        ports = ",".join(map(str, sorted(open_ports)))
        print(f"open ports: {ports}")
    else:
        print("NO OPEN ports found")

    if args.output:
        suffix = Path(args.output).suffix.lower().lstrip(".")
        format_name = args.format or (suffix if suffix in FORMATS else "json")
        try:
            export_results(args.output, format_name, all_results)
        except (OSError, ValueError) as exc:
            parser.error(f"Could not write export file {args.output!r}: {exc}")
        print(f"results exported to: {args.output}")


if __name__ == "__main__":
    main()