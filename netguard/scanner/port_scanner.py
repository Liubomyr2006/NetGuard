import math
import socket
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

from ..models import ScanResult, ScanState
from collections.abc import Callable
from threading import Event


def _validate_host(host: str) -> str:
    if not isinstance(host, str) or not host.strip():
        raise ValueError("Host cannot be empty")

    return host.strip()


def _validate_port(port: int) -> None:
    if (
        isinstance(port, bool)
        or not isinstance(port, int)
        or not (1 <= port <= 65535)
    ):
        raise ValueError("Port must be an integer between 1 and 65535")


def _validate_timeout(timeout: float) -> float:
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or not math.isfinite(timeout)
        or timeout <= 0
    ):
        raise ValueError("Timeout must be a positive, finite number")

    return float(timeout)


def _identify_ssh(connection, timeout: float) -> tuple[str | None, str | None]:
    deadline = time.monotonic() + min(timeout, 0.75)
    banner = b""

    while len(banner) < 255:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break

        connection.settimeout(remaining)

        try:
            chunk = connection.recv(255 - len(banner))
        except TimeoutError:
            break
        except OSError as exc:
            return None, f"SSH identification failed: {type(exc).__name__}: {exc}"

        if not chunk:
            break

        banner += chunk

        if banner.startswith(b"SSH-"):
            return "SSH", None

        if b"SSH-"[:len(banner)] != banner:
            break

    return None, None


def scan_port(
    host: str,
    port: int,
    timeout: float = 1.0,
) -> ScanResult:
    host = _validate_host(host)
    _validate_port(port)
    timeout = _validate_timeout(timeout)

    start_time = time.perf_counter()
    response_time = None
    service = None
    error = None

    try:
        with socket.create_connection((host, port), timeout=timeout) as connection:
            state = ScanState.OPEN
            response_time = time.perf_counter() - start_time

            if port == 22:
                service, error = _identify_ssh(connection, timeout)

    except ConnectionRefusedError:
        state = ScanState.CLOSED

    except TimeoutError:
        state = ScanState.FILTERED
        error = "Connection timed out"

    except OSError as exc:
        state = ScanState.ERROR
        error = f"{type(exc).__name__}: {exc}"

    if response_time is None:
        response_time = time.perf_counter() - start_time

    return ScanResult(
        host=host,
        port=port,
        state=state,
        response_time=response_time,
        error=error,
        service=service,
    )


def scan_ports(
    host: str,
    start_port: int,
    end_port: int,
    timeout: float = 1.0,
    max_workers: int = 100,
    cancel_event: Event | None = None,
    progress_callback: Callable[[ScanResult], None] | None = None,
) -> list[ScanResult]:
    host = _validate_host(host)
    _validate_port(start_port)
    _validate_port(end_port)
    timeout = _validate_timeout(timeout)

    if start_port > end_port:
        raise ValueError("Start port must not exceed end port")

    if (
        isinstance(max_workers, bool)
        or not isinstance(max_workers, int)
        or not (1 <= max_workers <= 200)
    ):
        raise ValueError("Workers must be an integer between 1 and 200")


    def scan_if_active(port: int) -> ScanResult | None:
        if cancel_event is not None and cancel_event.is_set():
            return None

        return scan_port(host, port, timeout)

    results = []
    ports = iter(range(start_port, end_port + 1))

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {}


        def submit_available():
            while len(futures) < max_workers:
                if cancel_event is not None and cancel_event.is_set():
                    break

                try:
                    port = next(ports)
                except StopIteration:
                    break

                future = executor.submit(scan_if_active, port)
                futures[future] = port

        submit_available()

        while futures:
            completed, _ = wait(
                futures,
                return_when=FIRST_COMPLETED,
            )

            for future in completed:
                port = futures.pop(future)

                try:
                    result = future.result()
                except Exception as exc:
                    result = ScanResult(
                        host=host,
                        port=port,
                        state=ScanState.ERROR,
                        error=f"{type(exc).__name__}: {exc}",
                    )

                if result is None:
                    continue

                results.append(result)

                if progress_callback is not None:
                    progress_callback(result)

            submit_available()

    return sorted(results, key=lambda result: result.port)