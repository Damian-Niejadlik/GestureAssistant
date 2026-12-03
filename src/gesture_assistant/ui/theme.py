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
    wash = mix(t.SURFACE, t.ACCENT, 0.09)
    wash_strong = mix(t.SURFACE, t.ACCENT, 0.17)
    pink_wash = mix(t.SURFACE, t.MAGENTA, 0.14)
    hover = mix(t.RAISED, t.TEXT, 0.06)
    soft = mix(t.BORDER, t.BACKGROUND, 0.35)
    dim = mix(t.BORDER, t.ACCENT, 0.55)
    return f'''
    * {{ outline: 0; }}
    QMainWindow, QWidget#Workspace {{ background: {t.BACKGROUND}; }}
    QWidget#TrainingInspector, QScrollArea {{ background: transparent; border: 0; }}
    QWidget#ScrollViewport, QWidget#ScrollContent {{ background: transparent; }}
    QLabel, QCheckBox {{ color: {t.TEXT}; background: transparent; }}
    QLabel[role="title"] {{ font-size: 22px; font-weight: 600; }}
    QLabel[role="h3"] {{ font-size: 14px; font-weight: 600; }}
    QLabel[role="brand"] {{ font-size: 15px; font-weight: 700; }}
    QLabel[role="secondary"], QLabel[role="caption"] {{ color: {t.SECONDARY}; }}
    QLabel[role="caption"] {{ font-size: 12px; }}
    QLabel[role="error"] {{ color: {t.ERROR}; }}
    QLabel[role="status"] {{ background: {wash}; color: {t.ACCENT}; border-radius: 10px; }}
    QLabel[role="pill"] {{ color: {t.ACCENT}; background: {wash}; border: 1px solid {dim};
        border-radius: 13px; padding: 4px 14px; }}

    QFrame#Header {{ background: {t.BACKGROUND}; border: 0; border-bottom: 1px solid {soft};
        border-radius: 0; }}
    QFrame#Segment {{ background: transparent; border: 0; }}
    QFrame[role="panel"] {{ background: {t.SURFACE}; border: 1px solid {soft}; border-radius: 14px; }}
    QFrame[role="viewport"] {{ background: {t.FIELD}; border: 1px solid {soft}; border-radius: 14px; }}
    QFrame[role="rail"] {{ background: transparent; border: 0; }}
    QFrame[role="binding"] {{ background: {t.SURFACE}; border: 1px solid {soft}; border-radius: 14px; }}
    QFrame[role="binding"]:hover {{ border-color: {dim}; }}

    QGroupBox {{ background: {t.SURFACE}; color: {t.TEXT}; border: 1px solid {soft};
        border-radius: 14px; margin-top: 30px; padding: 24px 18px 16px 18px; }}
    QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left; left: 14px;
        padding: 5px 14px; background: {wash_strong}; color: {t.ACCENT}; border-radius: 12px; }}

    QPushButton {{ background: transparent; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 17px; padding: 8px 18px; }}
    QPushButton:hover {{ background: {hover}; border-color: {t.MAGENTA}; }}
    QPushButton:pressed {{ background: {t.FIELD}; }}
    QPushButton:checked {{ border-color: {t.ACCENT}; color: {t.ACCENT}; background: {wash}; }}
    QPushButton:disabled {{ color: {mix(t.SECONDARY, t.BACKGROUND, 0.45)};
        border-color: {mix(t.BORDER, t.BACKGROUND, 0.4)}; background: transparent; }}
    QPushButton[primary="true"], QPushButton[controlActive="true"] {{
        background: {t.ACCENT}; color: {t.ON_ACCENT}; border: 1px solid {t.ACCENT}; }}
    QPushButton[primary="true"]:hover, QPushButton[controlActive="true"]:hover {{
        background: {mix(t.ACCENT, "#FFFFFF", 0.18)}; border-color: {mix(t.ACCENT, "#FFFFFF", 0.18)}; }}
    QPushButton[primary="true"]:disabled {{ background: {mix(t.ACCENT, t.BACKGROUND, 0.75)};
        color: {mix(t.ON_ACCENT, t.BACKGROUND, 0.3)}; border-color: transparent; }}
    QPushButton[nav="seg"] {{ background: transparent; border: 0; border-bottom: 2px solid transparent;
        border-radius: 0; padding: 12px 15px; color: {t.SECONDARY}; }}
    QPushButton[nav="seg"]:hover {{ color: {t.TEXT}; background: transparent; }}
    QPushButton[nav="seg"]:checked {{ color: {t.ACCENT}; border-bottom: 2px solid {t.ACCENT};
        background: transparent; }}
    QPushButton[nav="side"] {{ background: transparent; border: 0; border-radius: 12px;
        text-align: left; padding: 11px 16px; color: {t.SECONDARY}; }}
    QPushButton[nav="side"]:hover {{ color: {t.TEXT}; background: {hover}; }}
    QPushButton[nav="side"]:checked {{ color: {t.ACCENT}; background: {wash_strong}; }}
    QPushButton[ghost="true"] {{ border: 0; color: {t.SECONDARY}; padding: 8px 12px; }}
    QPushButton[ghost="true"]:hover {{ color: {t.MAGENTA}; background: transparent; }}
    QPushButton:focus {{ border-color: {t.MAGENTA}; }}
    QPushButton[tile="true"] {{ text-align: left; background: {t.SURFACE}; border: 1px solid {soft};
        border-radius: 14px; padding: 14px 18px; }}
    QPushButton[tile="true"]:hover {{ background: {hover}; border-color: {t.MAGENTA}; }}
    QPushButton[tile="true"][ready="true"] {{ background: {wash}; border-color: {dim}; }}
    QPushButton[slot] {{ min-width: 38px; max-width: 38px; min-height: 38px; max-height: 38px;
        padding: 0; border-radius: 19px; border: 1px solid {t.BORDER}; color: {t.SECONDARY}; }}
    QPushButton[slot="full"] {{ background: {t.ACCENT}; color: {t.ON_ACCENT}; border-color: {t.ACCENT}; }}
    QPushButton[slot="selected"] {{ background: {t.MAGENTA}; color: {t.ON_ACCENT}; border-color: {t.MAGENTA}; }}

    QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {{
        background: {t.FIELD}; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 10px; padding: 8px 12px; min-height: 22px;
        selection-background-color: {t.ACCENT}; selection-color: {t.ON_ACCENT}; }}
    QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover {{ border-color: {dim}; }}
    QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus, QComboBox:on {{
        border: 1px solid {t.ACCENT}; }}
    QComboBox {{ padding-right: 36px; combobox-popup: 0; }}
    QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
        width: 32px; border: 0; background: transparent; }}
    QComboBox::down-arrow {{ {down} }}
    QComboBox QAbstractItemView {{ background: {t.SURFACE}; color: {t.TEXT};
        border: 1px solid {t.BORDER}; border-radius: 10px; padding: 6px;
        selection-background-color: {wash_strong}; selection-color: {t.ACCENT}; }}
    QComboBox QAbstractItemView::item {{ min-height: 32px; padding: 0 10px; border-radius: 8px; }}
    QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button,
    QDoubleSpinBox::down-button {{ width: 22px; border: 0; background: transparent; }}
    QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ {up} }}
    QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ {small_down} }}

    QListWidget {{ background: {t.SURFACE}; color: {t.TEXT}; border: 1px solid {soft};
        border-radius: 14px; padding: 8px; }}
    QListWidget::item {{ padding: 12px 14px; border: 0; border-radius: 10px; }}
    QListWidget::item:hover {{ background: {hover}; }}
    QListWidget::item:selected {{ background: {pink_wash}; color: {t.TEXT}; }}

    QTabWidget::pane {{ border: 0; background: transparent; }}
    QTabBar::tab {{ background: transparent; color: {t.SECONDARY}; padding: 9px 14px;
        border: 0; border-bottom: 2px solid transparent; }}
    QTabBar::tab:selected {{ color: {t.ACCENT}; border-bottom-color: {t.ACCENT}; }}

    QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
    QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
    QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{ background: {t.BORDER};
        border-radius: 3px; min-height: 36px; min-width: 36px; }}
    QScrollBar::handle:hover {{ background: {t.SECONDARY}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; border: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

    QDialog, QMessageBox {{ background: {t.SURFACE}; }}
    QStatusBar {{ background: {t.BACKGROUND}; color: {t.SECONDARY}; border-top: 1px solid {soft}; }}
    QMenu {{ background: {t.SURFACE}; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 10px; padding: 6px; }}
    QMenu::item {{ padding: 8px 18px; border-radius: 8px; }}
    QMenu::item:selected {{ background: {wash_strong}; color: {t.ACCENT}; }}
    QToolTip {{ background: {t.RAISED}; color: {t.TEXT}; border: 1px solid {t.BORDER}; padding: 6px; }}
    '''
