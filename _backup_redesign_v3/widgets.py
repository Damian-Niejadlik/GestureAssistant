import tempfile
from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve, QPointF, QPropertyAnimation, QRectF, QSize, Qt, QVariantAnimation,
)
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QCheckBox, QComboBox, QGraphicsOpacityEffect, QStackedWidget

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

    def wheelEvent(self, event):
        event.ignore()


class Toggle(QCheckBox):
    '''Przełącznik z animacją; API takie samo jak QCheckBox.'''

    def __init__(self, text="", parent=None):
        super().__init__(text, parent)
        self._position = 0.0
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.valueChanged.connect(self._set_position)
        self.toggled.connect(self._animate)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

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

    def sizeHint(self):
        metrics = self.fontMetrics()
        text = metrics.horizontalAdvance(self.text()) + 14 if self.text() else 0
        return QSize(46 + text, max(28, metrics.height() + 8))

    def minimumSizeHint(self):
        return self.sizeHint()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        enabled = self.isEnabled()
        off = mix(tokens.RAISED, tokens.TEXT, 0.14)
        track = QColor(mix(off, tokens.ACCENT, self._position))
        knob = QColor(mix(tokens.SECONDARY, tokens.ON_ACCENT, self._position))
        if not enabled:
            track.setAlphaF(0.4)
            knob.setAlphaF(0.5)
        top = (self.height() - 20) / 2
        rect = QRectF(1, top, 38, 20)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(track)
        painter.drawRoundedRect(rect, 6, 6)
        painter.setBrush(knob)
        painter.drawRoundedRect(QRectF(4 + 18 * self._position, top + 3, 14, 14), 4, 4)
        if self.hasFocus():
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor(tokens.MAGENTA), 1.5))
            painter.drawRoundedRect(rect.adjusted(-2, -2, 2, 2), 8, 8)
        if self.text():
            painter.setPen(QColor(tokens.TEXT if enabled else tokens.SECONDARY))
            painter.drawText(
                QRectF(54, 0, self.width() - 54, self.height()),
                int(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft),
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
