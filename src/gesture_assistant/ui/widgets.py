import tempfile
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve, QPointF, QPropertyAnimation, QRectF, QSize, Qt, QVariantAnimation,
    QTimer,
)
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QGraphicsOpacityEffect, QSizePolicy, QStackedWidget, QLabel,
    QDoubleSpinBox, QFrame, QSpinBox,
)

from src.gesture_assistant.ui import tokens


def mix(first, second, amount):
    a, b = QColor(first), QColor(second)
    channels = (
        round(a.red() + (b.red() - a.red()) * amount),
        round(a.green() + (b.green() - a.green()) * amount),
        round(a.blue() + (b.blue() - a.blue()) * amount),
    )
    return "#{:02X}{:02X}{:02X}".format(*channels)


def chevron_paths(color):
    folder = Path(tempfile.gettempdir()) / "GestureAssistantUi"
    result = {}
    try:
        folder.mkdir(parents=True, exist_ok=True)
        shapes = (("down", ((6, 9), (12, 15), (18, 9))), ("up", ((6, 15), (12, 9), (18, 15))))
        for name, points in shapes:
            path = folder / f"chevron2_{name}_{color.lstrip('#')}.png"
            if not path.exists():
                pixmap = QPixmap(24, 24)
                pixmap.fill(Qt.GlobalColor.transparent)
                painter = QPainter(pixmap)
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                pen = QPen(QColor(color), 2)
                pen.setCapStyle(Qt.PenCapStyle.RoundCap)
                pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
                painter.setPen(pen)
                painter.drawPolyline([QPointF(x, y) for x, y in points])
                painter.end()
                if not pixmap.save(str(path), "PNG"):
                    return {}
            result[name] = path.as_posix()
    except OSError:
        return {}
    return result


class ComboBox(QComboBox):
    '''Lista zmienia wartość tylko po rozwinięciu; kółko przewija stronę.'''

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMaxVisibleItems(12)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.currentIndexChanged.connect(lambda _index: self.setToolTip(self.currentText()))

    def wheelEvent(self, event):
        event.ignore()

    def showPopup(self):
        metrics = self.fontMetrics()
        widest = max((metrics.horizontalAdvance(self.itemText(i)) for i in range(self.count())), default=0)
        self.view().setMinimumWidth(max(self.width(), widest + 64))
        super().showPopup()


class Toggle(QCheckBox):
    '''Przełącznik z animacją i zawijaniem tekstu; API takie samo jak QCheckBox.'''

    TEXT_LEFT = 54

    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self._position = 0.0
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.valueChanged.connect(self._set_position)
        self.toggled.connect(self._animate)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        policy = self.sizePolicy()
        policy.setHeightForWidth(True)
        policy.setHorizontalPolicy(QSizePolicy.Policy.Preferred)
        self.setSizePolicy(policy)

    def _set_position(self, value):
        self._position = float(value)
        self.update()

    def _animate(self, checked):
        target = 1.0 if checked else 0.0
        self._animation.stop()
        if not self.isVisible():
            self._set_position(target)
            return
        self._animation.setStartValue(self._position)
        self._animation.setEndValue(target)
        self._animation.start()

    def showEvent(self, event):
        super().showEvent(event)
        self._set_position(1.0 if self.isChecked() else 0.0)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def hasHeightForWidth(self):
        return bool(self.text())

    def heightForWidth(self, width):
        if not self.text():
            return 28
        flags = int(Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap)
        rect = self.fontMetrics().boundingRect(
            0, 0, max(40, width - self.TEXT_LEFT), 10000, flags, self.text()
        )
        return max(28, rect.height() + 12)

    def sizeHint(self):
        width = self.TEXT_LEFT + self.fontMetrics().horizontalAdvance(self.text()) + 8
        return QSize(width, self.heightForWidth(width))

    def minimumSizeHint(self):
        words = self.text().split() or [""]
        longest = max(self.fontMetrics().horizontalAdvance(word) for word in words)
        return QSize(self.TEXT_LEFT + longest + 8, 28)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        enabled = self.isEnabled()
        edge = QColor(mix(tokens.BORDER, tokens.ACCENT, self._position))
        fill = QColor(mix(tokens.FIELD, tokens.ACCENT, self._position))
        knob = QColor(mix(tokens.SECONDARY, tokens.ON_ACCENT, self._position))
        if not enabled:
            for color in (edge, fill, knob):
                color.setAlphaF(0.4)
        top = 4
        rect = QRectF(1.5, top + 0.5, 37, 19)
        painter.setPen(QPen(edge, 1.5))
        painter.setBrush(fill)
        painter.drawRoundedRect(rect, 9.5, 9.5)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(knob)
        painter.drawEllipse(QRectF(5 + 18 * self._position, top + 4, 12, 12))
        if self.hasFocus():
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(tokens.MAGENTA), 1.5))
            painter.drawRoundedRect(rect.adjusted(-2.5, -2.5, 2.5, 2.5), 12, 12)
        if self.text():
            painter.setPen(QColor(tokens.TEXT if enabled else tokens.SECONDARY))
            painter.drawText(
                QRectF(self.TEXT_LEFT, 0, self.width() - self.TEXT_LEFT, self.height()),
                int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft | Qt.TextFlag.TextWordWrap),
                self.text(),
            )


class FadeStack(QStackedWidget):
    '''Stos stron z krótkim pojawianiem się nowej strony.'''

    def __init__(self, parent=None):
        super().__init__(parent)
        self._animation = None
        self._target = None

    def _finish(self):
        if self._target is not None:
            self._target.setGraphicsEffect(None)
        self._animation = None
        self._target = None

    def setCurrentIndex(self, index):
        if index == self.currentIndex() or not self.isVisible():
            super().setCurrentIndex(index)
            return
        if self._animation is not None:
            self._animation.stop()
            self._finish()
        super().setCurrentIndex(index)
        page = self.currentWidget()
        if page is None:
            return
        effect = QGraphicsOpacityEffect(page)
        effect.setOpacity(0.0)
        page.setGraphicsEffect(effect)
        animation = QPropertyAnimation(effect, b"opacity", self)
        animation.setDuration(180)
        animation.setStartValue(0.0)
        animation.setEndValue(1.0)
        animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        animation.finished.connect(self._finish)
        self._animation, self._target = animation, page
        animation.start()


class ExpiringLabel(QLabel):
    '''Komunikat, który sam znika: domyślnie po 5 s, błędy po 10 s.'''

    def __init__(self, text="", parent=None):
        super().__init__("", parent)
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._expire)
        self.set_timed(text, 5000)

    def _expire(self):
        super().setText("")

    def set_timed(self, text, milliseconds):
        super().setText(text)
        self._timer.stop()
        if text:
            self._timer.start(milliseconds)

    def setText(self, text):
        self.set_timed(text, 5000)


class SpinBox(QSpinBox):
    '''Pole liczbowe, które nie reaguje na kółko myszy.'''

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setKeyboardTracking(False)

    def wheelEvent(self, event):
        event.ignore()


class DoubleSpinBox(QDoubleSpinBox):
    '''Pole liczbowe z ułamkami, które nie reaguje na kółko myszy.'''

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setKeyboardTracking(False)

    def wheelEvent(self, event):
        event.ignore()


def flatten_scroll(area):
    '''Usuwa własne tło obszaru przewijania, żeby wyglądał tak samo na każdym komputerze.'''
    area.setFrameShape(QFrame.Shape.NoFrame)
    area.setAutoFillBackground(False)
    area.viewport().setAutoFillBackground(False)
    area.viewport().setObjectName("ScrollViewport")
    content = area.widget()
    if content is not None:
        content.setAutoFillBackground(False)
        if not content.objectName():
            content.setObjectName("ScrollContent")
