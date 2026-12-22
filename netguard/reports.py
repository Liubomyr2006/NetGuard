"""Read and write local reports without contacting the recorded hosts."""

import csv
import json
import math
import tempfile
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import TextIO

from . import __version__
from .models import ScanResult, ScanState

FORMATS = ("json", "csv", "html", "pdf")
FIELDS = ("host", "port", "state", "response_time", "error", "service")


def parse_row(row: dict) -> ScanResult:
    if not isinstance(row, dict):
        raise ValueError("Expected an object")
    host = row.get("host")
    port = row.get("port")
    elapsed = row.get("response_time")
    if not isinstance(host, str) or not host.strip():
        raise ValueError("Invalid host")
    if type(port) is not int or not 1 <= port <= 65535:
        raise ValueError("Invalid port")
    if elapsed is not None and (
        type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < 0
    ):
        raise ValueError("Invalid response time")
    for field in ("host", "service", "error"):
        value = row.get(field)
        if value is not None:
            if not isinstance(value, str) or "\x00" in value:
                raise ValueError(f"Invalid {field}")
            value.encode("utf-8")
    return ScanResult(
        host,
        port,
        ScanState(row.get("state")),
        elapsed,
        row.get("error"),
        row.get("service"),
    )


def load_results(path: str | Path) -> list[ScanResult]:
    """Validate the entire JSON array before replacing the current view."""
    with Path(path).open(encoding="utf-8-sig") as source:
        try:
            rows = json.load(source)
        except RecursionError as exc:
            raise ValueError("JSON nesting is too deep") from exc
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array")
    results = []
    for index, row in enumerate(rows, start=1):
        try:
            results.append(parse_row(row))
        except (ValueError, OverflowError) as exc:
            raise ValueError(f"Invalid result at row {index}") from exc
    return results


def _csv_cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export_results(
    path: str | Path, format_name: str, results: list[ScanResult]
) -> None:
    """Replace the destination only after a complete report has been written."""
    if format_name not in FORMATS:
        raise ValueError(f"Unknown report format: {format_name}")
    if format_name == "pdf":
        export_table(
            path, format_name, "TCP results", FIELDS, [scan_record(r) for r in results]
        )
        return
    destination = Path(path)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=destination.parent, delete=False
        ) as output:
            temporary = Path(output.name)
            if format_name == "html":
                _write_html(output, results)
            elif format_name == "csv":
                writer = csv.writer(output)
                writer.writerow(FIELDS)
                for result in results:
                    writer.writerow(
                        _csv_cell(value) for value in scan_record(result).values()
                    )
            else:
                json.dump(
                    [scan_record(item) for item in results],
                    output,
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )
        temporary.replace(destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def scan_record(result: ScanResult) -> dict:
    row = {key: getattr(result, key) for key in FIELDS}
    row["state"] = result.state.value
    return row


_STYLE = """
* {box-sizing:border-box}
body {margin:0; background:#f3f6fb; color:#17253d; font:15px/1.5 system-ui,sans-serif}
main {max-width:1120px; margin:auto; padding:4vw 3vw}
header {border-top:5px solid #2259da; padding-top:18px}
small,th {color:#465a76; font-size:12px; letter-spacing:.06em; text-transform:uppercase}
h1 {font-size:30px; margin:4px 0}
p {margin:4px 0 24px; color:#465a76}
ul {display:flex; gap:10px; padding:0; list-style:none; flex-wrap:wrap}
li {flex:1 1 110px; background:white; border:1px solid #dae2ef; padding:12px 16px; border-radius:8px}
strong {display:block; font-size:24px; font-variant-numeric:tabular-nums}
.open {color:#106441} .closed {color:#a52d40} .filtered {color:#905200} .error {color:#525e70}
section {overflow:auto; background:white; border:1px solid #dae2ef; border-radius:8px}
table {border-collapse:collapse; width:100%; text-align:left; font-size:14px}
th,td {padding:12px; border-bottom:1px solid #e4eaf3; overflow-wrap:anywhere}
th {background:#eaf0fa}
td:nth-child(2),td:nth-child(4) {white-space:nowrap; font-variant-numeric:tabular-nums}
td:nth-child(3) {font-weight:600}
@media print {
  ul {flex-wrap:nowrap} li {flex:1; padding:8px; font-size:12px} strong {font-size:20px}
  main {padding:0} body {background:white} section {overflow:visible}
  th,td {padding:5px; font-size:10pt} tr {break-inside:avoid}
}
"""


def _write_html(output: TextIO, results: list[ScanResult]) -> None:
    counts = Counter(item.state for item in results)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    output.write(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>NetGuard | TCP results</title><style>{_STYLE}</style></head>
<body><main><header><small>NetGuard {__version__}</small>
<h1>TCP results</h1><p>Exported {timestamp}</p></header>
<ul><li>Total<strong>{len(results)}</strong></li>
""")
    for state in ScanState:
        output.write(
            f'<li class="{state.value}">{state.value.title()}'
            f"<strong>{counts[state]}</strong></li>\n"
        )
    output.write("""</ul><section><table><thead><tr>
<th>Host</th><th>Port</th><th>State</th><th>Time (s)</th><th>Service</th><th>Error</th>
</tr></thead><tbody>
""")
    for item in results:
        seconds = "" if item.response_time is None else f"{item.response_time:.3f}"
        state = item.state.value
        output.write(
            f"<tr><td>{escape(item.host)}</td><td>{item.port}</td>"
            f'<td class="{state}">{state.title()}</td><td>{seconds}</td>'
            f"<td>{escape(item.service or '')}</td><td>{escape(item.error or '')}</td></tr>\n"
        )
    output.write("</tbody></table></section></main></body></html>\n")


def _pdf(path, markup):
    try:
        from PySide6.QtGui import QPageLayout, QPdfWriter, QTextDocument
        from PySide6.QtWidgets import QApplication
    except ImportError as exc:
        raise ValueError("Install PySide6-Essentials for PDF support") from exc
    app = QApplication.instance() or QApplication(
        ["NetGuard", "-platform", "offscreen"]
    )
    writer = QPdfWriter(str(path))
    writer.setResolution(96)
    writer.setPageOrientation(QPageLayout.Orientation.Landscape)
    doc = QTextDocument()
    doc.setHtml(markup)
    doc.print_(writer)
    del writer
    if not path.stat().st_size:
        raise OSError("PDF writer failed")
    return app


def export_table(path, fmt, title, fields, rows):
    """Export a table of records. Call PDF export on the Qt main thread."""
    if fmt not in FORMATS:
        raise ValueError(f"Unknown format: {fmt}")
    destination = Path(path)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=destination.parent, delete=False
        ) as output:
            temp = Path(output.name)
            if fmt == "json":
                json.dump(rows, output, indent=2, ensure_ascii=False, allow_nan=False)
            elif fmt == "csv":
                writer = csv.writer(output)
                writer.writerow(fields)
                for row in rows:
                    writer.writerow(_csv_cell(row.get(key)) for key in fields)
            else:
                headings = "".join(f"<th>{escape(key)}</th>" for key in fields)
                body = []
                for row in rows:
                    cells = "".join(
                        "<td>"
                        + escape(
                            str(row[key]) if row.get(key) is not None else ""
                        ).replace("\n", "<br>")
                        + "</td>"
                        for key in fields
                    )
                    body.append(f"<tr>{cells}</tr>")
                style = (
                    _STYLE
                    if fmt == "html"
                    else "th { background:#e1ebff } td {font-size:10pt}"
                )
                markup = (
                    f'<!doctype html><html><head><meta charset="utf-8"><title>{escape(title)}</title>'
                    f"<style>{style}</style></head><body><main><small>NetGuard {__version__}</small>"
                    f'<h1>{escape(title)}</h1><table width="100%" cellpadding="6">'
                    f"<thead><tr>{headings}</tr></thead><tbody>{''.join(body)}</tbody></table></main></body></html>"
                )
                if fmt == "html":
                    output.write(markup)
        if fmt == "pdf":
            _pdf(temp, markup)
        temp.replace(destination)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)
