from pathlib import Path
from tkinter import Tk, filedialog, messagebox

from .reports import CHANGES, FORMATS, compare, load_snapshot, write_report

LABELS = {
    "uk": ("Звіти", "Поточний звіт JSON", "Порівняти з попереднім звітом?", "Попередній звіт JSON", "Зберегти звіт", "Вибери інший файл для результату."),
    "en": ("Reports", "Current JSON snapshot", "Compare with an earlier report?", "Earlier JSON snapshot", "Save report", "Choose a different output file."),
    "de": ("Berichte", "Aktueller JSON-Bericht", "Mit früherem Bericht vergleichen?", "Früherer JSON-Bericht", "Bericht speichern", "Andere Ausgabedatei wählen."),
    "ru": ("Отчёты", "Текущий отчёт JSON", "Сравнить с предыдущим отчётом?", "Предыдущий отчёт JSON", "Сохранить отчёт", "Выбери другой файл для результата."),
}


def choose(root, language="uk"):
    label, current, question, previous, save, conflict = LABELS[language]

    def pick(title):
        return filedialog.askopenfilename(parent=root, title=title, filetypes=[("JSON", "*.json")])

    source = pick(current)
    if not source:
        return
    how = messagebox.askyesnocancel(label, question, parent=root)
    if how is None:
        return
    old = pick(previous) if how else None
    if how and not old:
        return
    try:
        snapshot = load_snapshot(Path(source))
        delta = compare(load_snapshot(Path(old)), snapshot) if old else None
        name = filedialog.asksaveasfilename(
            parent=root, title=save, defaultextension=".html",
            filetypes=[(ext.upper(), "*." + ext) for ext in ("html", "csv", "json", "txt", "xml")])
        if not name:
            return
        path = Path(name)
        if any(p and Path(p).resolve() == path.resolve() for p in (source, old)):
            raise ValueError(conflict)
        fmt = path.suffix[1:].lower()
        if fmt not in FORMATS:
            raise ValueError(", ".join(FORMATS))
        if old:
            write_report(path, fmt, delta, CHANGES)
        else:
            write_report(path, fmt, list(snapshot.values()))
        messagebox.showinfo(label, str(path), parent=root)
    except (OSError, ValueError) as exc:
        messagebox.showerror(label, str(exc), parent=root)


if __name__ == "__main__":
    root = Tk()
    root.withdraw()
    choose(root)
    root.destroy()
