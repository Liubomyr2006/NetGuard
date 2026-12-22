import math

from . import __version__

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
