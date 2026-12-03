import csv
from copy import deepcopy
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QSettings, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QMenu, QMessageBox, QPushButton, QScrollArea, QSystemTrayIcon, QVBoxLayout, QWidget,
)

from src.gesture_assistant.ui import tokens
from src.gesture_assistant.ui.appearance import AppearancePage
from src.gesture_assistant.ui.calibration import CalibrationPage
from src.gesture_assistant.ui.display_names import PROFILES, action_name
from src.gesture_assistant.ui.widgets import ComboBox, FadeStack, Toggle, flatten_scroll


def label(text, role="secondary"):
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    widget.setWordWrap(True)
    widget.setProperty("role", role)
    return widget


def panel():
    frame = QFrame()
    frame.setProperty("role", "panel")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(22, 20, 22, 20)
    layout.setSpacing(tokens.SPACE)
    return frame, layout


def scroll(widget):
    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    area.setWidget(widget)
    return area


def section(title, subtitle, body):
    page = QWidget()
    layout = QVBoxLayout(page)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(6)
    layout.addWidget(label(title, "title"))
    layout.addWidget(label(subtitle))
    layout.addSpacing(16)
    layout.addWidget(body, 1)
    body.show()
    return page


def app_icon():
    icon_path = Path(__file__).resolve().parents[3] / "gesture_assistant.ico"
    if icon_path.is_file():
        icon = QIcon(str(icon_path))
        if not icon.isNull():
            return icon
    image = QPixmap(32, 32)
    image.fill(QColor(tokens.BACKGROUND))
    painter = QPainter(image)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(QPen(QColor(tokens.ACCENT), 2))
    painter.drawRoundedRect(4, 4, 24, 24, 6, 6)
    painter.drawLine(9, 19, 14, 12)
    painter.drawLine(14, 12, 19, 21)
    painter.drawLine(19, 21, 23, 14)
    painter.end()
    return QIcon(image)


class Workspace(QWidget):
    PAGES = ("Sterowanie", "Historia", "Ustawienia", "Kalibracja")

    def __init__(self, window):
        super().__init__(window)
        self.window = window
        window.setMinimumSize(1260, 720)
        preview, bindings, parameters = (window._tabs.widget(i) for i in range(3))
        while window._tabs.count():
            window._tabs.removeTab(0)
        self.setObjectName("Workspace")
        self._state_text = ""
        icon = app_icon()
        window.setWindowIcon(icon)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_header(icon))

        self.pages = FadeStack()
        self.pages.addWidget(preview)
        self.pages.addWidget(self._build_history())
        self.pages.addWidget(self._build_settings(bindings, parameters))
        self.calibration = CalibrationPage(window)
        self.pages.addWidget(scroll(self.calibration))
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(32, 18, 32, 18)
        body_layout.addWidget(self.pages)
        root.addWidget(body, 1)

        self.visible_records = []
        self.navigate(0)
        self.refresh_history()
        self.refresh_dashboard()
        for area in window.findChildren(QScrollArea):
            flatten_scroll(area)
        self.tray = None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray = QSystemTrayIcon(icon, window)
            self.tray.setToolTip("GestureAssistant")
            menu = QMenu(window)
            menu.addAction("Pokaż okno", self.show_window)
            menu.addAction("Zakończ sesję", window._stop_analysis)
            menu.addAction("Zamknij aplikację", window.close)
            self.tray.setContextMenu(menu)
            self.tray.activated.connect(self.activate_tray)
            self.tray.show()

    def _build_header(self, icon):
        header = QFrame()
        header.setObjectName("Header")
        header.setFixedHeight(74)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(32, 0, 32, 0)
        layout.setSpacing(14)
        logo = QLabel()
        logo.setPixmap(icon.pixmap(28, 28))
        logo.setFixedSize(30, 30)
        layout.addWidget(logo)
        brand = label("Gesture Assistant", "brand")
        brand.setWordWrap(False)
        layout.addWidget(brand)
        layout.addStretch(1)
        segment = QFrame()
        segment.setObjectName("Segment")
        segment_layout = QHBoxLayout(segment)
        segment_layout.setContentsMargins(0, 0, 0, 0)
        segment_layout.setSpacing(6)
        self.nav = []
        for index, text in enumerate(self.PAGES):
            button = QPushButton(text)
            button.setCheckable(True)
            button.setProperty("nav", "seg")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda checked=False, i=index: self.navigate(i))
            segment_layout.addWidget(button)
            self.nav.append(button)
        layout.addWidget(segment)
        layout.addStretch(1)
        self.state_pill = QLabel("")
        self.state_pill.setProperty("role", "pill")
        layout.addWidget(self.state_pill)
        help_button = QPushButton("Pomoc")
        help_button.setProperty("ghost", True)
        help_button.clicked.connect(self.help)
        layout.addWidget(help_button)
        return header

    def _build_history(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        top = QHBoxLayout()
        top.addWidget(label("Historia sesji", "title"), 1)
        self.filter = ComboBox()
        self.filter.addItems(("Wszystkie wyniki", "Wykonane", "Symulacje", "Odmowy i błędy"))
        self.filter.setMinimumWidth(220)
        self.filter.currentIndexChanged.connect(self.refresh_history)
        top.addWidget(self.filter)
        layout.addLayout(top)
        body = QHBoxLayout()
        body.setSpacing(24)
        self.rows = QListWidget()
        self.rows.currentRowChanged.connect(self.details)
        body.addWidget(self.rows, 1)
        side, content = panel()
        side.setFixedWidth(340)
        content.addWidget(label("Szczegóły", "h3"))
        self.detail = label("Brak zapisanych wyników w tej sesji.")
        content.addWidget(self.detail)
        self.recent = label("Brak wykonanych akcji w tej sesji.", "caption")
        content.addStretch()
        content.addWidget(label("Ostatnio wykonane", "h3"))
        content.addWidget(self.recent)
        self.export_button = QPushButton("Eksportuj widoczne do CSV")
        self.export_button.clicked.connect(self.export)
        self.clear_button = QPushButton("Usuń historię sesji")
        self.clear_button.clicked.connect(self.clear)
        content.addWidget(self.export_button)
        content.addWidget(self.clear_button)
        body.addWidget(side)
        layout.addLayout(body, 1)
        return page

    def _build_settings(self, bindings, parameters):
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(32)
        rail = QFrame()
        rail.setProperty("role", "rail")
        rail.setFixedWidth(236)
        rail_layout = QVBoxLayout(rail)
        rail_layout.setContentsMargins(0, 0, 14, 0)
        rail_layout.setSpacing(4)
        rail_layout.addWidget(label("Ustawienia", "title"))
        rail_layout.addSpacing(14)
        self.settings_pages = FadeStack()
        self.settings_nav = []
        items = (
            ("Przypisania akcji", "Wybierz akcję dla każdego gestu i ruchu.", bindings),
            ("Gesty i ruchy", "Czułość, czas przytrzymania i przerwy między akcjami.", parameters),
            ("Kamera", "Urządzenie, liczba klatek i rozdzielczość.", self._build_camera_settings()),
            ("Bezpieczeństwo", "Dopuszczenie akcji wrażliwych i tryb symulacji.",
             self._build_confirmation_settings()),
            ("Zrzuty ekranu", "Folder zapisu i kopiowanie do schowka.",
             self._build_screenshot_settings()),
            ("Wygląd", "Kolory akcentu zapisane dla tego użytkownika.",
             scroll(AppearancePage(self.window))),
        )
        for index, (title, subtitle, body) in enumerate(items):
            button = QPushButton(title)
            button.setCheckable(True)
            button.setProperty("nav", "side")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda checked=False, i=index: self.show_settings(i))
            rail_layout.addWidget(button)
            self.settings_nav.append(button)
            self.settings_pages.addWidget(section(title, subtitle, body))
        rail_layout.addStretch()
        layout.addWidget(rail)
        layout.addWidget(self.settings_pages, 1)
        self.show_settings(0)
        return page

    def show_settings(self, index):
        self.settings_pages.setCurrentIndex(index)
        for i, button in enumerate(self.settings_nav):
            button.setChecked(i == index)

    def refresh_dashboard(self):
        window = self.window
        mode = window._config["mode"]
        if window._demo:
            state = "Demo · tylko podgląd"
        elif window._worker is None:
            state = "Kamera nieaktywna"
        elif not window._runtime.is_running:
            state = "Konsument akcji nieaktywny"
        elif window._runtime.safety.paused:
            state = "Akcje wstrzymane"
        elif window._runtime.executor.dry_run:
            state = "Symulacja włączona"
        else:
            state = "Sterowanie włączone"
        text = f"{PROFILES.get(mode, mode)}  ·  {state}"
        if text != self._state_text:
            self._state_text = text
            self.state_pill.setText(text)

    def show_window(self):
        self.window.showNormal()
        self.window.raise_()
        self.window.activateWindow()

    def activate_tray(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.show_window()

    def help(self):
        QMessageBox.information(self, "Pomoc", "Podgląd korzysta z prawdziwej kamery. "
                                "Demo nie wykonuje akcji. Do sterowania inną aplikacją "
                                "przełącz fokus na jej okno po wznowieniu akcji.")

    def navigate(self, index):
        if index != 3:
            self.calibration.deactivate()
        self.pages.setCurrentIndex(index)
        for i, button in enumerate(self.nav):
            button.setChecked(i == index)
        if index == 1:
            self.refresh_history()

    def _build_camera_settings(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.window._camera_settings_group)
        note = label("")
        save = QPushButton("Zapisz ustawienia kamery")
        save.setProperty("primary", True)
        save.clicked.connect(lambda: self._save_camera_settings(note))
        row = QHBoxLayout()
        row.addWidget(save)
        row.addStretch()
        layout.addLayout(row)
        layout.addWidget(note)
        layout.addStretch()
        return scroll(page)

    def _save_camera_settings(self, note):
        if self.window._demo:
            note.setText("Zakończ demo lub kalibrację przed zapisem.")
            return
        config = deepcopy(self.window._config)
        config["camera"] = {key: field.value()
                            for key, field in self.window._camera_fields.items()}
        if self.window._apply_configuration(config):
            self.window._camera_index.setValue(config["camera"]["index"])
            note.setText("Zapisano. Parametry obrazu obowiązują od następnej sesji kamery.")
        else:
            note.setText("Nie zapisano ustawień kamery.")

    def _build_screenshot_settings(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        self._screen_settings = QSettings("GestureAssistant", "GestureAssistant")
        default = str(Path.home() / "GestureAssistant" / "Screenshots")
        group = QGroupBox("Lokalizacja")
        group_layout = QVBoxLayout(group)
        group_layout.setSpacing(12)
        self._screen_folder = QLineEdit(self._screen_settings.value("screenshots/folder", default, type=str))
        browse = QPushButton("Wybierz folder…")
        browse.clicked.connect(self._choose_screenshot_folder)
        path_row = QHBoxLayout()
        path_row.addWidget(self._screen_folder, 1)
        path_row.addWidget(browse)
        group_layout.addWidget(label("Folder zapisu PNG", "caption"))
        group_layout.addLayout(path_row)
        self._screen_clipboard = Toggle("Kopiuj obraz do schowka (Ctrl+V)")
        self._screen_clipboard.setChecked(self._screen_settings.value("screenshots/clipboard", False, type=bool))
        group_layout.addWidget(self._screen_clipboard)
        layout.addWidget(group)
        save = QPushButton("Zapisz ustawienia zrzutów")
        save.setProperty("primary", True)
        save.clicked.connect(self._save_screenshot_settings)
        row = QHBoxLayout()
        row.addWidget(save)
        row.addStretch()
        layout.addLayout(row)
        layout.addStretch()
        folder = Path(self._screen_folder.text().strip()).expanduser()
        if not folder.is_absolute():
            folder = Path(default)
            self._screen_folder.setText(default)
        self.window.screenshot_backend.configure_screenshot(
            folder, self._screen_clipboard.isChecked(), self.window.winId()
        )
        return scroll(page)

    def _choose_screenshot_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Folder zapisu zrzutów", self._screen_folder.text())
        if folder:
            self._screen_folder.setText(folder)

    def _save_screenshot_settings(self):
        try:
            folder = Path(self._screen_folder.text().strip()).expanduser()
            if not folder.is_absolute():
                raise ValueError("Podaj pełną ścieżkę do folderu.")
            folder.mkdir(parents=True, exist_ok=True)
        except (OSError, ValueError, RuntimeError) as exc:
            QMessageBox.warning(self, "Zrzuty ekranu", str(exc))
            return
        self._screen_settings.setValue("screenshots/folder", str(folder))
        self._screen_settings.setValue("screenshots/clipboard", self._screen_clipboard.isChecked())
        self._screen_settings.sync()
        self.window.screenshot_backend.configure_screenshot(
            folder, self._screen_clipboard.isChecked(), self.window.winId()
        )

    def _build_confirmation_settings(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(label("Dopuszczenie akcji wrażliwej nie zastępuje przypisania gestu "
                               "ani jednorazowego potwierdzenia dwoma kciukami."))
        layout.addWidget(self.window._safety_settings_group)
        self._confirmation_notice = label("")
        save = QPushButton("Zapisz ustawienia bezpieczeństwa")
        save.setProperty("primary", True)
        save.clicked.connect(self._save_confirmation_settings)
        row = QHBoxLayout()
        row.addWidget(save)
        row.addStretch()
        layout.addLayout(row)
        layout.addWidget(self._confirmation_notice)
        layout.addStretch()
        return scroll(page)

    def _save_confirmation_settings(self):
        window = self.window
        if window._demo:
            self._confirmation_notice.setText("Zakończ demo lub kalibrację przed zapisem.")
            return
        config = deepcopy(window._config)
        config["safety"]["enabled"] = window._safety_enabled_check.isChecked()
        config["execution"]["dry_run"] = window._dry_run_check.isChecked()
        config["safety"]["sleep_computer"] = window._sleep_check.isChecked()
        allowed = set(config["safety"]["confirmed_destructive"])
        allowed.difference_update(window._destructive_checks)
        allowed.update(key for key, box in window._destructive_checks.items() if box.isChecked())
        config["safety"]["confirmed_destructive"] = sorted(allowed)
        if window._apply_configuration(config):
            self._confirmation_notice.setText("Zapisano. Akcje zostały wstrzymane.")
        else:
            self._confirmation_notice.setText("Nie zapisano ustawień bezpieczeństwa.")

    def open_demo(self):
        if self.window._worker is not None or self.window._runtime.is_running:
            QMessageBox.information(self, "Demo", "Najpierw zakończ bieżącą sesję.")
            return
        self.window._demo = True
        self.navigate(0)
        self.window._start_analysis()
        if self.window._worker is None:
            self.window._demo = False

    def refresh_history(self):
        records = self.window._runtime.history()
        mode = self.filter.currentIndex()
        self.visible_records = [record for record in reversed(records) if (
            mode == 0 or self.category(record[1])[0] == mode
        )]
        self.rows.clear()
        for stamp, outcome in self.visible_records:
            date = datetime.fromtimestamp(stamp).strftime("%H:%M:%S")
            self.rows.addItem(f"{date}  ·  {self.category(outcome)[1]}  ·  "
                              f"{action_name(outcome.action_id, grouped=True)}")
        executed = [action_name(outcome.action_id) for _, outcome in reversed(records) if outcome.executed]
        self.recent.setText("\n".join(executed[:4]) or "Brak wykonanych akcji w tej sesji.")
        self.export_button.setEnabled(bool(self.visible_records))
        self.clear_button.setEnabled(bool(records))
        self.details(-1)

    @staticmethod
    def category(outcome):
        if outcome.executed:
            return 1, "Wykonano"
        if outcome.reason == "dry_run_no_side_effect":
            return 2, "Symulacja"
        return 3, "Odmowa lub błąd"

    def details(self, row):
        if 0 <= row < len(self.visible_records):
            _, outcome = self.visible_records[row]
            self.detail.setText(f"{action_name(outcome.action_id, grouped=True)}\n{self.category(outcome)[1]}"
                                f"\n\nSzczegóły techniczne: {outcome.reason}")
        else:
            self.detail.setText("Wybierz wpis, aby zobaczyć szczegóły." if self.visible_records
                                else "Brak wyników dla bieżącego filtru.")

    def export(self):
        name, _ = QFileDialog.getSaveFileName(self, "Eksport historii", "historia.csv", "CSV (*.csv)")
        if not name:
            return
        try:
            with Path(name).open("w", newline="", encoding="utf-8-sig") as stream:
                writer = csv.writer(stream, delimiter=";")
                writer.writerow(("Czas lokalny", "Akcja", "Stan"))
                for stamp, outcome in self.visible_records:
                    writer.writerow((datetime.fromtimestamp(stamp).isoformat(timespec="seconds"),
                                     outcome.action_id, self.category(outcome)[1]))
        except OSError as exc:
            QMessageBox.warning(self, "Eksport nieudany", str(exc))

    def clear(self):
        if QMessageBox.question(self, "Usunąć wpisy?", "Usunąć całą historię bieżącej sesji?",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            self.window._runtime.clear_history()
            self.refresh_history()
