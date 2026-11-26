"""Poprawki wersji 5: kamera w ustawieniach, profil nad obrazem, widoczny stan, nowa kalibracja.
Uruchom w katalogu projektu po apply_redesign_v4.py: python apply_redesign_v5.py"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACKAGE = ROOT / "src" / "gesture_assistant"
UI = PACKAGE / "ui"
TESTS = ROOT / "tests"

PREVIEW = r"""    def _build_preview_tab(self) -> None:
        tab = QWidget()
        for item in (self._context_label, self._effective_action_label, self._action_label):
            item.setTextFormat(Qt.TextFormat.PlainText)
        for item in (self._diagnostic_label, self._context_label, self._effective_action_label,
                     self._action_label, self._error_label):
            item.setWordWrap(True)
        self._error_label.setTextFormat(Qt.TextFormat.PlainText)
        self._error_label.setProperty("role", "error")
        self._status_label.setProperty("role", "status")
        self._status_label.setWordWrap(True)
        self._status_label.setMargin(8)
        self._control_status = QLabel("Kamera nieaktywna")
        self._control_status.setProperty("role", "status")
        self._control_status.setWordWrap(True)
        self._control_status.setMargin(8)
        self._hold_status = QLabel("Przytrzymanie: —")
        self._hold_status.setProperty("role", "secondary")

        self._mirror_button = QPushButton("Lustro")
        self._mirror_button.setCheckable(True)
        self._mirror_button.setToolTip("Odbij obraz kamery w poziomie")
        self._rotate_button = QPushButton("Obrót 180°")
        self._rotate_button.setCheckable(True)
        self._rotate_button.setToolTip("Odwróć obraz kamery do góry nogami")
        self._start_button.setText("Włącz kamerę")
        self._start_button.setProperty("primary", True)
        self._stop_button.hide()

        profile_label = QLabel("Profil")
        profile_label.setProperty("role", "secondary")
        self._mode_combo.setMinimumWidth(240)
        top = QHBoxLayout()
        top.setSpacing(12)
        top.addWidget(profile_label)
        top.addWidget(self._mode_combo)
        top.addStretch()
        top.addWidget(self._mirror_button)
        top.addWidget(self._rotate_button)

        viewport = QFrame()
        viewport.setProperty("role", "viewport")
        viewport_layout = QVBoxLayout(viewport)
        viewport_layout.setContentsMargins(1, 1, 1, 1)
        viewport_layout.addWidget(self._camera_view)
        controls = QHBoxLayout()
        controls.setSpacing(12)
        for button in (self._start_button, self._pause_button, self._live_toggle_button):
            controls.addWidget(button, 1)
        stage = QVBoxLayout()
        stage.setSpacing(14)
        stage.addLayout(top)
        stage.addWidget(viewport, 1)
        stage.addLayout(controls)

        diag_group = QGroupBox("Stan rozpoznawania")
        diag_layout = QVBoxLayout()
        diag_layout.setSpacing(6)
        for widget in (self._control_status, self._status_label, self._diagnostic_label,
                       self._context_label, self._effective_action_label, self._hold_status,
                       self._action_label, self._error_label):
            diag_layout.addWidget(widget)
        diag_group.setLayout(diag_layout)

        inspector = QWidget()
        inspector.setObjectName("TrainingInspector")
        side = QVBoxLayout(inspector)
        side.setContentsMargins(0, 0, 10, 0)
        side.addWidget(diag_group)
        side.addStretch()
        inspector_scroll = QScrollArea()
        inspector_scroll.setWidgetResizable(True)
        inspector_scroll.setFrameShape(QFrame.Shape.NoFrame)
        inspector_scroll.setFixedWidth(420)
        inspector_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inspector_scroll.setWidget(inspector)

        layout = QHBoxLayout(tab)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(28)
        layout.addLayout(stage, 1)
        layout.addWidget(inspector_scroll)
        self._tabs.addTab(tab, "Podgląd i diagnostyka")
"""
CALIBRATION = r"""import json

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
"""
CAPTURE = r"""import math
from collections import deque

from src.gesture_assistant.gestures.definitions import GestureConfig, Motion, Quality
from src.gesture_assistant.gestures.personal import (
    MOVES,
    PAIR,
    features,
    motion_sample,
    pair_features,
    palm_center,
)
from src.gesture_assistant.gestures.quality import inspect_hand

STABLE_MS = 500
STABLE_FRAMES = 6
STABLE_SPREAD = 0.05
MAX_GAP_MS = 250
TRAIL_MS = 3000
NEW_MOVE_GAP_MS = 400
MOVE_VALUES = {move.value for move in MOVES}
PAIR_VALUES = {gesture.value for gesture in PAIR}


class SampleDetector:
    '''Wykrywa wykonany gest lub ruch i trzyma kandydata na próbkę do decyzji użytkownika.'''

    def __init__(self, signal):
        self.signal = signal
        self.is_motion = signal in MOVE_VALUES
        self.hands_needed = 2 if signal in PAIR_VALUES else 1
        self.config = GestureConfig()
        self.candidate = None
        self.state = "idle"
        self._frames = deque()
        self._stable = False
        self._candidate_end = None

    def reset(self):
        self.candidate = None
        self.state = "idle"
        self._frames.clear()
        self._stable = False
        self._candidate_end = None

    def update(self, hands, timestamp_ms, width, height):
        usable = len(hands) == self.hands_needed and all(
            inspect_hand(hand, width, height, self.config)[0] == Quality.VALID for hand in hands
        )
        if not usable:
            self._frames.clear()
            self._stable = False
        elif self.is_motion:
            self._update_motion(hands[0], timestamp_ms)
        else:
            self._update_pose(hands, timestamp_ms, width, height)
        if self.candidate is not None:
            self.state = "ready"
        else:
            self.state = "hold" if usable else "idle"
        return self.state

    def _push(self, timestamp_ms, value):
        if self._frames and timestamp_ms - self._frames[-1][0] > MAX_GAP_MS:
            self._frames.clear()
            self._stable = False
        if self._frames and timestamp_ms <= self._frames[-1][0]:
            return False
        self._frames.append((timestamp_ms, value))
        limit = TRAIL_MS if self.is_motion else 2 * STABLE_MS
        while self._frames and timestamp_ms - self._frames[0][0] > limit:
            self._frames.popleft()
        return True

    def _update_pose(self, hands, timestamp_ms, width, height):
        vector = (features(hands[0], width, height) if self.hands_needed == 1
                  else pair_features(hands, width, height))
        if vector is None:
            self._frames.clear()
            self._stable = False
            return
        if not self._push(timestamp_ms, vector):
            return
        recent = [value for stamp, value in self._frames if stamp >= timestamp_ms - STABLE_MS]
        covers = self._frames[0][0] <= timestamp_ms - STABLE_MS + 80
        stable = False
        if len(recent) >= STABLE_FRAMES and covers:
            size = len(recent[0])
            mean = [sum(row[i] for row in recent) / len(recent) for i in range(size)]
            spread = max(math.dist(row, mean) / math.sqrt(size) for row in recent)
            stable = spread <= STABLE_SPREAD
        if stable and not self._stable:
            wrists = [hand.landmarks[0] for hand in hands]
            area = tuple(
                min(2, max(0, int(3 * sum(getattr(w, axis) for w in wrists) / len(wrists))))
                for axis in ("x", "y")
            )
            self.candidate = (list(vector), area)
        self._stable = stable

    def _update_motion(self, hand, timestamp_ms):
        if not self._push(timestamp_ms, palm_center(hand)):
            return
        trail = list(self._frames)
        for start in range(max(0, len(trail) - 3)):
            row = motion_sample(Motion(self.signal), trail[start:])
            if row is not None:
                break
        else:
            return
        fresh = self._candidate_end is None or timestamp_ms - self._candidate_end > NEW_MOVE_GAP_MS
        if self.candidate is None or fresh or row[0] >= self.candidate[0][0]:
            self.candidate = (row, None)
        self._candidate_end = timestamp_ms
"""
TEST_CAPTURE = r"""from dataclasses import replace

from src.gesture_assistant.gestures.capture import SampleDetector
from src.gesture_assistant.gestures.definitions import Gesture
from tests.gesture_samples import sample


def shifted(hand, dx=0.0, dy=0.0):
    points = tuple(replace(point, x=point.x + dx, y=point.y + dy) for point in hand.landmarks)
    return replace(hand, landmarks=points)


def test_pose_candidate_appears_after_stable_hold_and_survives_release():
    detector = SampleDetector("FIST")
    hand = sample(Gesture.FIST)
    states = [detector.update((hand,), i * 50, 640, 480) for i in range(14)]
    assert states[0] == "hold"
    assert states[-1] == "ready"
    row, area = detector.candidate
    assert len(row) == 42 and len(area) == 2
    assert detector.update((), 800, 640, 480) == "ready"
    detector.reset()
    assert detector.candidate is None and detector.state == "idle"


def test_changing_hand_shape_is_not_a_pose_candidate():
    detector = SampleDetector("FIST")
    for i in range(20):
        gesture = Gesture.FIST if i % 2 else Gesture.OPEN_PALM
        detector.update((sample(gesture),), i * 50, 640, 480)
    assert detector.candidate is None


def test_pair_needs_two_hands():
    detector = SampleDetector("DOUBLE_FIST")
    left, right = sample(Gesture.FIST, "Left", dx=-0.2), sample(Gesture.FIST, "Right", dx=0.2)
    assert detector.update((left,), 0, 640, 480) == "idle"
    for i in range(14):
        detector.update((left, right), 100 + i * 50, 640, 480)
    assert detector.candidate is not None and len(detector.candidate[0]) == 86


def test_swipe_candidate_waits_for_user_decision_and_rejects_jitter():
    detector = SampleDetector("SWIPE_RIGHT")
    for i in range(8):
        detector.update((shifted(sample(Gesture.OPEN_PALM), dx=0.05 * i),), i * 60, 640, 480)
    assert detector.candidate is not None
    row, area = detector.candidate
    assert area is None and row[0] >= 0.25
    assert detector.update((), 700, 640, 480) == "ready"
    wrong = SampleDetector("SWIPE_LEFT")
    for i in range(8):
        wrong.update((shifted(sample(Gesture.OPEN_PALM), dx=0.05 * i),), i * 60, 640, 480)
    assert wrong.candidate is None
"""
TILE_QSS = r"""    QPushButton[tile="true"] {{ text-align: left; background: {t.SURFACE}; border: 1px solid {soft};
        border-radius: 14px; padding: 14px 18px; }}
    QPushButton[tile="true"]:hover {{ background: {hover}; border-color: {t.MAGENTA}; }}
    QPushButton[tile="true"][ready="true"] {{ background: {wash}; border-color: {dim}; }}
    QPushButton[slot] {{ min-width: 38px; max-width: 38px; min-height: 38px; max-height: 38px;
        padding: 0; border-radius: 19px; border: 1px solid {t.BORDER}; color: {t.SECONDARY}; }}
    QPushButton[slot="full"] {{ background: {t.ACCENT}; color: {t.ON_ACCENT}; border-color: {t.ACCENT}; }}
    QPushButton[slot="selected"] {{ background: {t.MAGENTA}; color: {t.ON_ACCENT}; border-color: {t.MAGENTA}; }}
"""


def fail(message):
    print("BŁĄD:", message)
    print("Nic nie zostało zmienione.")
    sys.exit(1)


def replace_exact(text, old, new, label):
    if text.count(old) != 1:
        fail(f"nie znaleziono fragmentu: {label} (czy nałożono wersje 3 i 4?)")
    return text.replace(old, new)


def main_window(text):
    text = re.sub(
        r"    def _build_preview_tab\(self\) -> None:\n.*?        self\._tabs\.addTab\(tab, \"Podgląd i diagnostyka\"\)\n",
        lambda m: PREVIEW,
        text,
        count=1,
        flags=re.S,
    )
    if "profile_label" not in text:
        fail("nie znaleziono zakładki podglądu")
    return replace_exact(text, '"index", "Numer kamery"', '"index", "Kamera"', "nazwa pola kamery")


def theme(text):
    if 'QPushButton[tile="true"]' in text:
        fail("wersja 5 jest już nałożona")
    anchor = "    QPushButton:focus {{ border-color: {t.MAGENTA}; }}\n"
    return replace_exact(text, anchor, anchor + TILE_QSS, "styl przycisków")


def workspace(text):
    text = replace_exact(
        text,
        "    def navigate(self, index):\n        self.pages.setCurrentIndex(index)\n",
        "    def navigate(self, index):\n        if index != 3:\n            self.calibration.deactivate()\n"
        "        self.pages.setCurrentIndex(index)\n",
        "przechodzenie między stronami",
    )
    return replace_exact(text, "body_layout.setContentsMargins(32, 26, 32, 26)",
                         "body_layout.setContentsMargins(32, 18, 32, 18)", "marginesy strony")


def main():
    if not (ROOT / "main.py").is_file() or not UI.is_dir():
        fail("uruchom skrypt w katalogu projektu, obok main.py")
    result = {}
    for path, function in ((UI / "main_window.py", main_window), (UI / "theme.py", theme),
                           (UI / "workspace.py", workspace)):
        if not path.is_file():
            fail(f"brak pliku {path.relative_to(ROOT)}")
        result[path] = function(path.read_text(encoding="utf-8"))
    result[UI / "calibration.py"] = CALIBRATION
    result[PACKAGE / "gestures" / "capture.py"] = CAPTURE
    if TESTS.is_dir():
        result[TESTS / "test_capture.py"] = TEST_CAPTURE
    for path, text in result.items():
        compile(text, str(path), "exec")
    backup = ROOT / "_backup_redesign_v5"
    backup.mkdir(exist_ok=True)
    for path in result:
        if path.exists():
            shutil.copy2(path, backup / path.name)
    for path, text in result.items():
        path.write_text(text, encoding="utf-8", newline="\n")
    print("Gotowe. Kopie starych plików: _backup_redesign_v5")


main()
