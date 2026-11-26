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
    up = f'image: url("{icons["up"]}"); width: 8px; height: 8px;' if icons else ""
    tint = mix(t.SURFACE, t.ACCENT, 0.16)
    hover = mix(t.RAISED, t.TEXT, 0.07)
    line = mix(t.BORDER, t.ACCENT, 0.55)
    return f'''
    * {{ outline: 0; }}
    QMainWindow, QWidget#Workspace, QWidget#TrainingInspector, QScrollArea {{
        background: {t.BACKGROUND};
    }}
    QScrollArea {{ border: 0; }}
    QLabel, QCheckBox, QGroupBox {{ color: {t.TEXT}; background: transparent; }}
    QLabel[role="title"] {{ font-size: 24px; font-weight: 600; }}
    QLabel[role="h3"] {{ font-size: 15px; font-weight: 600; }}
    QLabel[role="brand"] {{ color: {t.TEXT}; font-size: 16px; font-weight: 600; }}
    QLabel[role="secondary"] {{ color: {t.SECONDARY}; }}
    QLabel[role="error"] {{ color: {t.ERROR}; }}
    QLabel[role="status"] {{ background: {tint}; color: {t.ACCENT};
        padding: 10px 14px; border-radius: 12px; }}
    QFrame[role="card"] {{ background: {t.SURFACE}; border: 0; border-radius: {t.RADIUS}px; }}
    QFrame[role="card"] QFrame[role="card"] {{ background: {t.RAISED}; border-radius: 14px; }}
    QFrame[role="binding"] {{ background: {t.RAISED}; border: 1px solid transparent;
        border-radius: 14px; }}
    QFrame[role="binding"]:hover {{ border-color: {t.BORDER}; }}
    QGroupBox {{ background: {t.RAISED}; border: 0; border-radius: 14px;
        margin-top: 22px; padding: 20px 16px 14px 16px; font-weight: 600; }}
    QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left;
        left: 14px; padding: 0 4px; color: {t.SECONDARY}; }}

    QPushButton {{ background: {t.RAISED}; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 10px; padding: 9px 18px; }}
    QPushButton:hover {{ background: {hover}; border-color: {line}; }}
    QPushButton:pressed {{ background: {t.FIELD}; }}
    QPushButton:disabled {{ background: transparent; color: {t.SECONDARY};
        border-color: {t.BORDER}; }}
    QPushButton[primary="true"], QPushButton[controlActive="true"] {{
        background: {t.ACCENT}; color: {t.ON_ACCENT}; border: 0; font-weight: 600; }}
    QPushButton[primary="true"]:hover, QPushButton[controlActive="true"]:hover {{
        background: {mix(t.ACCENT, "#FFFFFF", 0.14)}; }}
    QPushButton[primary="true"]:disabled {{ background: {t.RAISED}; color: {t.SECONDARY}; }}
    QPushButton[nav="true"] {{ background: transparent; border: 0; text-align: left;
        padding: 11px 14px; color: {t.SECONDARY}; }}
    QPushButton[nav="true"]:hover {{ background: {t.RAISED}; color: {t.TEXT}; }}
    QPushButton[nav="true"]:checked {{ background: {tint}; color: {t.ACCENT}; font-weight: 600; }}
    QPushButton:focus {{ border: 1px solid {t.MAGENTA}; }}

    QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit {{
        background: {t.FIELD}; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 10px; padding: 8px 12px; min-height: 20px;
        selection-background-color: {t.ACCENT}; selection-color: {t.ON_ACCENT}; }}
    QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover, QLineEdit:hover {{ border-color: {line}; }}
    QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus, QLineEdit:focus,
    QComboBox:on {{ border: 1px solid {t.ACCENT}; }}
    QComboBox {{ padding-right: 36px; combobox-popup: 0; }}
    QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right;
        width: 34px; border: 0; background: transparent; }}
    QComboBox::down-arrow {{ {down} }}
    QComboBox QAbstractItemView {{ background: {t.SURFACE}; color: {t.TEXT};
        border: 1px solid {t.BORDER}; border-radius: 10px; padding: 6px;
        selection-background-color: {tint}; selection-color: {t.ACCENT}; }}
    QComboBox QAbstractItemView::item {{ min-height: 32px; padding: 0 10px; border-radius: 8px; }}
    QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button,
    QDoubleSpinBox::down-button {{ width: 22px; border: 0; background: transparent; }}
    QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ {up} }}
    QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ {down.replace("12px", "8px")} }}
    QListWidget {{ background: {t.FIELD}; color: {t.TEXT}; border: 0; border-radius: 12px; padding: 6px; }}
    QListWidget::item {{ padding: 9px 12px; border-radius: 8px; }}
    QListWidget::item:hover {{ background: {t.RAISED}; }}
    QListWidget::item:selected {{ background: {tint}; color: {t.ACCENT}; }}

    QTabWidget::pane {{ border: 0; background: transparent; top: 4px; }}
    QTabBar {{ background: transparent; }}
    QTabBar::tab {{ background: transparent; color: {t.SECONDARY}; padding: 10px 16px;
        margin-right: 6px; border: 0; border-bottom: 2px solid transparent; }}
    QTabBar::tab:hover {{ color: {t.TEXT}; }}
    QTabBar::tab:selected {{ color: {t.TEXT}; border-bottom: 2px solid {t.ACCENT}; }}
    QTabBar::tab:focus {{ border-bottom-color: {t.MAGENTA}; }}

    QScrollBar:vertical {{ background: transparent; width: 12px; margin: 2px; }}
    QScrollBar:horizontal {{ background: transparent; height: 12px; margin: 2px; }}
    QScrollBar::handle:vertical, QScrollBar::handle:horizontal {{ background: {t.BORDER};
        border-radius: 4px; min-height: 36px; min-width: 36px; }}
    QScrollBar::handle:hover {{ background: {t.SECONDARY}; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; border: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

    QDialog, QMessageBox {{ background: {t.SURFACE}; }}
    QMenu {{ background: {t.SURFACE}; color: {t.TEXT}; border: 1px solid {t.BORDER};
        border-radius: 10px; padding: 6px; }}
    QMenu::item {{ padding: 8px 18px; border-radius: 8px; }}
    QMenu::item:selected {{ background: {tint}; color: {t.ACCENT}; }}
    QToolTip {{ background: {t.RAISED}; color: {t.TEXT}; border: 1px solid {t.BORDER}; padding: 6px; }}
    '''
