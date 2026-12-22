import math
import queue
import threading
from collections import Counter
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from . import __version__
from .reports import FORMATS, export_results, load_results
from .scanner.host_resolver import resolve_addresses
from .scanner.port_scanner import scan_ports

LANGUAGES = {
    "Українська": "uk",
    "English": "en",
    "Deutsch": "de",
    "Русский": "ru",
}

TEXTS = {
    "uk": {
        "open_report": "Відкрити JSON",
        "save_report": "Зберегти",
        "loading": "Відкриваю звіт…",
        "saving": "Зберігаю звіт…",
        "loaded": "Завантажено {total} записів із файлу {name}",
        "saved": "Звіт збережено у файлі {name}",
        "load_failed": "Не вдалося відкрити звіт",
        "save_failed": "Не вдалося зберегти звіт",
        "title": "NetGuard",
        "subtitle": f"TCP-СКАНЕР ПОРТІВ · ВЕРСІЯ {__version__}",
        "language": "Мова",
        "target": "Ціль",
        "host": "Хост",
        "target_hint": "Введи одну видану IP-адресу або домен.",
        "settings": "Параметри сканування",
        "first_port": "Перший порт",
        "last_port": "Останній порт",
        "timeout": "Таймаут (секунди)",
        "workers": "Потоки (1–200)",
        "start": "Почати сканування",
        "cancel": "Скасувати",
        "cancelling": "Зупиняю сканування…",
        "cancelled": "Скасовано: отримано {completed} із {total} результатів.",
        "clear": "Очистити",
        "scanned": "Перевірено",
        "open": "Відкриті",
        "closed": "Закриті",
        "filtered": "Фільтровані",
        "error": "Помилки",
        "results": "Результати портів",
        "port": "Порт",
        "state": "Стан",
        "response_time": "Час відповіді",
        "details": "Деталі",
        "ready": "Готово",
        "scanning": "Сканування {target}…",
        "finished": (
            "Завершено: {total}; відкриті — {open}, закриті — {closed}, "
            "фільтровані — {filtered}, помилки — {error}."
        ),
        "scan_failed": "Помилка сканування",
        "invalid_settings": "Некоректні параметри",
        "invalid_target": "Введи одну IP-адресу або домен, не список чи підмережу.",
        "invalid_numbers": "Порти й потоки мають бути цілими числами; таймаут — числом.",
        "invalid_range": "Діапазон портів має бути від 1 до 65535.",
        "invalid_timeout": "Таймаут має бути додатним скінченним числом.",
        "invalid_workers": "Кількість потоків має бути від 1 до 200.",
        "confirm_title": "Дозвіл на сканування",
        "confirm": "Підтверди, що маєш дозвіл сканувати {target}.",
        "state_open": "ВІДКРИТИЙ",
        "state_closed": "ЗАКРИТИЙ",
        "state_filtered": "ФІЛЬТРОВАНИЙ",
        "state_error": "ПОМИЛКА",
    },
    "en": {
        "open_report": "Open JSON",
        "save_report": "Save",
        "loading": "Opening report…",
        "saving": "Saving report…",
        "loaded": "Loaded {total} records from {name}",
        "saved": "Saved report to {name}",
        "load_failed": "Could not open report",
        "save_failed": "Could not save report",
        "title": "NetGuard",
        "subtitle": f"TCP PORT SCANNER · VERSION {__version__}",
        "language": "Language",
        "target": "Target",
        "host": "Host",
        "target_hint": "Enter one assigned IP address or domain.",
        "settings": "Scan settings",
        "first_port": "First port",
        "last_port": "Last port",
        "timeout": "Timeout (seconds)",
        "workers": "Workers (1–200)",
        "start": "Start scan",
        "cancel": "Cancel",
        "cancelling": "Stopping scan…",
        "cancelled": "Cancelled: received {completed} of {total} results.",
        "clear": "Clear",
        "scanned": "Scanned",
        "open": "Open",
        "closed": "Closed",
        "filtered": "Filtered",
        "error": "Errors",
        "results": "Port results",
        "port": "Port",
        "state": "State",
        "response_time": "Response time",
        "details": "Details",
        "ready": "Ready",
        "scanning": "Scanning {target}…",
        "finished": (
            "Finished: {total}; open — {open}, closed — {closed}, "
            "filtered — {filtered}, errors — {error}."
        ),
        "scan_failed": "Scan failed",
        "invalid_settings": "Invalid settings",
        "invalid_target": "Enter one IP address or domain, not a list or subnet.",
        "invalid_numbers": "Ports and workers must be whole numbers; timeout must be numeric.",
        "invalid_range": "Port range must be between 1 and 65535.",
        "invalid_timeout": "Timeout must be a positive, finite number.",
        "invalid_workers": "Workers must be between 1 and 200.",
        "confirm_title": "Scan authorization",
        "confirm": "Confirm that you have permission to scan {target}.",
        "state_open": "OPEN",
        "state_closed": "CLOSED",
        "state_filtered": "FILTERED",
        "state_error": "ERROR",
    },
    "de": {
        "open_report": "JSON öffnen",
        "save_report": "Speichern",
        "loading": "Bericht wird geöffnet…",
        "saving": "Bericht wird gespeichert…",
        "loaded": "{total} Einträge aus {name} geladen",
        "saved": "Bericht in {name} gespeichert",
        "load_failed": "Fehler beim Öffnen",
        "save_failed": "Fehler beim Speichern",
        "title": "NetGuard",
        "subtitle": f"TCP-PORTSCANNER · VERSION {__version__}",
        "language": "Sprache",
        "target": "Ziel",
        "host": "Host",
        "target_hint": "Gib eine zugewiesene IP-Adresse oder Domain ein.",
        "settings": "Scan-Einstellungen",
        "first_port": "Erster Port",
        "last_port": "Letzter Port",
        "timeout": "Zeitlimit (Sekunden)",
        "workers": "Threads (1–200)",
        "start": "Scan starten",
        "cancel": "Abbrechen",
        "cancelling": "Scan wird angehalten…",
        "cancelled": "Abgebrochen: {completed} von {total} Ergebnissen erhalten.",
        "clear": "Leeren",
        "scanned": "Geprüft",
        "open": "Offen",
        "closed": "Geschlossen",
        "filtered": "Gefiltert",
        "error": "Fehler",
        "results": "Port-Ergebnisse",
        "port": "Port",
        "state": "Status",
        "response_time": "Antwortzeit",
        "details": "Details",
        "ready": "Bereit",
        "scanning": "{target} wird gescannt…",
        "finished": (
            "Abgeschlossen: {total}; offen — {open}, geschlossen — {closed}, "
            "gefiltert — {filtered}, Fehler — {error}."
        ),
        "scan_failed": "Scan fehlgeschlagen",
        "invalid_settings": "Ungültige Einstellungen",
        "invalid_target": "Gib eine einzelne IP-Adresse oder Domain ein, keine Liste oder Subnetz.",
        "invalid_numbers": "Ports und Threads müssen Ganzzahlen sein; das Zeitlimit muss numerisch sein.",
        "invalid_range": "Der Portbereich muss zwischen 1 und 65535 liegen.",
        "invalid_timeout": "Das Zeitlimit muss eine positive, endliche Zahl sein.",
        "invalid_workers": "Die Thread-Anzahl muss zwischen 1 und 200 liegen.",
        "confirm_title": "Scan-Berechtigung",
        "confirm": "Bestätige, dass du {target} scannen darfst.",
        "state_open": "OFFEN",
        "state_closed": "GESCHLOSSEN",
        "state_filtered": "GEFILTERT",
        "state_error": "FEHLER",
    },
    "ru": {
        "open_report": "Открыть JSON",
        "save_report": "Сохранить",
        "loading": "Открываю отчёт…",
        "saving": "Сохраняю отчёт…",
        "loaded": "Загружено {total} записей из файла {name}",
        "saved": "Отчёт сохранён в файле {name}",
        "load_failed": "Не удалось открыть отчёт",
        "save_failed": "Не удалось сохранить отчёт",
        "title": "NetGuard",
        "subtitle": f"TCP-СКАНЕР ПОРТОВ · ВЕРСИЯ {__version__}",
        "language": "Язык",
        "target": "Цель",
        "host": "Хост",
        "target_hint": "Введи один выданный IP-адрес или домен.",
        "settings": "Параметры сканирования",
        "first_port": "Первый порт",
        "last_port": "Последний порт",
        "timeout": "Таймаут (секунды)",
        "workers": "Потоки (1–200)",
        "start": "Начать сканирование",
        "cancel": "Отмена",
        "cancelling": "Останавливаю сканирование…",
        "cancelled": "Отменено: получено {completed} из {total} результатов.",
        "clear": "Очистить",
        "scanned": "Проверено",
        "open": "Открыты",
        "closed": "Закрыты",
        "filtered": "Фильтруются",
        "error": "Ошибки",
        "results": "Результаты портов",
        "port": "Порт",
        "state": "Состояние",
        "response_time": "Время ответа",
        "details": "Детали",
        "ready": "Готово",
        "scanning": "Сканирование {target}…",
        "finished": (
            "Готово: {total}; открытых — {open}, закрытых — {closed}, "
            "фильтруемых — {filtered}, ошибок — {error}."
        ),
        "scan_failed": "Ошибка сканирования",
        "invalid_settings": "Некорректные параметры",
        "invalid_target": "Введи один IP-адрес или домен, не список и не подсеть.",
        "invalid_numbers": "Порты и потоки должны быть целыми числами; таймаут — числом.",
        "invalid_range": "Диапазон портов должен быть от 1 до 65535.",
        "invalid_timeout": "Таймаут должен быть положительным конечным числом.",
        "invalid_workers": "Количество потоков должно быть от 1 до 200.",
        "confirm_title": "Разрешение на сканирование",
        "confirm": "Подтверди, что у тебя есть разрешение сканировать {target}.",
        "state_open": "ОТКРЫТ",
        "state_closed": "ЗАКРЫТ",
        "state_filtered": "ФИЛЬТРУЕТСЯ",
        "state_error": "ОШИБКА",
    },
}


def parse_scan_options(
    target_text: str,
    start_port_text: str,
    end_port_text: str,
    timeout_text: str,
    workers_text: str,
    language: str = "uk",
) -> tuple[str, int, int, float, int]:
    text = TEXTS[language]
    target = target_text.strip()

    if (
        not target
        or any(character.isspace() for character in target)
        or "/" in target
        or "," in target
    ):
        raise ValueError(text["invalid_target"])

    try:
        start_port = int(start_port_text)
        end_port = int(end_port_text)
        timeout = float(timeout_text)
        workers = int(workers_text)
    except ValueError as exc:
        raise ValueError(text["invalid_numbers"]) from exc

    if not (1 <= start_port <= end_port <= 65535):
        raise ValueError(text["invalid_range"])

    if not math.isfinite(timeout) or timeout <= 0:
        raise ValueError(text["invalid_timeout"])

    if not (1 <= workers <= 200):
        raise ValueError(text["invalid_workers"])

    return target, start_port, end_port, timeout, workers


class NetGuardWindow:


    def __init__(self, root):
        self.root = root
        self.root.title(f"NetGuard {__version__}")
        self.root.geometry("1100x760")
        self.root.minsize(850, 620)

        self.events = queue.Queue()
        self.report_rows = []
        self.report_busy = False
        self.status_key = "ready"
        self.status_args = {}

        self.metric_values = {}
        self.metric_labels = {}
        self.field_labels = {}

        self.scan_active = False
        self.cancel_event = None
        self.total_attempts = 0
        self.completed_attempts = 0
        self.state_counts = Counter()

        self._build_window()
        self._apply_language()
        self.root.after(100, self._poll_events)


    def _locale(self):
        return LANGUAGES.get(self.language_picker.get(), "uk")


    def _t(self, key, **values):
        return TEXTS[self._locale()][key].format(**values)


    def _set_status(self, key, **values):
        self.status_key = key
        self.status_args = values
        self.status_label.configure(text=self._t(key, **values))


    def _build_window(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        self.main = ctk.CTkFrame(
            self.root,
            fg_color="#f3f6fb",
            corner_radius=0,
        )
        self.main.grid(row=0, column=0, sticky="nsew", padx=22, pady=20)
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(5, weight=1)

        header = ctk.CTkFrame(self.main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 18))
        header.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(family="Segoe UI", size=28, weight="bold"),
            text_color="#162033",
        )
        self.title_label.grid(row=0, column=0, sticky="w")

        self.subtitle_label = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(family="Segoe UI", size=10, weight="bold"),
            text_color="#718096",
        )
        self.subtitle_label.grid(row=1, column=0, sticky="w", pady=(3, 0))

        self.language_label = ctk.CTkLabel(
            header,
            text="",
            text_color="#526176",
            font=ctk.CTkFont(size=11),
        )
        self.language_label.grid(row=0, column=1, padx=(10, 8), sticky="e")

        self.language_picker = ctk.CTkComboBox(
            header,
            values=list(LANGUAGES),
            width=150,
            state="readonly",
            command=self._on_language_change,
            corner_radius=8,
        )
        self.language_picker.set("Українська")
        self.language_picker.grid(row=0, column=2, sticky="e")

        self._build_target_card()
        self._build_settings_card()
        self._build_controls()
        self._build_metrics()
        self._build_results()

        self.status_label = ctk.CTkLabel(
            self.main,
            text="",
            anchor="w",
            text_color="#667085",
            font=ctk.CTkFont(size=11),
        )
        self.status_label.grid(row=6, column=0, sticky="ew", pady=(10, 0))


    def _card(self, parent, **grid_options):
        card = ctk.CTkFrame(
            parent,
            fg_color="#ffffff",
            corner_radius=12,
            border_width=1,
            border_color="#e3e9f2",
        )
        card.grid(**grid_options)
        return card


    def _build_target_card(self):
        card = self._card(
            self.main,
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 12),
        )
        card.grid_columnconfigure(0, weight=1)

        self.target_label = ctk.CTkLabel(
            card,
            text="",
            text_color="#526176",
            font=ctk.CTkFont(size=11, weight="bold"),
        )
        self.target_label.grid(row=0, column=0, sticky="w", padx=16, pady=(13, 2))

        self.target_entry = ctk.CTkEntry(
            card,
            height=40,
            placeholder_text="192.168.1.10",
            corner_radius=8,
            border_color="#d7dfeb",
        )
        self.target_entry.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=16,
            pady=(4, 2),
        )

        self.target_hint = ctk.CTkLabel(
            card,
            text="",
            text_color="#8792a2",
            font=ctk.CTkFont(size=10),
        )
        self.target_hint.grid(row=2, column=0, sticky="w", padx=16, pady=(2, 13))


    def _build_settings_card(self):
        card = self._card(
            self.main,
            row=2,
            column=0,
            sticky="ew",
            pady=(0, 12),
        )

        for column in range(4):
            card.grid_columnconfigure(column, weight=1)

        self.settings_label = ctk.CTkLabel(
            card,
            text="",
            text_color="#162033",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.settings_label.grid(
            row=0,
            column=0,
            columnspan=4,
            sticky="w",
            padx=16,
            pady=(13, 8),
        )

        self._add_field(card, "first_port", "1", 0)
        self._add_field(card, "last_port", "1024", 1)
        self._add_field(card, "timeout", "2.0", 2)
        self._add_field(card, "workers", "20", 3)


    def _add_field(self, parent, key, default, column):
        label = ctk.CTkLabel(
            parent,
            text="",
            text_color="#667085",
            font=ctk.CTkFont(size=10),
        )
        label.grid(row=1, column=column, sticky="w", padx=16)
        self.field_labels[key] = label

        entry = ctk.CTkEntry(
            parent,
            height=38,
            corner_radius=8,
            border_color="#d7dfeb",
        )
        entry.insert(0, default)
        entry.grid(
            row=2,
            column=column,
            sticky="ew",
            padx=16,
            pady=(4, 15),
        )

        setattr(self, f"{key}_entry", entry)


    def _build_controls(self):
        controls = ctk.CTkFrame(self.main, fg_color="transparent")
        controls.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        controls.grid_columnconfigure(2, weight=1)

        self.scan_button = ctk.CTkButton(
            controls,
            text="",
            height=40,
            width=180,
            corner_radius=9,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._start_scan,
        )
        self.scan_button.grid(row=0, column=0, sticky="w")

        self.clear_button = ctk.CTkButton(
            controls,
            text="",
            height=40,
            width=110,
            corner_radius=9,
            fg_color="#ffffff",
            hover_color="#edf2f7",
            text_color="#344054",
            border_width=1,
            border_color="#d7dfeb",
            command=self._clear_results,
        )
        self.clear_button.grid(row=0, column=1, sticky="w", padx=(8, 0))

        self.progress = ctk.CTkProgressBar(
            controls,
            width=190,
            height=8,
            corner_radius=5,
            progress_color="#2563eb",
        )
        self.progress.grid(row=0, column=2, sticky="e")
        self.progress.set(0)


    def _build_metrics(self):
        row = ctk.CTkFrame(self.main, fg_color="transparent")
        row.grid(row=4, column=0, sticky="ew", pady=(0, 12))

        metrics = (
            ("scanned", "#172033"),
            ("open", "#138a5b"),
            ("closed", "#c2414b"),
            ("filtered", "#b76e00"),
            ("error", "#667085"),
        )

        for column, (key, color) in enumerate(metrics):
            row.grid_columnconfigure(column, weight=1)

            card = ctk.CTkFrame(
                row,
                fg_color="#ffffff",
                corner_radius=11,
                border_width=1,
                border_color="#e3e9f2",
            )
            card.grid(
                row=0,
                column=column,
                sticky="ew",
                padx=(0 if column == 0 else 5, 0 if column == 4 else 5),
            )

            label = ctk.CTkLabel(
                card,
                text="",
                text_color="#718096",
                font=ctk.CTkFont(size=10, weight="bold"),
            )
            label.pack(anchor="w", padx=13, pady=(11, 0))
            self.metric_labels[key] = label

            value = ctk.CTkLabel(
                card,
                text="0",
                text_color=color,
                font=ctk.CTkFont(size=23, weight="bold"),
            )
            value.pack(anchor="w", padx=13, pady=(1, 10))
            self.metric_values[key] = value


    def _build_results(self):
        card = self._card(
            self.main,
            row=5,
            column=0,
            sticky="nsew",
        )
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(1, weight=1)

        self.results_label = ctk.CTkLabel(
            card,
            text="",
            text_color="#162033",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        self.results_label.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(12, 8),
        )

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.grid(row=0, column=0, sticky="e", padx=12, pady=8)
        self.open_button = ctk.CTkButton(
            actions, width=120, text="", command=self._open_report,
            fg_color="#edf2fb", text_color="#204690", hover_color="#dae6fc",
        )
        self.open_button.grid(row=0, column=0, padx=(0, 14))
        self.format_picker = ctk.CTkComboBox(
            actions, values=[name.upper() for name in FORMATS],
            width=90, state="readonly",
        )
        self.format_picker.set("JSON")
        self.format_picker.grid(row=0, column=1, padx=(0, 6))
        self.save_button = ctk.CTkButton(
            actions, width=105, text="", command=self._save_report,
            state="disabled", fg_color="#2563eb", hover_color="#1d4ed8",
        )
        self.save_button.grid(row=0, column=2)

        table_frame = ctk.CTkFrame(card, fg_color="#ffffff", corner_radius=8)
        table_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12),
        )
        table_frame.grid_columnconfigure(0, weight=1)
        table_frame.grid_rowconfigure(0, weight=1)

        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")

        style.configure(
            "NetGuard.Treeview",
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground="#243047",
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 9),
        )
        style.configure(
            "NetGuard.Treeview.Heading",
            background="#f5f7fb",
            foreground="#526176",
            padding=(8, 9),
            font=("Segoe UI", 9, "bold"),
            relief="flat",
        )
        style.map(
            "NetGuard.Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#162033")],
        )

        columns = ("host", "port", "state", "response_time", "details")
        self.results = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="NetGuard.Treeview",
            selectmode="browse",
        )
        self.results.grid(row=0, column=0, sticky="nsew")

        self.results.column("port", width=90, anchor="center", stretch=False)
        self.results.column("host", width=140, anchor="w", stretch=False)
        self.results.column("state", width=150, anchor="center", stretch=False)
        self.results.column(
            "response_time",
            width=150,
            anchor="center",
            stretch=False,
        )
        self.results.column("details", width=420, anchor="w")

        self.results.tag_configure("open", foreground="#138a5b")
        self.results.tag_configure("closed", foreground="#c2414b")
        self.results.tag_configure("filtered", foreground="#b76e00")
        self.results.tag_configure("error", foreground="#667085")

        scrollbar = ctk.CTkScrollbar(
            table_frame,
            orientation="vertical",
            command=self.results.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns", padx=(4, 0))
        self.results.configure(yscrollcommand=scrollbar.set)


    def _on_language_change(self, _choice=None):
        self._apply_language()
        for row, result in zip(self.results.get_children(), self.report_rows):
            self.results.set(row, "state", self._t(f"state_{result.state.value}"))


    def _apply_language(self):
        text = TEXTS[self._locale()]
        self.root.title(f"{text['title']} {__version__}")

        self.title_label.configure(text=text["title"])
        self.subtitle_label.configure(text=text["subtitle"])
        self.language_label.configure(text=text["language"])
        self.target_label.configure(text=text["target"])
        self.target_hint.configure(text=text["target_hint"])
        self.settings_label.configure(text=text["settings"])
        if self.scan_active:
            self.scan_button.configure(text=text["cancel"], command=self._cancel_scan)
        else:
            self.scan_button.configure(text=text["start"], command=self._start_scan)
        self.clear_button.configure(text=text["clear"])
        self.results_label.configure(text=text["results"])
        self.open_button.configure(text=text["open_report"])
        self.save_button.configure(text=text["save_report"])

        for key, label in self.field_labels.items():
            label.configure(text=text[key])

        for key, label in self.metric_labels.items():
            label.configure(text=text[key])

        self.results.heading("port", text=text["port"])
        self.results.heading("host", text=text["host"])
        self.results.heading("state", text=text["state"])
        self.results.heading("response_time", text=text["response_time"])
        self.results.heading("details", text=text["details"])

        self._set_status(self.status_key, **self.status_args)


    def _start_scan(self):
        language = self._locale()

        try:
            target, start, end, timeout, workers = parse_scan_options(
                self.target_entry.get(),
                self.first_port_entry.get(),
                self.last_port_entry.get(),
                self.timeout_entry.get(),
                self.workers_entry.get(),
                language=language,
            )
        except ValueError as exc:
            messagebox.showerror(
                self._t("invalid_settings"),
                str(exc),
                parent=self.root,
            )
            return

        if not messagebox.askyesno(
            self._t("confirm_title"),
            self._t("confirm", target=target),
            parent=self.root,
        ):
            return

        self._clear_results()
        self.scan_active = True
        self.cancel_event = threading.Event()
        self._update_report_controls()

        self.scan_button.configure(
            state="normal",
            text=self._t("cancel"),
            command=self._cancel_scan,
        )
        self._set_status("scanning", target=target)

        thread = threading.Thread(
            target=self._scan_in_background,
            args=(
                target,
                start,
                end,
                timeout,
                workers,
                self.cancel_event,
            ),
            daemon=True,
        )
        thread.start()


    def _cancel_scan(self):
        if self.cancel_event is None:
            return

        self.cancel_event.set()
        self.scan_button.configure(state="disabled")
        self._set_status("cancelling")


    def _scan_in_background(
        self,
        target,
        start,
        end,
        timeout,
        workers,
        cancel_event,
    ):
        try:
            addresses = resolve_addresses(target)
            total = len(addresses) * (end - start + 1)
            self.events.put(("total", total))

            for address in addresses:
                if cancel_event.is_set():
                    break

                scan_ports(
                    address,
                    start,
                    end,
                    timeout=timeout,
                    max_workers=workers,
                    cancel_event=cancel_event,
                    progress_callback=lambda result: self.events.put(
                        ("result", result)
                    ),
                )
        except Exception as exc:
            self.events.put(("error", f"{type(exc).__name__}: {exc}"))
        else:
            self.events.put(("done", cancel_event.is_set()))



    def _insert_row(self, result):
        text = TEXTS[self._locale()]
        state = result.state.value
        response_time = (
            f"{result.response_time:.3f} s"
            if result.response_time is not None
            else "—"
        )
        details = result.service or result.error or ""

        self.results.insert(
            "",
            "end",
            values=(
                result.host,
                result.port,
                text[f"state_{state}"],
                response_time,
                details,
            ),
            tags=(state,),
        )

        self.report_rows.append(result)
        self.completed_attempts += 1
        self.state_counts[state] += 1

    def _add_result(self, result):
        self._insert_row(result)
        self._update_metrics()

    def _update_metrics(self):
        self.metric_values["scanned"].configure(
            text=str(self.completed_attempts)
        )

        for item_state in ("open", "closed", "filtered", "error"):
            self.metric_values[item_state].configure(
                text=str(self.state_counts.get(item_state, 0))
            )

        if self.total_attempts:
            self.progress.set(
                self.completed_attempts / self.total_attempts
            )


    def _restore_scan_controls(self):
        self.scan_active = False
        self.cancel_event = None
        self.scan_button.configure(
            state="normal",
            text=self._t("start"),
            command=self._start_scan,
        )
        self._update_report_controls()


    def _finish_scan(self, cancelled):
        self._restore_scan_controls()

        if cancelled:
            self._set_status(
                "cancelled",
                completed=self.completed_attempts,
                total=self.total_attempts,
            )
            return

        self.progress.set(1)
        self._set_status(
            "finished",
            total=self.completed_attempts,
            open=self.state_counts.get("open", 0),
            closed=self.state_counts.get("closed", 0),
            filtered=self.state_counts.get("filtered", 0),
            error=self.state_counts.get("error", 0),
        )


    def _poll_events(self):
        processed = 0

        while processed < 300:
            try:
                event, payload = self.events.get_nowait()
            except queue.Empty:
                break

            if event == "loaded":
                name, rows = payload
                self._clear_results()
                self.total_attempts = len(rows)
                self._set_status("loading")
                self._render_report(name, rows)
            elif event == "saved":
                self._finish_report("saved", name=payload)
            elif event in ("load_failed", "save_failed"):
                self._finish_report(event)
                messagebox.showerror(self._t(event), str(payload), parent=self.root)
            elif event == "total":
                self.total_attempts = payload
            elif event == "result":
                self._add_result(payload)
            elif event == "done":
                self._finish_scan(cancelled=payload)
            elif event == "error":
                self._restore_scan_controls()
                self._set_status("scan_failed")
                messagebox.showerror(
                    self._t("scan_failed"),
                    str(payload),
                    parent=self.root,
                )

            processed += 1

        delay = 1 if processed == 300 else 100
        self.root.after(delay, self._poll_events)


    def _update_report_controls(self):
        busy = self.scan_active or self.report_busy
        state = "disabled" if busy else "normal"
        self.open_button.configure(state=state)
        self.clear_button.configure(state=state)
        self.save_button.configure(state=state if self.report_rows else "disabled")
        self.format_picker.configure(state="disabled" if busy else "readonly")
        if not self.scan_active:
            self.scan_button.configure(state=state)

    def _open_report(self):
        path = filedialog.askopenfilename(
            parent=self.root, title=self._t("open_report"), filetypes=[("JSON", "*.json")]
        )
        if path:
            self._start_report_job(Path(path))

    def _save_report(self):
        if not self.report_rows:
            return
        fmt = self.format_picker.get().lower()
        path = filedialog.asksaveasfilename(
            parent=self.root, title=self._t("save_report"),
            defaultextension=f".{fmt}", initialfile=f"netguard.{fmt}",
            filetypes=[(fmt.upper(), f"*.{fmt}")],
        )
        if path:
            self._start_report_job(Path(path), fmt)

    def _start_report_job(self, path, fmt=None):
        self.report_busy = True
        self._update_report_controls()
        self._set_status("saving" if fmt else "loading")

        def run():
            try:
                if fmt:
                    export_results(path, fmt, self.report_rows)
                    self.events.put(("saved", path.name))
                else:
                    self.events.put(("loaded", (path.name, load_results(path))))
            except (OSError, ValueError, OverflowError) as exc:
                self.events.put(("save_failed" if fmt else "load_failed", exc))

        threading.Thread(target=run, daemon=False).start()

    def _render_report(self, name, rows):
        start = self.completed_attempts
        for result in rows[start:start + 200]:
            self._insert_row(result)
        self._update_metrics()
        if self.completed_attempts < len(rows):
            self.root.after(1, self._render_report, name, rows)
        else:
            self._finish_report("loaded", name=name, total=len(rows))

    def _finish_report(self, status, **values):
        self.report_busy = False
        self._update_report_controls()
        self._set_status(status, **values)

    def _clear_results(self):
        self.results.delete(*self.results.get_children())
        self.report_rows.clear()
        self.total_attempts = 0
        self.completed_attempts = 0
        self.state_counts.clear()
        self.progress.set(0)
        self._update_metrics()
        self._update_report_controls()
        self._set_status("ready")


def main():
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    root = ctk.CTk()
    NetGuardWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
