from src.gesture_assistant.domain.enums import QualityStatus
from src.gesture_assistant.ui import tokens as t
from src.gesture_assistant.ui.widgets import chevron_paths, mix

MAIN_WINDOW_TITLE = "GestureAssistant"
STATUS_TEXTS = {
    QualityStatus.VALID: "Śledzenie",
    QualityStatus.NO_PERSON: "Brak osoby",
    QualityStatus.LOW_VISIBILITY: "Słaba widoczność",
    QualityStatus.OUT_OF_FRAME: "Osoba poza kadrem",
    QualityStatus.MULTIPLE_PEOPLE: "Wiele osób w kadrze",
    QualityStatus.WRONG_VIEW: "Nieprawidłowy widok",
    QualityStatus.CAMERA_ERROR: "Błąd kamery",
}
BACKGROUND_COLOR = t.BACKGROUND
FOREGROUND_COLOR = t.TEXT
ACCENT_COLOR = t.ACCENT
ERROR_COLOR = t.ERROR
NO_PREVIEW_TEXT = "Podgląd nieaktywny · uruchom kamerę"
MISSING_MODEL_TEXT = "Brak modelu MediaPipe.\nPobierz model zgodnie z instrukcją w README."


def get_stylesheet() -> str:
    icons = chevron_paths(t.SECONDARY)
    down = f'image: url("{icons["down"]}"); width: 12px; height: 12px;' if icons else ""
    up = f'image: url("{icons["up"]}"); width: 9px; height: 9px;' if icons else ""
    small_down = down.replace("12px", "9px")
    wash = mix(t.SURFACE, t.ACCENT, 0.10)
    wash_strong = mix(t.SURFACE, t.ACCENT, 0.18)
    hover = mix(t.RAISED, t.TEXT, 0.06)
    dim = mix(t.BORDER, t.ACCENT, 0.5)
    return f'''
    * {{ outline: 0; }}
    QMainWindow, QWidget#Workspace {{ background: {t.BACKGROUND}; }}
    QWidget#TrainingInspector, QScrollArea {{ background: transparent; border: 0; }}
    QLabel, QCheckBox, QGroupBox {{ color: {t.TEXT}; background: transparent; }}
    QLabel[role="title"] {{ font-size: 22px; font-weight: 600; }}
    QLabel[role="h3"] {{ font-size: 14px; font-weight: 600; }}
    QLabel[role="brand"] {{ font-size: 15px; font-weight: 700; }}
    QLabel[role="secondary"], QLabel[role="caption"] {{ color: {t.SECONDARY}; }}
    QLabel[role="caption"] {{ font-size: 12px; }}
    QLabel[role="error"] {{ color: {t.ERROR}; }}
    QLabel[role="status"] {{ background: {wash}; color: {t.ACCENT}; padding: 9px 12px;
        border: 0; border-left: 3px solid {t.ACCENT}; border-radius: 3px; }}
    QLabel[role="pill"] {{ color: {t.ACCENT}; border: 1px solid {dim}; border-radius: 11px;
        padding: 3px 12px; }}

    QFrame#Header {{ background: {t.SURFACE}; border: 0; border-bottom: 1px solid {t.BORDER};
        border-radius: 0; }}
    QFrame#Segment {{ background: {t.FIELD}; border: 1px solid {t.BORDER}; border-radius: 8px; }}
    QFrame[role="panel"] {{ background: {t.SURFACE}; border: 1px solid {t.BORDER}; border-radius: 8px; }}
    QFrame[role="viewport"] {{ background: {t.FIELD}; border: 1px solid {t.BORDER}; border-radius: 8px; }}
    QFrame[role="rail"] {{ background: transparent; border: 0; border-right: 1px solid {t.BORDER};
        border-radius: 0; }}
    QFrame[role="binding"] {{ background: {t.SURFACE}; border: 1px solid {t.BORDER}; border-radius: 8px; }}
    QFrame[role="binding"]:hover {{ border-color: {dim}; }}

    QGroupBox {{ background: transparent; border: 0; border-top: 1px solid {t.BORDER};
        margin-top: 22px; padding: 16px 0 6px 0; font-weight: 600; }}
    QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left;
        left: 0; padding: 0 10px 0 0; color: {t.ACCENT}; }}

    QPushButton {{ background: transparent; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 6px; padding: 8px 16px; }}
    QPushButton:hover {{ background: {hover}; border-color: {t.SECONDARY}; }}
    QPushButton:pressed {{ background: {t.FIELD}; }}
    QPushButton:checked {{ border-color: {t.ACCENT}; color: {t.ACCENT}; background: {wash}; }}
    QPushButton:disabled {{ color: {mix(t.SECONDARY, t.BACKGROUND, 0.45)};
        border-color: {mix(t.BORDER, t.BACKGROUND, 0.4)}; background: transparent; }}
    QPushButton[primary="true"], QPushButton[controlActive="true"] {{
        background: {t.ACCENT}; color: {t.ON_ACCENT}; border: 1px solid {t.ACCENT}; font-weight: 600; }}
    QPushButton[primary="true"]:hover, QPushButton[controlActive="true"]:hover {{
        background: {mix(t.ACCENT, "#FFFFFF", 0.16)}; border-color: {mix(t.ACCENT, "#FFFFFF", 0.16)}; }}
    QPushButton[primary="true"]:disabled {{ background: {mix(t.ACCENT, t.BACKGROUND, 0.7)};
        color: {mix(t.ON_ACCENT, t.BACKGROUND, 0.3)}; border-color: transparent; }}
    QPushButton[nav="seg"] {{ background: transparent; border: 0; border-radius: 6px;
        padding: 8px 22px; color: {t.SECONDARY}; }}
    QPushButton[nav="seg"]:hover {{ color: {t.TEXT}; background: transparent; }}
    QPushButton[nav="seg"]:checked {{ background: {t.RAISED}; color: {t.ACCENT}; font-weight: 600; }}
    QPushButton[nav="side"] {{ background: transparent; border: 0; border-left: 2px solid transparent;
        border-radius: 0; text-align: left; padding: 11px 18px; color: {t.SECONDARY}; }}
    QPushButton[nav="side"]:hover {{ color: {t.TEXT}; background: {wash}; }}
    QPushButton[nav="side"]:checked {{ color: {t.TEXT}; background: {wash_strong};
        border-left: 2px solid {t.ACCENT}; font-weight: 600; }}
    QPushButton[ghost="true"] {{ border: 0; color: {t.SECONDARY}; padding: 8px 12px; }}
    QPushButton[ghost="true"]:hover {{ color: {t.TEXT}; background: transparent; }}
    QPushButton:focus {{ border-color: {t.MAGENTA}; }}

    QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {{
        background: {t.FIELD}; color: {t.TEXT}; border: 1px solid transparent;
        border-bottom: 2px solid {t.BORDER}; border-radius: 4px; padding: 8px 10px; min-height: 20px;
        selection-background-color: {t.ACCENT}; selection-color: {t.ON_ACCENT}; }}
    QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover {{
        border-bottom-color: {t.SECONDARY}; }}
    QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus, QComboBox:on {{
        border-bottom-color: {t.ACCENT}; }}
    QComboBox {{ padding-right: 34px; combobox-popup: 0; }}
    QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
        width: 32px; border: 0; background: transparent; }}
    QComboBox::down-arrow {{ {down} }}
    QComboBox QAbstractItemView {{ background: {t.SURFACE}; color: {t.TEXT};
        border: 1px solid {t.BORDER}; border-radius: 6px; padding: 4px;
        selection-background-color: {wash_strong}; selection-color: {t.ACCENT}; }}
    QComboBox QAbstractItemView::item {{ min-height: 30px; padding: 0 10px; border-radius: 4px; }}
    QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button,
    QDoubleSpinBox::down-button {{ width: 22px; border: 0; background: transparent; }}
    QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ {up} }}
    QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ {small_down} }}

    QListWidget {{ background: transparent; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 8px; padding: 2px; }}
    QListWidget::item {{ padding: 12px 14px; border: 0; border-bottom: 1px solid {t.BORDER}; }}
    QListWidget::item:hover {{ background: {wash}; }}
    QListWidget::item:selected {{ background: {wash_strong}; color: {t.TEXT};
        border-left: 2px solid {t.ACCENT}; }}

    QTabWidget::pane {{ border: 0; background: transparent; }}
    QTabBar::tab {{ background: transparent; color: {t.SECONDARY}; padding: 9px 14px;
        border: 0; border-bottom: 2px solid transparent; }}
    QTabBar::tab:selected {{ color: {t.TEXT}; border-bottom-color: {t.ACCENT}; }}

    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
    QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
    QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{ background: {t.BORDER};
        border-radius: 3px; min-height: 36px; min-width: 36px; }}
    QScrollBar::handle:hover {{ background: {t.SECONDARY}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; border: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

    QDialog, QMessageBox {{ background: {t.SURFACE}; }}
    QStatusBar {{ background: {t.SURFACE}; color: {t.SECONDARY}; border-top: 1px solid {t.BORDER}; }}
    QMenu {{ background: {t.SURFACE}; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 6px; padding: 4px; }}
    QMenu::item {{ padding: 8px 18px; border-radius: 4px; }}
    QMenu::item:selected {{ background: {wash_strong}; color: {t.ACCENT}; }}
    QToolTip {{ background: {t.RAISED}; color: {t.TEXT}; border: 1px solid {t.BORDER}; padding: 6px; }}
    '''
