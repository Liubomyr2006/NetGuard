from PySide6.QtCore import QAbstractTableModel, QPointF, QRectF, Qt
from PySide6.QtGui import (
    QColor,
    QIcon,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QAbstractItemView, QHeaderView, QTableView, QWidget

from .monitor import rate

ICONS = {
    "brand": "M12 2L21 6V12Q21 18 12 22Q3 18 3 12V6Z M6 12H9L11 8L14 16L16 12H18",
    "home": "M3 3H10V10H3Z M14 3H21V10H14Z M3 14H10V21H3Z M14 14H21V21H14Z",
    "network": "M2 12H7L10 4L14 20L17 12H22",
    "scan": "M3 9V3H9 M15 3H21V9 M3 15V21H9 M15 21H21V15 M3 12H21",
    "audit": "M12 2L21 6V12Q21 18 12 22Q3 18 3 12V6Z M8 12L11 15L16 9",
    "history": "M3 5V11H9 M3 11A9 9 0 1 1 5 18 M12 7V12L16 14",
    "events": "M4 3H20V21H4Z M8 8H16 M8 12H16 M8 16H13",
    "prefs": "M3 7H8 M12 7H21 M3 17H14 M18 17H21 M8 5H12V9H8Z M14 15H18V19H14Z",
    "download": "M12 3V17 M6 11L12 17L18 11 M4 21H20",
    "upload": "M12 17V3 M6 9L12 3L18 9 M4 21H20",
}


def icon(key, color="#70e0ca"):
    source = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{ICONS[key]}" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>'
    image = QPixmap(64, 64)
    image.fill(Qt.transparent)
    paint = QPainter(image)
    QSvgRenderer(source.encode()).render(paint)
    paint.end()
    return QIcon(image)


def palette(dark):
    if dark:
        return (
            "#0b111c",
            "#121c2c",
            "#243248",
            "#e9effb",
            "#9faec7",
            "#64dfc6",
            "#a69afa",
            "#1b2b41",
            "#16393d",
        )
    return (
        "#eff3f8",
        "#ffffff",
        "#d6dfea",
        "#142238",
        "#52647d",
        "#007666",
        "#6546bf",
        "#e1e9f4",
        "#d7f4ed",
    )


def style(dark):
    bg, card, border, fg, muted, accent, purple, hover, selected = palette(dark)
    return f"""
    QWidget {{color:{fg};font-size:14px;}}
    QMainWindow, QStackedWidget, QDialog, QScrollArea, QWidget#page {{background:{bg};}}
    QToolTip, QMenu, QComboBox QAbstractItemView {{background:{card};color:{fg};selection-background-color:{hover};}}
    QFrame#rail {{background:{card};border-right:1px solid {border};}}
    QFrame#card, QTableView {{background:{card};border:1px solid {border};border-radius:12px;}}
    QLabel {{background:transparent;}}
    QLabel#heading {{font-size:25px;font-weight:700;}}
    QLabel#brand {{font-size:19px;font-weight:700;}}
    QLabel#section {{font-size:16px;font-weight:600;}}
    QLabel#muted {{font-size:13px;color:{muted};}}
    QLabel#metric {{font-size:23px;font-weight:700;}}
    QLabel#live {{font-size:13px;color:{accent};}}
    QPushButton, QLineEdit, QComboBox, QSpinBox {{background:{card};border:1px solid {border};border-radius:7px;padding:8px 11px;}}
    QPushButton:hover, QComboBox:hover {{background:{hover};}}
    QPushButton:disabled {{color:{muted};background:{bg};}}
    QPushButton#primary:enabled {{background:{accent};color:{bg};font-weight:600;}}
    QPushButton#nav {{border:0;text-align:left;padding:12px;color:{muted};font-weight:500;}}
    QPushButton#nav:checked {{background:{selected};color:{accent};}}
    QPushButton:focus, QLineEdit:focus, QComboBox:focus {{border:1px solid {accent};}}
    QTableView {{selection-color:{fg};selection-background-color:{selected};outline:none;padding:6px;}}
    QHeaderView::section {{background:{card};color:{muted};padding:8px 5px;text-align:left;border:none;border-bottom:1px solid {border};font-size:12px;}}
    QScrollArea {{border:none;}}
    QPlainTextEdit {{background:{card};border:1px solid {border};border-radius:9px;padding:8px;}}
    QProgressBar {{border:0;background:{hover};border-radius:3px;}}
    QProgressBar::chunk {{background:{accent};border-radius:3px;}}
    QScrollBar:vertical {{background:{card};width:10px;}}
    QScrollBar::handle:vertical {{background:{border};min-height:20px;border-radius:4px;}}
    QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0;}}
    """


class Rows(QAbstractTableModel):
    def __init__(self, headers, parent):
        super().__init__(parent)
        self.headers = headers
        self.rows = []

    def rowCount(self, parent=None):
        return len(self.rows)

    def columnCount(self, parent=None):
        return len(self.headers)

    def data(self, index, role=Qt.DisplayRole):
        if index.isValid() and role in (Qt.DisplayRole, Qt.ToolTipRole):
            return str(self.rows[index.row()][index.column()])

    def headerData(self, section, orientation, role):
        if orientation == Qt.Horizontal and role == Qt.DisplayRole:
            return self.headers[section]

    def replace(self, rows):
        self.beginResetModel()
        self.rows = list(rows)
        self.endResetModel()


class Table(QTableView):
    def __init__(self, headers, multi=False):
        super().__init__()
        self.values = Rows(headers, self)
        self.setModel(self.values)
        self.setShowGrid(False)
        self.setWordWrap(False)
        self.setTextElideMode(Qt.ElideMiddle)
        self.verticalHeader().hide()
        self.verticalHeader().setDefaultSectionSize(34)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setSelectionMode(
            QAbstractItemView.ExtendedSelection
            if multi
            else QAbstractItemView.SingleSelection
        )
        self.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.horizontalHeader().setMinimumSectionSize(95)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setMinimumHeight(140)


    def fill(self, rows):
        self.values.replace(rows)


    def selected(self):
        return sorted(i.row() for i in self.selectionModel().selectedRows())


class Chart(QWidget):
    def __init__(self, text):
        super().__init__()
        self.points = []
        self.dark = True
        self.text = text
        self.setMinimumHeight(150)


    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        _, _, border, _, muted, down, up, _, _ = palette(self.dark)
        box = QRectF(2, 14, self.width() - 113, self.height() - 40)
        top = max(1024, max((max(d, u) * 1.12 for t, d, u in self.points), default=0))
        for i in range(5):
            y = box.top() + box.height() * i / 4
            p.setPen(QColor(border))
            p.drawLine(QPointF(2, y), QPointF(box.right(), y))
            p.setPen(QColor(muted))
            p.drawText(QPointF(box.right() + 10, y + 5), rate(top * (4 - i) / 4) + "/s")
        if len(self.points) < 2:
            p.drawText(box, Qt.AlignCenter, self.text["loading_data"])
        else:
            end = self.points[-1][0]
            span = max(1, end - self.points[0][0])
            p.drawText(2, self.height() - 4, f"{span:.0f} " + self.text["seconds"])
            p.drawText(int(box.right()) - 50, self.height() - 4, self.text["now"])
            for index, color in ((1, down), (2, up)):
                path = QPainterPath()
                for i, point in enumerate(self.points):
                    x = box.right() - (end - point[0]) * box.width() / span
                    y = box.bottom() - point[index] * box.height() / top
                    if i:
                        path.lineTo(x, y)
                    else:
                        path.moveTo(x, y)
                area = QPainterPath(path)
                area.lineTo(box.bottomRight())
                area.lineTo(box.bottomLeft())
                area.closeSubpath()
                grad = QLinearGradient(0, box.top(), 0, box.bottom())
                c = QColor(color)
                c.setAlpha(70)
                grad.setColorAt(0, c)
                c.setAlpha(4)
                grad.setColorAt(1, c)
                p.fillPath(area, grad)
                p.setPen(QPen(QColor(color), 2.2))
                p.drawPath(path)
        p.end()
