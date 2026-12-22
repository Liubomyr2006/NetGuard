"""Qt desktop application. System reads run in workers, widgets stay on the GUI thread."""

import logging
import platform
import queue
import sys
import threading
import time
from collections import Counter, deque
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from . import __version__, audit, monitor, reports
from .i18n import TEXTS
from .options import LANGUAGES, parse_scan_options
from .scanner.host_resolver import resolve_addresses
from .scanner.port_scanner import scan_ports
from .storage import History, Settings, compare, data_dir, setup_logs
from .widgets import Chart, Table, icon, palette, style

log = logging.getLogger(__name__)


def label(text, role=""):
    widget = QLabel(text)
    widget.setTextFormat(Qt.PlainText)
    widget.setObjectName(role)
    return widget


def button(text, action, role=""):
    widget = QPushButton(text)
    widget.setObjectName(role)
    widget.clicked.connect(action)
    return widget


def line(layout, *items):
    row = QHBoxLayout()
    row.setSpacing(9)
    for item in items:
        if item is None:
            row.addStretch()
        else:
            row.addWidget(item)
    layout.addLayout(row)
    return row


def card():
    widget = QFrame()
    widget.setObjectName("card")
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(17, 14, 17, 14)
    layout.setSpacing(8)
    return widget, layout


def timestamp(seconds):
    return datetime.fromtimestamp(seconds).strftime("%Y-%m-%d  %H:%M:%S")


class NetGuardWindow(QMainWindow):
    pages = ("home", "network", "audit", "scan", "history", "events", "prefs")

    def __init__(self, folder=None, start=True):
        super().__init__()
        self.folder = folder or data_dir()
        self.folder.mkdir(parents=True, exist_ok=True)
        self.settings = Settings.load(self.folder / "settings.toml")
        self.t = TEXTS[self.settings.language]
        self.history = History(self.folder / "history.sqlite3")
        self.history.prune(self.settings.retention)
        self.jobs = set()
        self.inbox = queue.Queue()
        self.traffic = monitor.Traffic()
        self.samples = deque(maxlen=60)
        self.socket_rows = []
        self.audit_rows = []
        self.scan_rows = []
        self.cancel = threading.Event()
        self.total = 0
        self.setWindowTitle(f"NetGuard {__version__}")
        self.setWindowIcon(icon("brand"))
        self.resize(1190, 800)
        self.setMinimumSize(720, 520)
        self.tray = QSystemTrayIcon(self.windowIcon(), self)
        self.tray.setToolTip("NetGuard")
        self.tray.activated.connect(lambda *_: self.showNormal())
        self.build()
        self.apply_theme()
        self.show_page(0)
        self.tick = QTimer(self)
        self.tick.timeout.connect(self.pump)
        self.tick.start(80)
        self.refresh = QTimer(self)
        self.refresh.timeout.connect(self.poll)
        self.security = QTimer(self)
        self.security.timeout.connect(lambda: self.check(False))
        self.cleanup = QTimer(self)
        self.cleanup.timeout.connect(self.prune)
        if start:
            self.refresh.start(self.settings.interval * 1000)
            self.security.start(60000)
            self.cleanup.start(3600000)
            self.poll()
            self.check(True)

    def build(self):
        t = self.t
        body = QWidget()
        self.setCentralWidget(body)
        layout = QHBoxLayout(body)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.rail = QFrame()
        self.rail.setObjectName("rail")
        nav = QVBoxLayout(self.rail)
        nav.setContentsMargins(12, 24, 12, 16)
        nav.setSpacing(6)
        badge = label("")
        badge.setPixmap(icon("brand").pixmap(32, 32))
        self.brand = label("NetGuard", "brand")
        line(nav, badge, self.brand, None)
        nav.addSpacing(23)
        self.group = QButtonGroup(self)
        for i, key in enumerate(self.pages):
            if key == "prefs":
                nav.addStretch()
            b = button(t[key], lambda checked=False, n=i: self.show_page(n), "nav")
            b.setCheckable(True)
            b.setIconSize(QSize(21, 21))
            b.setToolTip(t[key])
            b.setAccessibleName(t[key])
            self.group.addButton(b, i)
            nav.addWidget(b)
        self.version = label(f"   v{__version__}    ·    {platform.system()}", "muted")
        nav.addWidget(self.version)
        layout.addWidget(self.rail)
        main = QVBoxLayout()
        main.setContentsMargins(22, 20, 22, 12)
        main.setSpacing(14)
        self.heading = label("", "heading")
        self.live = label(t["loading_data"], "live")
        line(main, self.heading, None, self.live)
        self.stack = QStackedWidget()
        main.addWidget(self.stack, 1)
        self.status = label(t["local"] + "   ·   " + platform.node(), "muted")
        self.status.setWordWrap(True)
        main.addWidget(self.status)
        layout.addLayout(main, 1)
        for key in self.pages:
            area = QScrollArea()
            area.setWidgetResizable(True)
            page = QWidget()
            page.setObjectName("page")
            col = QVBoxLayout(page)
            col.setContentsMargins(0, 0, 3, 0)
            col.setSpacing(14)
            getattr(self, "build_" + key)(col)
            area.setWidget(page)
            self.stack.addWidget(area)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if not hasattr(self, "metrics"):
            return
        compact = self.width() < 990
        self.rail.setFixedWidth(72 if compact else 207)
        self.brand.setVisible(not compact)
        self.version.setVisible(not compact)
        for i, key in enumerate(self.pages):
            self.group.button(i).setText("" if compact else "  " + self.t[key])
        columns = 2 if self.width() < 900 else 4
        for i, widget in enumerate(self.metrics):
            self.grid.addWidget(widget, i // columns, i % columns)

    def show_page(self, index):
        self.stack.setCurrentIndex(index)
        self.group.button(index).setChecked(True)
        key = self.pages[index]
        self.heading.setText(self.t[key])
        if key == "history":
            self.load_history()
        if key == "events":
            self.load_events()

    def apply_theme(self):
        dark = self.settings.theme == "dark"
        bg, card_bg, _, fg, muted, accent, up, hover, _ = palette(dark)
        pal = QPalette()
        for role, value in (
            (QPalette.Window, bg),
            (QPalette.WindowText, fg),
            (QPalette.Text, fg),
            (QPalette.Base, card_bg),
            (QPalette.Button, card_bg),
            (QPalette.ButtonText, fg),
            (QPalette.Highlight, hover),
            (QPalette.HighlightedText, fg),
        ):
            pal.setColor(role, QColor(value))
        QApplication.setPalette(pal)
        self.setStyleSheet(style(dark))
        self.chart.dark = dark
        self.chart.update()
        for key, c in (("download", accent), ("upload", up)):
            self.metric_labels[key].setStyleSheet(f"color:{c}")
        for i, key in enumerate(self.pages):
            self.group.button(i).setIcon(
                icon(key, accent if key in ("home", "network") else muted)
            )
        self.tray.setVisible(
            self.settings.notifications and QSystemTrayIcon.isSystemTrayAvailable()
        )

    def build_home(self, col):
        t = self.t
        self.grid = QGridLayout()
        self.grid.setSpacing(12)
        self.metrics = []
        self.metric_labels = {}
        self.values = {}
        for i, key in enumerate(("download", "upload", "TCP", "UDP")):
            widget, v = card()
            self.metrics.append(widget)
            self.metric_labels[key] = label(t.get(key, key), "muted")
            self.values[key] = label("…", "metric")
            v.addWidget(self.metric_labels[key])
            v.addWidget(self.values[key])
            self.grid.addWidget(widget, 0, i)
        col.addLayout(self.grid)
        panel, box = card()
        self.interface = QComboBox()
        self.interface.addItem(t["all"])
        self.interface.setMaximumWidth(228)
        self.interface.currentIndexChanged.connect(self.change_interface)
        line(box, label(t["traffic"], "section"), None, self.interface)
        self.chart = Chart(t)
        box.addWidget(self.chart, 1)
        col.addWidget(panel, 3)
        line(
            col,
            label(t["recent"], "section"),
            None,
            button(t["events"] + "  ›", lambda: self.show_page(5)),
        )
        self.recent = Table([t["when"], t["type"], t["message"]])
        col.addWidget(self.recent, 2)

    def build_network(self, col):
        t = self.t
        col.addWidget(label(t["interfaces"], "section"))
        self.adapters = Table(
            [t["interface"], "↓ /s", "↑ /s", t["received"], t["sent"]]
        )
        col.addWidget(self.adapters, 1)
        self.protocol = QComboBox()
        self.protocol.addItems(["TCP + UDP", "TCP", "UDP", "LISTEN"])
        self.protocol.currentIndexChanged.connect(self.render_sockets)
        line(col, label(t["connections"], "section"), None, self.protocol)
        self.connections = Table(
            ["TCP / UDP", t["address"], t["remote"], t["state"], t["process"], "PID"]
        )
        col.addWidget(self.connections, 3)
        col.addWidget(label(t["socket_note"], "muted"))

    def render_sockets(self):
        value = self.protocol.currentText()
        self.connections.fill(
            r for r in self.socket_rows if value == "TCP + UDP" or value in (r[0], r[3])
        )

    def change_interface(self):
        self.samples.clear()
        self.chart.points = []
        self.chart.update()
        self.values["download"].setText("…")
        self.values["upload"].setText("…")

    def poll(self):
        self.submit("network", monitor.sample, self.display_sample)

    def display_sample(self, data):
        t = self.t
        if data["errors"]:
            self.live.setText(t["partial"] + " · " + ", ".join(data["errors"]))
        else:
            self.live.setText("●  " + t["live"] + "   " + time.strftime("%H:%M:%S"))
        if "sockets" in data:
            self.socket_rows = data["sockets"]
            self.render_sockets()
            counts = Counter(r[0] for r in self.socket_rows)
            for proto in ("TCP", "UDP"):
                self.values[proto].setText(str(counts[proto]))
        else:
            self.socket_rows = []
            self.render_sockets()
            for proto in ("TCP", "UDP"):
                self.values[proto].setText("?")
        if "traffic" not in data:
            self.change_interface()
            self.traffic = monitor.Traffic()
            self.adapters.fill([])
            return
        counters, now = data["traffic"]
        rows = self.traffic.update(counters, now)
        self.adapters.fill((r[0], *(monitor.rate(v) for v in r[1:])) for r in rows)
        names = [t["all"], *sorted(counters)]
        if names != [self.interface.itemText(i) for i in range(self.interface.count())]:
            old = self.interface.currentText()
            self.interface.blockSignals(True)
            self.interface.clear()
            self.interface.addItems(names)
            self.interface.setCurrentText(old if old in names else names[0])
            self.interface.blockSignals(False)
            self.change_interface()
        selected = [
            r
            for r in rows
            if r[1] is not None
            and (
                not self.interface.currentIndex()
                or r[0] == self.interface.currentText()
            )
        ]
        if selected:
            down, up = (sum(r[i] for r in selected) for i in (1, 2))
            self.values["download"].setText(monitor.rate(down) + "/s")
            self.values["upload"].setText(monitor.rate(up) + "/s")
            self.samples.append((now, down, up))
            self.chart.points = list(self.samples)
            self.chart.update()

    def build_audit(self, col):
        t = self.t
        self.check_btn = button(t["run"], lambda: self.check(True), "primary")
        line(col, label(t["audit_note"], "muted"), None, self.check_btn)
        self.checks = Table([t["check"], t["state"], t["details"]])
        self.checks.setMinimumHeight(232)
        self.checks.selectionModel().selectionChanged.connect(self.audit_detail)
        col.addWidget(self.checks, 2)
        col.addWidget(label(t["advice"], "section"))
        self.notes = QPlainTextEdit()
        self.notes.setReadOnly(True)
        col.addWidget(self.notes, 2)

    def check(self, full):
        if "audit" in self.jobs:
            return
        self.check_btn.setEnabled(False)
        self.check_btn.setText(self.t["working"])
        self.submit(
            "audit",
            lambda: audit.collect(full),
            lambda data: self.show_audit(data, full),
        )

    def show_audit(self, data, full):
        t = self.t
        changes = audit.transitions(self.history, data)
        for key, action, message, notify in changes:
            self.record(t[key], t[action] + " · " + message, notify, refresh=False)
        if changes:
            self.load_events()
        if full:
            self.audit_rows = audit.findings(data)
            self.history.save("audit", platform.node(), self.audit_rows)
            self.record(t["audit"], t["ok"] + " · " + platform.node())
            if self.stack.currentIndex() == 4:
                self.load_history()
        else:
            previous = {r["check"]: r for r in self.audit_rows}
            self.audit_rows = [
                r if r["check"] in data else previous.get(r["check"], r)
                for r in audit.findings(data)
            ]
        index = (self.checks.selected() or [0])[0]
        self.checks.fill(
            (t[r["check"]], t[r["status"]], r["detail"].split("\n")[0])
            for r in self.audit_rows
        )
        self.checks.selectRow(index)

    def audit_detail(self):
        selected = self.checks.selected()
        if selected:
            r = self.audit_rows[selected[0]]
            self.notes.setPlainText(self.t["tip_" + r["check"]] + "\n\n" + r["detail"])

    def build_scan(self, col):
        t = self.t
        panel, box = card()
        inputs = QGridLayout()
        self.fields = []
        for i, (key, default) in enumerate(
            zip(
                ("host", "first_port", "last_port", "timeout", "workers"),
                ("127.0.0.1", "1", "1024", "2", "20"),
            )
        ):
            entry = QLineEdit(default)
            entry.setAccessibleName(t[key])
            entry.setMinimumWidth(75)
            self.fields.append(entry)
            inputs.addWidget(label(t[key], "muted"), 0, i)
            inputs.addWidget(entry, 1, i)
        inputs.setColumnStretch(0, 2)
        box.addLayout(inputs)
        self.scan_button = button(t["start"], self.toggle_scan, "primary")
        self.open_btn = button(t["open_report"], self.open_json)
        self.export_btn = button(t["export"], self.save_scan)
        self.clear_btn = button(t["clear"], self.clear_scan)
        self.export_btn.setEnabled(False)
        line(
            box, self.scan_button, None, self.open_btn, self.clear_btn, self.export_btn
        )
        col.addWidget(panel)
        self.progress = QProgressBar()
        self.progress.setFixedHeight(6)
        self.progress.setTextVisible(False)
        self.progress.setValue(0)
        col.addWidget(self.progress)
        self.summary = label(t["ready"], "muted")
        self.summary.setWordWrap(True)
        col.addWidget(self.summary)
        self.result_table = Table(
            [t[k] for k in ("host", "port", "state", "response_time", "details")]
        )
        col.addWidget(self.result_table, 1)

    def toggle_scan(self):
        if "scan" in self.jobs:
            self.cancel.set()
            self.scan_button.setEnabled(False)
            self.summary.setText(self.t["cancelling"])
            return
        try:
            values = parse_scan_options(
                *(field.text() for field in self.fields),
                language=self.settings.language,
            )
        except ValueError as exc:
            QMessageBox.warning(self, self.t["invalid_settings"], str(exc))
            return
        target, start, end, timeout, workers = values
        if (
            QMessageBox.question(
                self, self.t["confirm_title"], self.t["confirm"].format(target=target)
            )
            != QMessageBox.Yes
        ):
            return
        self.clear_scan()
        self.cancel = threading.Event()
        self.scan_button.setText(self.t["cancel"])
        self.summary.setText(self.t["scanning"].format(target=target))
        for widget in (*self.fields, self.open_btn, self.clear_btn):
            widget.setEnabled(False)

        def run():
            addresses = resolve_addresses(target)
            self.inbox.put(("total", None, len(addresses) * (end - start + 1)))
            for address in addresses:
                if self.cancel.is_set():
                    break
                scan_ports(
                    address,
                    start,
                    end,
                    timeout=timeout,
                    max_workers=workers,
                    cancel_event=self.cancel,
                    progress_callback=lambda r: self.inbox.put(("row", None, r)),
                )
            return target

        self.submit("scan", run, self.finish_scan)

    def clear_scan(self):
        self.scan_rows = []
        self.total = 0
        self.progress.setValue(0)
        self.result_table.fill([])
        self.summary.setText(self.t["ready"])
        self.export_btn.setEnabled(False)

    def render_scan(self):
        t = self.t
        counts = Counter(item.state.value for item in self.scan_rows)
        self.result_table.fill(
            (
                x.host,
                x.port,
                t["state_" + x.state.value],
                f"{x.response_time:.3f} s" if x.response_time is not None else "",
                x.service or x.error or "",
            )
            for x in self.scan_rows
        )
        self.summary.setText(
            "   ·   ".join(
                [f"{t['scanned']} {len(self.scan_rows)}/{self.total}"]
                + [
                    f"{t[key]} {counts[key]}"
                    for key in ("open", "closed", "filtered", "error")
                ]
            )
        )
        self.progress.setValue(
            int(100 * len(self.scan_rows) / self.total) if self.total else 0
        )

    def finish_scan(self, target):
        self.render_scan()
        if self.cancel.is_set():
            msg = self.t["cancelled"].format(
                completed=len(self.scan_rows), total=self.total
            )
            self.summary.setText(msg)
            target += " · " + msg
        self.history.save(
            "scan", target, [reports.scan_record(x) for x in self.scan_rows]
        )
        self.record(self.t["scan"], target)
        if self.stack.currentIndex() == 4:
            self.load_history()

    def open_json(self):
        path, _ = QFileDialog.getOpenFileName(
            self, self.t["open_report"], "", "JSON (*.json)"
        )
        if not path:
            return

        def loaded(rows):
            self.scan_rows = rows
            self.total = len(rows)
            self.render_scan()
            self.history.save(
                "scan", Path(path).name, [reports.scan_record(x) for x in rows]
            )
            self.record(self.t["open_report"], Path(path).name)

        for widget in (
            self.open_btn,
            self.scan_button,
            self.export_btn,
            self.clear_btn,
        ):
            widget.setEnabled(False)
        self.submit("import", lambda: reports.load_results(path), loaded)

    def save_scan(self):
        self.export("scan", [reports.scan_record(x) for x in self.scan_rows])

    def build_history(self, col):
        t = self.t
        line(
            col,
            button(t["view"], self.view_saved),
            button(t["compare"], self.compare_saved),
            None,
            button(t["export"], self.export_saved, "primary"),
        )
        col.addWidget(label(t["choose"], "muted"))
        self.records = Table([t["when"], t["type"], t["report_title"]], True)
        self.records.doubleClicked.connect(lambda *_: self.view_saved())
        col.addWidget(self.records)
        self.saved = []

    def load_history(self):
        self.saved = self.history.list()
        self.records.fill(
            (timestamp(ts), self.t[kind], name) for _, ts, kind, name in self.saved
        )
        if self.saved:
            self.records.selectRow(0)

    def report_dialog(self, title, headers, rows):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(870, 530)
        v = QVBoxLayout(dialog)
        table = Table(headers)
        table.fill(rows)
        v.addWidget(table)
        details = QPlainTextEdit()
        details.setReadOnly(True)
        details.setMaximumHeight(160)

        def selected():
            if table.selected():
                values = rows[table.selected()[0]]
                details.setPlainText(
                    "\n".join(f"{h}   {value}" for h, value in zip(headers, values))
                )

        table.selectionModel().selectionChanged.connect(selected)
        v.addWidget(details)
        if rows:
            table.selectRow(0)
        dialog.exec()

    def selected_report(self):
        indexes = self.records.selected()
        if len(indexes) != 1:
            self.status.setText(
                self.t["empty"] if not self.saved else self.t["view"] + " · 1"
            )
            return None
        return self.history.get(self.saved[indexes[0]][0])

    def view_saved(self):
        item = self.selected_report()
        if item:
            kind, rows = item
            keys = reports.FIELDS if kind == "scan" else ("check", "status", "detail")
            display = [
                [
                    self.t.get(r[k], r[k])
                    if k in ("check", "status")
                    else r[k]
                    if r[k] is not None
                    else ""
                    for k in keys
                ]
                for r in rows
            ]
            self.report_dialog(self.t[kind], keys, display)

    def compare_saved(self):
        ids = sorted(self.saved[index][0] for index in self.records.selected())
        if len(ids) != 2:
            self.status.setText(self.t["choose"])
            return
        first, second = [self.history.get(key) for key in ids]
        if first[0] != second[0]:
            self.status.setText(self.t["choose"])
            return
        changes = compare(first[0], first[1], second[1])
        if changes:
            self.report_dialog(
                self.t["compare"],
                [self.t[k] for k in ("check", "before", "after")],
                changes,
            )
        else:
            self.status.setText(self.t["same"])

    def export_saved(self):
        item = self.selected_report()
        if item:
            self.export(*item)

    def export(self, kind, rows):
        formats = ";;".join(f"{fmt.upper()} (*.{fmt})" for fmt in reports.FORMATS)
        path, choice = QFileDialog.getSaveFileName(
            self, self.t["export"], "netguard-" + kind, formats
        )
        if not path:
            return
        fmt = Path(path).suffix.lower().lstrip(".")
        if fmt not in reports.FORMATS:
            fmt = choice.split()[0].lower()
            path += "." + fmt
            if (
                Path(path).exists()
                and QMessageBox.question(self, self.t["export"], path + " ?")
                != QMessageBox.Yes
            ):
                return
        if kind == "scan":
            reports.export_results(path, fmt, [reports.parse_row(row) for row in rows])
        else:
            reports.export_table(
                path, fmt, "Local security audit", ("check", "status", "detail"), rows
            )
        self.status.setText(self.t["saved"].format(name=Path(path).name))

    def build_events(self, col):
        self.events = Table([self.t[k] for k in ("when", "type", "message")])
        col.addWidget(self.events)
        self.load_events()

    def load_events(self):
        rows = [(timestamp(ts), key, msg) for ts, key, msg in self.history.events()]
        self.events.fill(rows)
        self.recent.fill(rows[:5])

    def record(self, category, message, notify=False, refresh=True):
        self.history.event(category, message)
        if refresh:
            self.load_events()
        if notify and self.settings.notifications and self.tray.isVisible():
            self.tray.showMessage(
                "NetGuard · " + category, message, QSystemTrayIcon.Information, 8000
            )

    def build_prefs(self, col):
        t = self.t
        panel, v = card()
        form = QFormLayout()
        form.setSpacing(16)
        self.theme = QComboBox()
        self.theme.addItems([t["dark"], t["light"]])
        self.theme.setCurrentIndex(int(self.settings.theme == "light"))
        self.lang = QComboBox()
        self.lang.addItems(list(LANGUAGES))
        self.lang.setCurrentIndex(
            list(LANGUAGES.values()).index(self.settings.language)
        )
        self.interval = QSpinBox()
        self.interval.setRange(1, 30)
        self.interval.setValue(self.settings.interval)
        self.days = QSpinBox()
        self.days.setRange(1, 3650)
        self.days.setValue(self.settings.retention)
        self.notify = QCheckBox()
        self.notify.setChecked(self.settings.notifications)
        for key, widget in (
            ("theme", self.theme),
            ("language", self.lang),
            ("interval", self.interval),
            ("retention", self.days),
            ("notify", self.notify),
        ):
            form.addRow(label(t[key]), widget)
        v.addLayout(form)
        v.addSpacing(10)
        line(
            v,
            label(t["restart"], "muted"),
            None,
            button(t["apply"], self.save_settings, "primary"),
        )
        col.addWidget(panel)
        if not QSystemTrayIcon.isSystemTrayAvailable():
            col.addWidget(label(t["notray"], "muted"))
        path = label(str(self.folder), "muted")
        path.setWordWrap(True)
        path.setTextInteractionFlags(Qt.TextSelectableByMouse)
        col.addWidget(path)
        col.addStretch()

    def save_settings(self):
        settings = Settings(
            ("dark", "light")[self.theme.currentIndex()],
            LANGUAGES[self.lang.currentText()],
            self.interval.value(),
            self.days.value(),
            self.notify.isChecked(),
        )
        settings.save(self.folder / "settings.toml")
        self.settings = settings
        self.apply_theme()
        self.refresh.setInterval(settings.interval * 1000)
        self.prune()
        self.status.setText(self.t["ok"])

    def prune(self):
        self.history.prune(self.settings.retention)
        self.load_history()
        self.load_events()

    def submit(self, name, fn, callback):
        if name in self.jobs:
            return
        self.jobs.add(name)

        def worker():
            try:
                result = fn()
            except Exception as exc:
                log.exception("Worker failed: %s", name)
                self.inbox.put((name, None, exc))
            else:
                self.inbox.put((name, callback, result))

        threading.Thread(target=worker, daemon=True, name=name).start()

    def pump(self):
        changed = False
        for _ in range(500):
            try:
                key, callback, value = self.inbox.get_nowait()
            except queue.Empty:
                break
            if key == "row":
                self.scan_rows.append(value)
                changed = True
                continue
            if key == "total":
                self.total = value
                continue
            self.jobs.discard(key)
            if key == "audit":
                self.check_btn.setText(self.t["run"])
                self.check_btn.setEnabled(True)
            if key == "scan":
                changed = False
            try:
                if callback is None:
                    self.status.setText(f"{key} · {value}")
                    if key == "scan":
                        self.render_scan()
                        self.summary.setText(self.t["scan_failed"])
                    self.record(self.t["error"], f"{key} · {type(value).__name__}")
                else:
                    callback(value)
            finally:
                if key in ("scan", "import"):
                    self.scan_button.setText(self.t["start"])
                    for widget in (
                        *self.fields,
                        self.scan_button,
                        self.open_btn,
                        self.clear_btn,
                    ):
                        widget.setEnabled(True)
                    self.export_btn.setEnabled(bool(self.scan_rows))
        if changed:
            self.render_scan()

    def closeEvent(self, event):
        self.cancel.set()
        for timer in (self.tick, self.refresh, self.cleanup, self.security):
            timer.stop()
        self.tray.hide()
        self.history.close()
        super().closeEvent(event)


def main():
    folder = data_dir()
    app = QApplication(sys.argv)
    app.setApplicationName("NetGuard")
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI" if sys.platform == "win32" else "DejaVu Sans", 10))

    def fail(kind, error, trace):
        log.error("Application error", exc_info=(kind, error, trace))
        message = QMessageBox()
        message.setTextFormat(Qt.PlainText)
        message.setWindowTitle("NetGuard")
        message.setText(f"{kind.__name__}: {error}")
        message.exec()

    sys.excepthook = fail
    setup_logs(folder)
    window = NetGuardWindow(folder)
    window.show()
    log.info("Started %s", __version__)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
