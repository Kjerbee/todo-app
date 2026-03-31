import sys
import json
import os
import math
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLineEdit, QLabel, QComboBox, QMessageBox, QFrame,
    QCheckBox, QDateEdit, QDialog, QScrollArea, QTabWidget, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QDateTime, QDate, QPoint, QTimer, QPropertyAnimation, QRect, QEasingCurve, QPointF
from PyQt5.QtGui import (
    QFont, QColor, QPainter, QBrush, QRadialGradient, QPen,
    QLinearGradient, QPainterPath
)


SAVE_FILE = "tasks.json"

C = {
    "bg":       "#0d1117",
    "surface":  "#161b22",
    "surface2": "#1c2330",
    "border":   "#30363d",
    "accent":   "#4A90D9",
    "accent2":  "#5BA3F5",
    "text":     "#e6edf3",
    "dim":      "#8b949e",
    "high":     "#e74c3c",
    "mid":      "#f39c12",
    "low":      "#2ecc71",
    "done":     "#484f58",
    "purple":   "#8B5CF6",
    "teal":     "#14B8A6",
    "orange":   "#F97316",
}


def load_tasks():
    if os.path.exists(SAVE_FILE):
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_tasks(tasks):
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(tasks, f, ensure_ascii=False, indent=2)


def field_style():
    return f"""
        background: {C['surface2']};
        border: 1px solid {C['border']};
        border-radius: 8px;
        color: {C['text']};
        padding: 8px 12px;
        font-size: 13px;
    """


COMBO_STYLE = f"""
    QComboBox {{
        background: {C['surface2']};
        border: 1px solid {C['border']};
        border-radius: 8px;
        color: {C['text']};
        padding: 8px 12px;
        font-size: 13px;
    }}
    QComboBox:focus {{ border: 1px solid {C['accent']}; }}
    QComboBox::drop-down {{ border: none; width: 24px; }}
    QComboBox::down-arrow {{ width: 0; height: 0; }}
    QComboBox QAbstractItemView {{
        background: {C['surface2']};
        color: {C['text']};
        border: 1px solid {C['border']};
        border-radius: 8px;
        padding: 4px;
        selection-background-color: {C['accent']};
        selection-color: white;
        outline: none;
    }}
    QComboBox QAbstractItemView::item {{
        padding: 6px 12px;
        border-radius: 6px;
        min-height: 28px;
        border: none;
    }}
    QComboBox QAbstractItemView::item:hover {{
        background: {C['accent']}44;
        color: {C['accent2']};
    }}
"""


def make_btn(text, danger=False, primary=False):
    b = QPushButton(text)
    b.setMinimumHeight(38)
    if primary:
        b.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C['accent']}, stop:1 #2563eb);
                color: white; border: none; border-radius: 8px;
                padding: 0 16px; font-size: 13px; font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C['accent2']}, stop:1 #3b82f6);
            }}
        """)
    elif danger:
        b.setStyleSheet(f"""
            QPushButton {{
                background: {C['surface2']};
                color: {C['dim']};
                border: 1px solid {C['border']};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 12px;
                text-align: left;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C['high']}44, stop:1 {C['high']}11);
                border: 1px solid {C['high']};
                color: {C['high']};
            }}
        """)
    else:
        b.setStyleSheet(f"""
            QPushButton {{
                background: {C['surface2']};
                color: {C['text']};
                border: 1px solid {C['border']};
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 12px;
                text-align: left;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                    stop:0 {C['accent']}44, stop:1 {C['accent']}11);
                border: 1px solid {C['accent']};
                color: {C['accent2']};
            }}
        """)
    return b


class BlobBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.angle = 0
        timer = QTimer(self)
        timer.timeout.connect(self._tick)
        timer.start(50)

    def _tick(self):
        self.angle = (self.angle + 1) % 360
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(C["bg"]))
        w, h = self.width(), self.height()
        t = self.angle * math.pi / 180
        blobs = [
            (w * 0.15 + math.sin(t * 0.7) * 60, h * 0.2 + math.cos(t * 0.5) * 40, 220, QColor(30, 60, 120, 40)),
            (w * 0.8 + math.cos(t * 0.6) * 50, h * 0.15 + math.sin(t * 0.8) * 35, 200, QColor(20, 80, 160, 35)),
            (w * 0.5 + math.sin(t * 0.4) * 70, h * 0.75 + math.cos(t * 0.6) * 45, 250, QColor(40, 40, 140, 30)),
        ]
        for bx, by, br, color in blobs:
            g = QRadialGradient(bx, by, br)
            g.setColorAt(0, color)
            c2 = QColor(color)
            c2.setAlpha(0)
            g.setColorAt(1, c2)
            p.setBrush(QBrush(g))
            p.setPen(Qt.NoPen)
            p.drawEllipse(int(bx - br), int(by - br), br * 2, br * 2)


class TitleBar(QWidget):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self._drag = QPoint()
        self.setFixedHeight(44)
        self.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 0, 8, 0)
        lay.setSpacing(0)

        icon = QLabel("✓")
        icon.setFixedSize(28, 28)
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet(f"""
            background: qlineargradient(x1:0,y1:0,x2:1,y2:1,
                stop:0 {C['accent']},stop:1 #2563eb);
            border-radius: 8px; color: white; font-size: 14px; font-weight: bold;
        """)
        lay.addWidget(icon)
        lay.addSpacing(10)

        title = QLabel("Менеджер задач")
        title.setFont(QFont("Arial", 11, QFont.Bold))
        title.setStyleSheet(f"color: {C['text']}; background: transparent;")
        lay.addWidget(title, 1)

        btn = QPushButton("✕")
        btn.setFixedSize(32, 32)
        btn.clicked.connect(parent.close)
        btn.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {C['dim']}; border: none; border-radius: 8px; font-size: 13px; }}
            QPushButton:hover {{ background: {C['high']}; color: white; }}
        """)
        lay.addWidget(btn)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag = e.globalPos() - self.parent.frameGeometry().topLeft()

    def mouseMoveEvent(self, e):
        if e.buttons() == Qt.LeftButton and not self._drag.isNull():
            self.parent.move(e.globalPos() - self._drag)


# --- Виджет иконки с градиентом (как на скриншоте) ---
class GradientIcon(QWidget):
    def __init__(self, text, color1, color2, size=36, parent=None):
        super().__init__(parent)
        self.text = text
        self.color1 = QColor(color1)
        self.color2 = QColor(color2)
        self.setFixedSize(size, size)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        grad = QLinearGradient(0, 0, self.width(), self.height())
        grad.setColorAt(0, self.color1)
        grad.setColorAt(1, self.color2)
        p.setBrush(QBrush(grad))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(0, 0, self.width(), self.height(), 10, 10)
        p.setPen(Qt.white)
        p.setFont(QFont("Segoe UI Emoji", int(self.width() * 0.44)))
        p.drawText(self.rect(), Qt.AlignCenter, self.text)


# --- Карточка счетчика с hover анимацией ---
class StatCard(QWidget):
    def __init__(self, icon, label, value, icon_c1, icon_c2, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(96)
        self._hovered = False
        self.setMouseTracking(True)
        self.setCursor(Qt.ArrowCursor)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(4)

        top = QHBoxLayout()
        self._icon = GradientIcon(icon, icon_c1, icon_c2, size=38)
        top.addWidget(self._icon)
        top.addStretch()
        lay.addLayout(top)

        self._val = QLabel(str(value))
        self._val.setFont(QFont("Arial", 20, QFont.Bold))
        self._val.setStyleSheet(f"color: {C['text']}; background: transparent;")
        lay.addWidget(self._val)

        self._lbl = QLabel(label)
        self._lbl.setStyleSheet(f"color: {C['dim']}; font-size: 11px; background: transparent;")
        lay.addWidget(self._lbl)

    def update_value(self, value):
        self._val.setText(str(value))

    def enterEvent(self, e):
        self._hovered = True
        self.update()

    def leaveEvent(self, e):
        self._hovered = False
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self._hovered:
            grad = QLinearGradient(0, 0, self.width(), self.height())
            grad.setColorAt(0, QColor(C["accent"] + "22"))
            grad.setColorAt(1, QColor(C["surface2"]))
            p.setBrush(QBrush(grad))
            p.setPen(QPen(QColor(C["accent"]), 1))
        else:
            p.setBrush(QBrush(QColor(C["surface"])))
            p.setPen(QPen(QColor(C["border"]), 1))
        p.drawRoundedRect(0, 0, self.width(), self.height(), 12, 12)


# --- Линейный график ---
class LineChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.data = []
        self.setMinimumHeight(140)
        self.setStyleSheet("background: transparent;")

    def set_data(self, data):
        self.data = data
        self.update()

    def paintEvent(self, event):
        if not self.data:
            p = QPainter(self)
            p.setPen(QColor(C["dim"]))
            p.setFont(QFont("Arial", 10))
            p.drawText(self.rect(), Qt.AlignCenter, "Нет данных")
            return

        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()
        pl, pr, pt, pb = 34, 12, 10, 28
        cw = w - pl - pr
        ch = h - pt - pb

        values = [d[1] for d in self.data]
        max_v = max(values) if max(values) > 0 else 1
        n = len(self.data)

        # сетка
        for i in range(5):
            y = pt + ch - ch * i / 4
            p.setPen(QPen(QColor(C["border"]), 1, Qt.DotLine))
            p.drawLine(int(pl), int(y), int(w - pr), int(y))
            p.setPen(QColor(C["dim"]))
            p.setFont(QFont("Arial", 8))
            p.drawText(0, int(y) - 7, pl - 4, 16, Qt.AlignRight, str(int(max_v * i / 4)))

        pts = []
        for i, (lbl, val) in enumerate(self.data):
            x = pl + (i / (n - 1) if n > 1 else 0) * cw
            y = pt + ch - (val / max_v) * ch
            pts.append(QPointF(x, y))

        if len(pts) >= 2:
            # заливка
            path = QPainterPath()
            path.moveTo(pts[0].x(), pt + ch)
            for pt2 in pts:
                path.lineTo(pt2)
            path.lineTo(pts[-1].x(), pt + ch)
            path.closeSubpath()
            grad = QLinearGradient(0, pt, 0, pt + ch)
            grad.setColorAt(0, QColor(C["accent"] + "88"))
            grad.setColorAt(1, QColor(C["accent"] + "00"))
            p.setBrush(QBrush(grad))
            p.setPen(Qt.NoPen)
            p.drawPath(path)

            # линия
            lpath = QPainterPath()
            lpath.moveTo(pts[0])
            for pt2 in pts[1:]:
                lpath.lineTo(pt2)
            p.setPen(QPen(QColor(C["accent2"]), 2))
            p.setBrush(Qt.NoBrush)
            p.drawPath(lpath)

            # точки
            p.setBrush(QBrush(QColor(C["accent2"])))
            p.setPen(QPen(QColor(C["bg"]), 2))
            for pt2 in pts:
                p.drawEllipse(pt2, 4, 4)

        # метки X
        p.setPen(QColor(C["dim"]))
        p.setFont(QFont("Arial", 8))
        for i, (lbl, _) in enumerate(self.data):
            x = pl + (i / (n - 1) if n > 1 else 0) * cw
            p.drawText(int(x) - 18, h - pb + 5, 36, 18, Qt.AlignCenter, lbl)


# --- Диаграмма-пончик ---
class DonutChartWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.segments = []
        self.setMinimumHeight(140)
        self.setStyleSheet("background: transparent;")

    def set_data(self, segments):
        self.segments = segments
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        total = sum(s[1] for s in self.segments)
        if not self.segments or total == 0:
            p.setPen(QColor(C["dim"]))
            p.setFont(QFont("Arial", 10))
            p.drawText(self.rect(), Qt.AlignCenter, "Нет данных")
            return

        leg_h = (len(self.segments) + 1) // 2 * 18 + 8
        chart_h = h - leg_h
        size = min(w, chart_h) - 16
        cx = w // 2
        cy = chart_h // 2
        outer = size // 2
        inner = int(outer * 0.58)

        angle = -90 * 16
        for _, val, color in self.segments:
            span = int(val / total * 360 * 16)
            p.setBrush(QBrush(QColor(color)))
            p.setPen(QPen(QColor(C["bg"]), 2))
            p.drawPie(cx - outer, cy - outer, outer * 2, outer * 2, angle, span)
            angle += span

        p.setBrush(QBrush(QColor(C["surface"])))
        p.setPen(Qt.NoPen)
        p.drawEllipse(cx - inner, cy - inner, inner * 2, inner * 2)

        p.setPen(QColor(C["text"]))
        p.setFont(QFont("Arial", 13, QFont.Bold))
        p.drawText(cx - 25, cy - 10, 50, 22, Qt.AlignCenter, str(total))
        p.setFont(QFont("Arial", 8))
        p.setPen(QColor(C["dim"]))
        p.drawText(cx - 25, cy + 8, 50, 16, Qt.AlignCenter, "задач")

        # легенда двумя колонками
        p.setFont(QFont("Arial", 9))
        col_w = w // 2
        for i, (label, val, color) in enumerate(self.segments):
            col = i % 2
            row = i // 2
            lx = col * col_w + 10
            ly = chart_h + row * 18 + 4
            p.setBrush(QBrush(QColor(color)))
            p.setPen(Qt.NoPen)
            p.drawEllipse(lx, ly + 2, 8, 8)
            p.setPen(QColor(C["dim"]))
            p.drawText(lx + 12, ly, col_w - 14, 16, Qt.AlignLeft | Qt.AlignVCenter, f"{label} ({val})")


# --- Карточка задачи ---
class TaskCard(QWidget):
    def __init__(self, task, selected=False, parent=None):
        super().__init__(parent)
        self.task = task
        self.selected = selected
        self._build()

    def _build(self):
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(10)

        prio_colors = {"Высокий": C["high"], "Средний": C["mid"], "Низкий": C["low"]}
        pcolor = prio_colors.get(self.task.get("priority", "Средний"), C["mid"])
        if self.task.get("done"):
            pcolor = C["done"]

        stripe = QFrame()
        stripe.setFixedWidth(3)
        stripe.setStyleSheet(f"background: {pcolor}; border-radius: 2px;")
        lay.addWidget(stripe)

        col = QVBoxLayout()
        col.setSpacing(4)

        tc = C["done"] if self.task.get("done") else C["text"]
        title_row = QHBoxLayout()
        tl = QLabel(self.task["text"])
        tl.setStyleSheet(f"""
            color: {tc}; font-size: 13px;
            font-weight: {'normal' if self.task.get('done') else 'bold'};
            background: transparent;
            {'text-decoration: line-through;' if self.task.get('done') else ''}
        """)
        tl.setWordWrap(True)
        title_row.addWidget(tl, 1)

        if self.task.get("tag"):
            tag = QLabel(self.task["tag"])
            tag.setStyleSheet(f"""
                background: {C['accent']}22; color: {C['accent2']};
                border: 1px solid {C['accent']}44;
                border-radius: 4px; padding: 1px 6px; font-size: 10px;
            """)
            title_row.addWidget(tag)

        col.addLayout(title_row)

        meta = QHBoxLayout()
        meta.setSpacing(12)
        today = QDate.currentDate().toString("dd.MM.yyyy")

        if self.task.get("deadline"):
            overdue = self.task["deadline"] < today and not self.task.get("done")
            dl = QLabel(f"  {self.task['deadline']}")
            dl.setStyleSheet(f"color: {C['high'] if overdue else C['dim']}; font-size: 11px; background: transparent;")
            meta.addWidget(dl)

        subs = self.task.get("subtasks", [])
        if subs:
            done_s = sum(1 for s in subs if s["done"])
            sl = QLabel(f"  {done_s}/{len(subs)}")
            sl.setStyleSheet(f"color: {C['accent']}; font-size: 11px; background: transparent;")
            meta.addWidget(sl)

        meta.addStretch()
        col.addLayout(meta)
        lay.addLayout(col, 1)

        self.setMinimumHeight(58)
        self._update_style()

    def _update_style(self):
        if self.selected:
            # яркая подсветка выбранной задачи
            self.setStyleSheet(f"""
                TaskCard {{
                    background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
                        stop:0 {C['accent']}33, stop:1 {C['accent']}11);
                    border-radius: 10px;
                    border: 1px solid {C['accent']};
                }}
            """)
        elif self.task.get("done"):
            self.setStyleSheet(f"""
                TaskCard {{
                    background: {C['surface']};
                    border-radius: 10px;
                    border: 1px solid {C['border']};
                }}
            """)
        else:
            self.setStyleSheet(f"""
                TaskCard {{
                    background: {C['surface2']};
                    border-radius: 10px;
                    border: 1px solid {C['border']};
                }}
            """)


# --- Диалог подзадач ---
class SubtaskDialog(QDialog):
    def __init__(self, task, parent=None):
        super().__init__(parent)
        self.task = task
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setMinimumWidth(420)
        self.setStyleSheet(f"QDialog {{ background: {C['surface']}; border: 1px solid {C['border']}; border-radius: 12px; }}")
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 20)
        lay.setSpacing(10)

        hdr = QHBoxLayout()
        short = self.task["text"][:35] + ("..." if len(self.task["text"]) > 35 else "")
        lbl = QLabel(f"Подзадачи: {short}")
        lbl.setStyleSheet(f"color: {C['text']}; font-size: 13px; font-weight: bold; background: transparent;")
        hdr.addWidget(lbl, 1)
        x = QPushButton("✕")
        x.setFixedSize(26, 26)
        x.clicked.connect(self.accept)
        x.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {C['dim']}; border: none; border-radius: 6px; }}
            QPushButton:hover {{ background: {C['high']}; color: white; }}
        """)
        hdr.addWidget(x)
        lay.addLayout(hdr)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background: {C['border']}; max-height: 1px;")
        lay.addWidget(sep)

        self._sub_lay = QVBoxLayout()
        self._sub_lay.setSpacing(5)
        w = QWidget()
        w.setLayout(self._sub_lay)
        w.setStyleSheet("background: transparent;")
        lay.addWidget(w)
        self._refresh()

        add_row = QHBoxLayout()
        self._new_inp = QLineEdit()
        self._new_inp.setPlaceholderText("Новая подзадача...")
        self._new_inp.returnPressed.connect(self._add)
        self._new_inp.setStyleSheet(field_style())
        add_row.addWidget(self._new_inp)
        add_b = make_btn("Добавить", primary=True)
        add_b.clicked.connect(self._add)
        add_b.setFixedWidth(100)
        add_row.addWidget(add_b)
        lay.addLayout(add_row)

    def _refresh(self):
        while self._sub_lay.count():
            item = self._sub_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        subs = self.task.get("subtasks", [])
        if not subs:
            lbl = QLabel("Подзадач нет")
            lbl.setStyleSheet(f"color: {C['dim']}; font-size: 12px; background: transparent;")
            self._sub_lay.addWidget(lbl)
            return

        for i, sub in enumerate(subs):
            row = QHBoxLayout()
            cb = QCheckBox(sub["text"])
            cb.setChecked(sub["done"])
            cb.setStyleSheet(f"""
                QCheckBox {{ color: {C['dim'] if sub['done'] else C['text']}; font-size: 12px; background: transparent; spacing: 7px; }}
                QCheckBox::indicator {{ width: 15px; height: 15px; border: 1px solid {C['border']}; border-radius: 4px; background: {C['surface2']}; }}
                QCheckBox::indicator:checked {{ background: {C['accent']}; border: 1px solid {C['accent']}; }}
            """)
            cb.stateChanged.connect(lambda s, idx=i: self._toggle(idx, s))
            row.addWidget(cb, 1)
            d = QPushButton("✕")
            d.setFixedSize(20, 20)
            d.setStyleSheet(f"""
                QPushButton {{ background: transparent; color: {C['dim']}; border: none; font-size: 10px; border-radius: 4px; }}
                QPushButton:hover {{ background: {C['high']}; color: white; }}
            """)
            d.clicked.connect(lambda _, idx=i: self._delete(idx))
            row.addWidget(d)
            cont = QWidget()
            cont.setLayout(row)
            cont.setStyleSheet(f"background: {C['surface2']}; border-radius: 6px; padding: 3px 6px;")
            self._sub_lay.addWidget(cont)

    def _add(self):
        txt = self._new_inp.text().strip()
        if not txt:
            return
        self.task.setdefault("subtasks", []).append({"text": txt, "done": False})
        self._new_inp.clear()
        self._refresh()

    def _toggle(self, idx, state):
        self.task["subtasks"][idx]["done"] = (state == Qt.Checked)

    def _delete(self, idx):
        self.task["subtasks"].pop(idx)
        self._refresh()


# --- Диалог задачи ---
class TaskDialog(QDialog):
    def __init__(self, parent=None, task=None):
        super().__init__(parent)
        self.task = task
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Dialog)
        self.setMinimumWidth(460)
        self.setStyleSheet(f"QDialog {{ background: {C['surface']}; border: 1px solid {C['border']}; border-radius: 14px; }}")
        self._build()

    def _build(self):
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 24)
        lay.setSpacing(12)

        hdr = QHBoxLayout()
        lbl = QLabel("Новая задача" if not self.task else "Редактировать")
        lbl.setStyleSheet(f"color: {C['text']}; font-size: 14px; font-weight: bold; background: transparent;")
        hdr.addWidget(lbl, 1)
        x = QPushButton("✕")
        x.setFixedSize(28, 28)
        x.clicked.connect(self.reject)
        x.setStyleSheet(f"""
            QPushButton {{ background: transparent; color: {C['dim']}; border: none; border-radius: 6px; }}
            QPushButton:hover {{ background: {C['high']}; color: white; }}
        """)
        hdr.addWidget(x)
        lay.addLayout(hdr)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet(f"background: {C['border']}; max-height: 1px;")
        lay.addWidget(sep)

        def dim_lbl(text):
            l = QLabel(text)
            l.setStyleSheet(f"color: {C['dim']}; font-size: 12px; background: transparent;")
            return l

        lay.addWidget(dim_lbl("Задача"))
        self._txt = QLineEdit()
        self._txt.setPlaceholderText("Что нужно сделать?")
        self._txt.setStyleSheet(field_style())
        if self.task:
            self._txt.setText(self.task["text"])
        lay.addWidget(self._txt)

        row1 = QHBoxLayout()
        row1.setSpacing(10)

        p_col = QVBoxLayout()
        p_col.addWidget(dim_lbl("Приоритет"))
        self._prio = QComboBox()
        self._prio.addItems(["Низкий", "Средний", "Высокий"])
        self._prio.setCurrentIndex(1)
        if self.task:
            self._prio.setCurrentIndex(["Низкий", "Средний", "Высокий"].index(self.task.get("priority", "Средний")))
        self._prio.setStyleSheet(COMBO_STYLE)
        p_col.addWidget(self._prio)
        row1.addLayout(p_col)

        t_col = QVBoxLayout()
        t_col.addWidget(dim_lbl("Тег"))
        self._tag = QLineEdit()
        self._tag.setPlaceholderText("работа, личное...")
        self._tag.setStyleSheet(field_style())
        if self.task:
            self._tag.setText(self.task.get("tag", ""))
        t_col.addWidget(self._tag)
        row1.addLayout(t_col)
        lay.addLayout(row1)

        lay.addWidget(dim_lbl("Дедлайн"))
        d_row = QHBoxLayout()
        self._has_dl = QCheckBox("Установить дату")
        self._has_dl.setStyleSheet(f"""
            QCheckBox {{ color: {C['dim']}; font-size: 12px; background: transparent; spacing: 6px; }}
            QCheckBox::indicator {{ width: 15px; height: 15px; border: 1px solid {C['border']}; border-radius: 4px; background: {C['surface2']}; }}
            QCheckBox::indicator:checked {{ background: {C['accent']}; border: 1px solid {C['accent']}; }}
        """)
        d_row.addWidget(self._has_dl)
        self._date = QDateEdit()
        self._date.setDate(QDate.currentDate())
        self._date.setCalendarPopup(True)
        self._date.setDisplayFormat("dd.MM.yyyy")
        self._date.setEnabled(False)
        self._date.setStyleSheet(field_style())
        d_row.addWidget(self._date)
        lay.addLayout(d_row)

        if self.task and self.task.get("deadline"):
            self._has_dl.setChecked(True)
            self._date.setEnabled(True)
            self._date.setDate(QDate.fromString(self.task["deadline"], "dd.MM.yyyy"))

        self._has_dl.stateChanged.connect(lambda s: self._date.setEnabled(s == Qt.Checked))

        save = make_btn("Сохранить", primary=True)
        save.setMinimumHeight(40)
        save.clicked.connect(self.accept)
        lay.addWidget(save)

    def get_data(self):
        return {
            "text": self._txt.text().strip(),
            "priority": self._prio.currentText(),
            "tag": self._tag.text().strip(),
            "deadline": self._date.date().toString("dd.MM.yyyy") if self._has_dl.isChecked() else "",
        }


# --- Главное окно ---
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setMinimumSize(900, 620)
        self.tasks = load_tasks()
        self.selected_idx = None
        self._build_ui()
        self.refresh()

    def _build_ui(self):
        self.blob = BlobBackground(self)
        self.blob.setGeometry(self.rect())

        central = QWidget()
        central.setStyleSheet("background: transparent;")
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setSpacing(0)
        root.setContentsMargins(0, 0, 0, 0)

        self.title_bar = TitleBar(self)
        root.addWidget(self.title_bar)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background: {C['border']};")
        root.addWidget(sep)

        self.tabs = QTabWidget()
        self.tabs.setStyleSheet(f"""
            QTabWidget::pane {{ border: none; background: transparent; }}
            QTabBar::tab {{
                background: transparent; color: {C['dim']};
                padding: 8px 20px; font-size: 13px;
                border: none; border-bottom: 2px solid transparent; margin-right: 4px;
            }}
            QTabBar::tab:selected {{ color: {C['accent2']}; border-bottom: 2px solid {C['accent']}; }}
            QTabBar::tab:hover {{ color: {C['text']}; }}
        """)

        tasks_w = QWidget()
        tasks_w.setStyleSheet("background: transparent;")
        self._build_tasks_tab(tasks_w)
        self.tabs.addTab(tasks_w, "  Задачи  ")

        stats_w = QWidget()
        stats_w.setStyleSheet("background: transparent;")
        self._build_stats_tab(stats_w)
        self.tabs.addTab(stats_w, "  Статистика  ")

        root.addWidget(self.tabs)

    def _build_tasks_tab(self, parent):
        body = QHBoxLayout(parent)
        body.setContentsMargins(16, 12, 16, 16)
        body.setSpacing(12)

        left = QVBoxLayout()
        left.setSpacing(10)

        top = QHBoxLayout()
        top.setSpacing(8)

        self.search = QLineEdit()
        self.search.setPlaceholderText("  Поиск задач...")
        self.search.textChanged.connect(self.refresh)
        self.search.setStyleSheet(f"""
            QLineEdit {{ background: {C['surface']}; border: 1px solid {C['border']}; border-radius: 8px; color: {C['text']}; padding: 8px 12px; font-size: 13px; }}
            QLineEdit:focus {{ border: 1px solid {C['accent']}; }}
        """)
        top.addWidget(self.search, 1)

        self.filter_box = QComboBox()
        self.filter_box.addItems(["Все", "Активные", "Выполненные", "Высокий", "Средний", "Низкий"])
        self.filter_box.currentIndexChanged.connect(self.refresh)
        self.filter_box.setFixedWidth(130)
        self.filter_box.setStyleSheet(COMBO_STYLE)
        top.addWidget(self.filter_box)

        add_btn = make_btn("+ Задача", primary=True)
        add_btn.setFixedHeight(38)
        add_btn.clicked.connect(self.add_task)
        top.addWidget(add_btn)
        left.addLayout(top)

        self.count_lbl = QLabel("")
        self.count_lbl.setStyleSheet(f"color: {C['dim']}; font-size: 11px; background: transparent;")
        left.addWidget(self.count_lbl)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setStyleSheet(f"""
            QScrollArea {{ border: none; background: transparent; }}
            QScrollBar:vertical {{ background: transparent; width: 6px; }}
            QScrollBar::handle:vertical {{ background: {C['border']}; border-radius: 3px; }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
        """)

        self.list_container = QWidget()
        self.list_container.setStyleSheet("background: transparent;")
        self.list_lay = QVBoxLayout(self.list_container)
        self.list_lay.setSpacing(6)
        self.list_lay.setContentsMargins(0, 0, 4, 0)
        self.list_lay.addStretch()
        self.scroll.setWidget(self.list_container)
        left.addWidget(self.scroll)
        body.addLayout(left, 1)

        # правая панель
        right = QVBoxLayout()
        right.setSpacing(8)
        right.setContentsMargins(0, 0, 0, 0)

        rl = QLabel("Действия")
        rl.setStyleSheet(f"color: {C['dim']}; font-size: 11px; background: transparent;")
        right.addWidget(rl)

        done_btn = make_btn("  Выполнено")
        done_btn.clicked.connect(self.toggle_done)
        right.addWidget(done_btn)

        sub_btn = make_btn("  Подзадачи")
        sub_btn.clicked.connect(self.open_subtasks)
        right.addWidget(sub_btn)

        del_btn = make_btn("  Удалить", danger=True)
        del_btn.clicked.connect(self.delete_task)
        right.addWidget(del_btn)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.HLine)
        sep2.setStyleSheet(f"background: {C['border']}; max-height: 1px;")
        right.addWidget(sep2)

        clr_btn = make_btn("  Очистить выполн.", danger=True)
        clr_btn.clicked.connect(self.clear_done)
        right.addWidget(clr_btn)

        right.addStretch()

        self.stat_lbl = QLabel("")
        self.stat_lbl.setWordWrap(True)
        self.stat_lbl.setStyleSheet(f"""
            color: {C['dim']}; font-size: 11px;
            background: {C['surface']}; border: 1px solid {C['border']};
            border-radius: 8px; padding: 10px;
        """)
        right.addWidget(self.stat_lbl)

        rw = QWidget()
        rw.setLayout(right)
        rw.setFixedWidth(170)
        rw.setStyleSheet("background: transparent;")
        body.addWidget(rw)

    def _build_stats_tab(self, parent):
        lay = QVBoxLayout(parent)
        lay.setContentsMargins(16, 12, 16, 16)
        lay.setSpacing(10)

        # счетчики — компактная строка
        cards_row = QHBoxLayout()
        cards_row.setSpacing(8)

        self.card_total = StatCard("📋", "Всего задач", "0", C["purple"], "#6D28D9")
        self.card_done = StatCard("✅", "Выполнено", "0", C["teal"], "#059669")
        self.card_pct = StatCard("📊", "Выполнено %", "0%", C["accent"], "#2563eb")
        self.card_overdue = StatCard("⏰", "Просрочено", "0", C["orange"], "#DC2626")

        for card in [self.card_total, self.card_done, self.card_pct, self.card_overdue]:
            card.setMaximumHeight(96)
            cards_row.addWidget(card)

        lay.addLayout(cards_row)

        # графики
        charts_row = QHBoxLayout()
        charts_row.setSpacing(10)

        left_panel = QWidget()
        left_panel.setStyleSheet(f"background: {C['surface']}; border: 1px solid {C['border']}; border-radius: 12px;")
        lp_lay = QVBoxLayout(left_panel)
        lp_lay.setContentsMargins(14, 12, 14, 12)
        lp_lay.setSpacing(6)

        lt = QLabel("Задачи за 7 дней")
        lt.setStyleSheet(f"color: {C['text']}; font-size: 12px; font-weight: bold; background: transparent;")
        lp_lay.addWidget(lt)

        self.line_chart = LineChartWidget()
        lp_lay.addWidget(self.line_chart)
        charts_row.addWidget(left_panel, 3)

        right_panel = QWidget()
        right_panel.setStyleSheet(f"background: {C['surface']}; border: 1px solid {C['border']}; border-radius: 12px;")
        rp_lay = QVBoxLayout(right_panel)
        rp_lay.setContentsMargins(14, 12, 14, 12)
        rp_lay.setSpacing(6)

        rt = QLabel("По приоритету")
        rt.setStyleSheet(f"color: {C['text']}; font-size: 12px; font-weight: bold; background: transparent;")
        rp_lay.addWidget(rt)

        self.donut_chart = DonutChartWidget()
        rp_lay.addWidget(self.donut_chart)
        charts_row.addWidget(right_panel, 2)

        lay.addLayout(charts_row)

    def resizeEvent(self, e):
        self.blob.setGeometry(self.rect())
        super().resizeEvent(e)

    def _filtered(self):
        f = self.filter_box.currentText()
        s = self.search.text().strip().lower()
        result = []
        for i, t in enumerate(self.tasks):
            if f == "Активные" and t["done"]:
                continue
            if f == "Выполненные" and not t["done"]:
                continue
            if f in ("Высокий", "Средний", "Низкий") and t.get("priority") != f:
                continue
            if s and s not in t["text"].lower() and s not in t.get("tag", "").lower():
                continue
            result.append((i, t))
        return result

    def _update_stats(self):
        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t["done"])
        today = QDate.currentDate().toString("dd.MM.yyyy")
        overdue = sum(1 for t in self.tasks if not t["done"] and t.get("deadline") and t["deadline"] < today)
        pct = int(done / total * 100) if total > 0 else 0

        self.card_total.update_value(total)
        self.card_done.update_value(done)
        self.card_pct.update_value(f"{pct}%")
        self.card_overdue.update_value(overdue)

        # линейный график — задачи по дням за 7 дней
        chart_data = []
        for i in range(6, -1, -1):
            d = QDate.currentDate().addDays(-i)
            label = d.toString("dd.MM")
            count = sum(1 for t in self.tasks if t.get("date", "").startswith(d.toString("dd.MM.yyyy")))
            chart_data.append((label, count))
        self.line_chart.set_data(chart_data)

        # диаграмма по приоритету
        high = sum(1 for t in self.tasks if t.get("priority") == "Высокий")
        mid = sum(1 for t in self.tasks if t.get("priority") == "Средний")
        low = sum(1 for t in self.tasks if t.get("priority") == "Низкий")
        donut_data = []
        if high:
            donut_data.append(("Высокий", high, C["high"]))
        if mid:
            donut_data.append(("Средний", mid, C["mid"]))
        if low:
            donut_data.append(("Низкий", low, C["low"]))
        self.donut_chart.set_data(donut_data)

    def refresh(self):
        while self.list_lay.count() > 1:
            item = self.list_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for orig_i, task in self._filtered():
            card = TaskCard(task, selected=(orig_i == self.selected_idx))
            card.mousePressEvent = lambda e, i=orig_i: self._select(i)
            card.setCursor(Qt.PointingHandCursor)
            self.list_lay.insertWidget(self.list_lay.count() - 1, card)

        total = len(self.tasks)
        shown = len(self._filtered())
        done = sum(1 for t in self.tasks if t["done"])
        today = QDate.currentDate().toString("dd.MM.yyyy")
        overdue = sum(1 for t in self.tasks if not t["done"] and t.get("deadline") and t["deadline"] < today)

        self.count_lbl.setText(f"Показано: {shown} из {total}")
        self.stat_lbl.setText(f"Всего: {total}\nВыполнено: {done}\nАктивных: {total - done}\nПросрочено: {overdue}")
        self._update_stats()

    def _select(self, idx):
        self.selected_idx = idx
        self.refresh()

    def _require_selection(self):
        if self.selected_idx is None:
            QMessageBox.information(self, "Подсказка", "Нажмите на задачу чтобы выбрать её")
            return False
        return True

    def add_task(self):
        dlg = TaskDialog(self)
        if dlg.exec_() != QDialog.Accepted:
            return
        d = dlg.get_data()
        if not d["text"]:
            return
        self.tasks.append({
            "text": d["text"], "priority": d["priority"], "tag": d["tag"],
            "deadline": d["deadline"], "done": False, "subtasks": [],
            "date": QDateTime.currentDateTime().toString("dd.MM.yyyy HH:mm"),
        })
        save_tasks(self.tasks)
        self.refresh()

    def toggle_done(self):
        if not self._require_selection():
            return
        self.tasks[self.selected_idx]["done"] = not self.tasks[self.selected_idx]["done"]
        save_tasks(self.tasks)
        self.refresh()

    def delete_task(self):
        if not self._require_selection():
            return
        if QMessageBox.question(self, "Удаление", "Удалить задачу?",
                                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.tasks.pop(self.selected_idx)
            self.selected_idx = None
            save_tasks(self.tasks)
            self.refresh()

    def open_subtasks(self):
        if not self._require_selection():
            return
        dlg = SubtaskDialog(self.tasks[self.selected_idx], self)
        dlg.exec_()
        save_tasks(self.tasks)
        self.refresh()

    def clear_done(self):
        count = sum(1 for t in self.tasks if t["done"])
        if count == 0:
            QMessageBox.information(self, "Информация", "Нет выполненных задач")
            return
        if QMessageBox.question(self, "Очистка", f"Удалить {count} выполненных?",
                                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.tasks = [t for t in self.tasks if not t["done"]]
            self.selected_idx = None
            save_tasks(self.tasks)
            self.refresh()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
