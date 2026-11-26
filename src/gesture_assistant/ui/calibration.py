import json

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QGroupBox, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from src.gesture_assistant.gestures.capture import SampleDetector
from src.gesture_assistant.gestures.personal import MOVES, PAIR, SINGLE, valid_row
from src.gesture_assistant.ui.camera_view import CameraView
from src.gesture_assistant.ui.display_names import GESTURES
from src.gesture_assistant.ui.widgets import FadeStack, Toggle

SAMPLE_COUNT = 10
SECTIONS = (
    ("Gesty jednej dłoni", SINGLE),
    ("Gesty dwóch dłoni", PAIR),
    ("Ruchy otwartej dłoni", MOVES),
)
ALL_SIGNALS = (*SINGLE, *PAIR, *MOVES)


def text_label(text, role="secondary", wrap=True):
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setWordWrap(wrap)
    widget.setProperty("role", role)
    return widget


def put(widget, text):
    if widget.text() != text:
        widget.setText(text)


def set_state(widget, name, value):
    if widget.property(name) != value:
        widget.setProperty(name, value)
        widget.style().unpolish(widget)
        widget.style().polish(widget)


class CalibrationPage(QWidget):
    def __init__(self, window):
        super().__init__(window)
        self.window = window
        self.settings = QSettings("GestureAssistant", "GestureAssistant")
        self.capture_session = False
        self.signal = None
        self.detector = None
        self.slots = []
        self.selected = None
        self.warning = ""
        self.source = 0
        self.session_orientation = (False, False)
        self.enabled = self.option("Używaj mojej kalibracji", "enabled")
        self.mirror = self.option("Odbicie lustrzane", "mirror")
        self.rotate = self.option("Obrót kamery o 180°", "rotate")
        self.mirror.hide()
        self.rotate.hide()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.views = FadeStack()
        self.views.addWidget(self._build_chooser())
        self.views.addWidget(self._build_session())
        layout.addWidget(self.views)
        self.refresh_tiles()

    def option(self, text, key):
        control = Toggle(text, self)
        control.setChecked(self.settings.value(key, False, type=bool))
        control.toggled.connect(lambda checked: self.settings.setValue(key, checked))
        return control

    def orientation(self):
        return self.mirror.isChecked(), self.rotate.isChecked()

    def key(self, source, orientation):
        return f"samples/{source}-{int(orientation[0])}-{int(orientation[1])}"

    def load(self, source, orientation):
        try:
            data = json.loads(self.settings.value(self.key(source, orientation), "{}", type=str))
        except (ValueError, TypeError):
            return {}
        if not isinstance(data, dict):
            return {}
        return {g.value: rows for g in ALL_SIGNALS if isinstance(rows := data.get(g.value), list)
                and len(rows) == SAMPLE_COUNT and all(valid_row(g, row) for row in rows)}

    def _build_chooser(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(18)
        top = QHBoxLayout()
        heading = QVBoxLayout()
        heading.setSpacing(4)
        heading.addWidget(text_label("Kalibracja", "title"))
        heading.addWidget(text_label(
            "Wybierz gest lub ruch. Kamera włączy się sama i wyłączy po wyjściu z kalibracji. "
            "Kalibracja nie wykonuje żadnych akcji."))
        top.addLayout(heading, 1)
        top.addWidget(self.enabled, 0, Qt.AlignmentFlag.AlignTop)
        layout.addLayout(top)
        self.notice = text_label("", "error")
        layout.addWidget(self.notice)
        self.tiles = {}
        for title, items in SECTIONS:
            group = QGroupBox(title)
            grid = QGridLayout(group)
            grid.setSpacing(12)
            for column in range(3):
                grid.setColumnStretch(column, 1)
            for index, item in enumerate(items):
                tile = QPushButton()
                tile.setProperty("tile", True)
                tile.setCursor(Qt.CursorShape.PointingHandCursor)
                tile.setMinimumHeight(68)
                tile.clicked.connect(lambda checked=False, value=item.value: self.open_signal(value))
                grid.addWidget(tile, index // 3, index % 3)
                self.tiles[item.value] = tile
            layout.addWidget(group)
        layout.addStretch()
        return page

    def _build_session(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        top = QHBoxLayout()
        top.setSpacing(14)
        back = QPushButton("← Wszystkie gesty")
        back.clicked.connect(self.back)
        top.addWidget(back)
        self.title = text_label("", "title", wrap=False)
        top.addWidget(self.title, 1)
        layout.addLayout(top)
        body = QHBoxLayout()
        body.setSpacing(24)
        viewport = QFrame()
        viewport.setProperty("role", "viewport")
        viewport_layout = QVBoxLayout(viewport)
        viewport_layout.setContentsMargins(1, 1, 1, 1)
        self.preview = CameraView()
        viewport_layout.addWidget(self.preview)
        body.addWidget(viewport, 1)

        rail = QWidget()
        rail.setFixedWidth(360)
        rail_layout = QVBoxLayout(rail)
        rail_layout.setContentsMargins(0, 0, 0, 0)
        rail_layout.setSpacing(14)
        self.instruction = text_label("")
        rail_layout.addWidget(self.instruction)
        self.detect = text_label("", "status")
        self.detect.setMargin(10)
        rail_layout.addWidget(self.detect)
        group = QGroupBox("Próbki")
        group_layout = QVBoxLayout(group)
        group_layout.setSpacing(12)
        self.counter = text_label("0 / 10", "title", wrap=False)
        self.set_note = text_label("")
        group_layout.addWidget(self.counter)
        slot_grid = QGridLayout()
        slot_grid.setSpacing(8)
        self.slot_buttons = []
        for index in range(SAMPLE_COUNT):
            button = QPushButton(str(index + 1))
            button.setProperty("slot", "empty")
            button.clicked.connect(lambda checked=False, i=index: self.select_slot(i))
            slot_grid.addWidget(button, index // 5, index % 5)
            self.slot_buttons.append(button)
        group_layout.addLayout(slot_grid)
        group_layout.addWidget(self.set_note)
        rail_layout.addWidget(group)
        self.save_button = QPushButton("Zapisz próbkę")
        self.save_button.setProperty("primary", True)
        self.save_button.clicked.connect(self.save_candidate)
        self.discard_button = QPushButton("Odrzuć wykonany gest")
        self.discard_button.clicked.connect(self.discard_candidate)
        self.delete_button = QPushButton("Usuń ostatnią próbkę")
        self.delete_button.clicked.connect(self.delete_sample)
        self.clear_button = QPushButton("Wyczyść cały zestaw")
        self.clear_button.clicked.connect(self.clear_set)
        for button in (self.save_button, self.discard_button, self.delete_button, self.clear_button):
            rail_layout.addWidget(button)
        rail_layout.addStretch()
        body.addWidget(rail)
        layout.addLayout(body, 1)
        return page

    def showEvent(self, event):
        super().showEvent(event)
        if self.views.currentIndex() == 0:
            self.refresh_tiles()

    def refresh_tiles(self):
        saved = self.load(self.window._camera_index.value(), self.orientation())
        for value, tile in self.tiles.items():
            ready = value in saved
            name = GESTURES[value][0]
            tile.setText(f"{name}\n{'Gotowe · 10 / 10 próbek' if ready else 'Nie skalibrowano'}")
            set_state(tile, "ready", ready)

    def open_signal(self, value):
        window = self.window
        if window._worker is not None or window._runtime.is_running:
            self.notice.setText("Wyłącz kamerę w zakładce Sterowanie i spróbuj ponownie.")
            return
        self.notice.setText("")
        self.signal = value
        self.source = window._camera_index.value()
        self.session_orientation = self.orientation()
        saved = self.load(self.source, self.session_orientation).get(value, [])
        self.slots = [(list(row), None) for row in saved]
        self.warning = ""
        self.selected = None
        self.detector = SampleDetector(value)
        self.title.setText(GESTURES[value][0])
        self.instruction.setText(GESTURES[value][1])
        self.refresh_session()
        self.views.setCurrentIndex(1)
        self.capture_session = True
        window._demo = True
        window._start_analysis()
        if window._worker is None:
            self.capture_session = window._demo = False
            self.detect.setText(window._error_label.text() or "Nie uruchomiono kamery.")

    def back(self):
        self.deactivate()
        self.refresh_tiles()

    def deactivate(self):
        if self.capture_session and self.window._worker is not None:
            self.window._stop_analysis()
        if self.detector is not None:
            self.detector.reset()
        if self.views.currentIndex() != 0:
            self.views.setCurrentIndex(0)
            self.refresh_tiles()

    def finished(self):
        if not self.capture_session:
            return
        self.capture_session = False
        self.preview.clear()
        if self.detector is not None:
            self.detector.reset()
        if self.window._failed:
            self.detect.setText(self.window._error_label.text() or "Błąd kamery.")
        self.refresh_session()

    def observe(self, frame, result):
        if not self.capture_session or self.detector is None:
            return
        height, width = frame.shape[:2]
        hands = tuple(hand for hand in result.hands if len(hand.landmarks) == 21)
        if self.isVisible():
            self.preview.set_frame(frame, hands)
        self.detector.update(hands, result.timestamp_ms, width, height)
        self.refresh_session()

    def select_slot(self, index):
        if index >= len(self.slots):
            return
        self.selected = None if self.selected == index else index
        self.refresh_session()

    def save_candidate(self):
        candidate = self.detector.candidate if self.detector else None
        if candidate is None:
            return
        row, area = candidate
        if self.selected is not None:
            self.slots[self.selected] = (row, area)
            self.selected = None
        else:
            if len(self.slots) >= SAMPLE_COUNT:
                return
            known = all(zone is not None for _, zone in self.slots)
            if (area is not None and known and len(self.slots) == SAMPLE_COUNT - 1
                    and len({zone for _, zone in self.slots} | {area}) < 3):
                self.warning = "Ostatnią próbkę pokaż w innym obszarze obrazu."
                self.refresh_session()
                return
            self.slots.append((row, area))
        self.warning = ""
        self.detector.reset()
        self.persist()
        self.refresh_session()

    def discard_candidate(self):
        self.warning = ""
        if self.detector is not None:
            self.detector.reset()
        self.refresh_session()

    def delete_sample(self):
        if not self.slots:
            return
        del self.slots[self.selected if self.selected is not None else -1]
        self.warning = ""
        self.selected = None
        self.persist()
        self.refresh_session()

    def clear_set(self):
        self.warning = ""
        self.slots.clear()
        self.selected = None
        self.persist()
        self.refresh_session()

    def persist(self):
        samples = self.load(self.source, self.session_orientation)
        if len(self.slots) == SAMPLE_COUNT:
            samples[self.signal] = [row for row, _ in self.slots]
        else:
            samples.pop(self.signal, None)
        self.settings.setValue(self.key(self.source, self.session_orientation), json.dumps(samples))
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            self.warning = "Nie udało się zapisać próbek w ustawieniach systemu."

    def refresh_session(self):
        if self.signal is None:
            return
        count = len(self.slots)
        candidate = self.detector.candidate if self.detector else None
        for index, button in enumerate(self.slot_buttons):
            state = "empty" if index >= count else "selected" if index == self.selected else "full"
            set_state(button, "slot", state)
        put(self.counter, f"{count} / {SAMPLE_COUNT}")
        if count == SAMPLE_COUNT:
            note = "Zestaw kompletny i zapisany. Włącz „Używaj mojej kalibracji” i uruchom nową sesję."
        elif self.selected is not None:
            note = "Wybrana próbka zostanie zastąpiona następną wykonaną."
        else:
            note = "Zestaw niekompletny — zostanie użyty dopiero po zebraniu 10 próbek."
        put(self.set_note, self.warning or note)
        replace = self.selected is not None
        put(self.save_button, "Zamień wybraną próbkę" if replace else "Zapisz próbkę")
        self.save_button.setEnabled(candidate is not None and (replace or count < SAMPLE_COUNT))
        self.discard_button.setEnabled(candidate is not None)
        put(self.delete_button, "Usuń wybraną próbkę" if replace else "Usuń ostatnią próbkę")
        self.delete_button.setEnabled(count > 0)
        self.clear_button.setEnabled(count > 0)
        if not self.capture_session:
            return
        if candidate is not None:
            put(self.detect, "Wykryto wykonanie. Kliknij „Zapisz próbkę”, odrzuć je albo wykonaj ponownie.")
        elif self.detector.state == "hold":
            put(self.detect, "Trzymaj pozycję nieruchomo…" if not self.detector.is_motion
                else "Wykonaj jeden płynny ruch w całości.")
        else:
            put(self.detect, "Pokaż dłonie do kamery." if self.detector.hands_needed == 2
                else "Pokaż dłoń do kamery.")
