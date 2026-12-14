"""Centralized design tokens and Qt stylesheets for Pawzura Pomodoro.

All color values mirror ``pomodoro/design/tokens.dtcg.json`` (W3C DTCG 2025.10,
OKLCH gamut-mapped, WCAG 2.2 AA/AAA + advisory APCA + Machado CVD verified).
Zero network dependencies: uses offline Windows/cross-platform system font stacks.
"""

from PySide6.QtGui import QColor, QFont


# ---------------------------------------------------------------------------
# Verified W3C DTCG 2025.10 palette tokens (synced with pomodoro/design/tokens.dtcg.json)
# ---------------------------------------------------------------------------

LIGHT = {
    "surface_canvas": "#FAF7F2",
    "surface_recessed": "#F3EDE4",
    "surface_raised": "#FFFFFF",
    "border_subtle": "#E3DBD2",
    "border_strong": "#C8BDB1",
    "ink_primary": "#241D26",
    "ink_muted": "#5C5260",
    "accent_primary": "#B8334A",
    "accent_hover": "#9E273D",
    "accent_tint": "#FCECEF",
    "phase_work": "#B8334A",
    "phase_work_tint": "#FCECEF",
    "phase_break": "#1B6B52",
    "phase_break_tint": "#E8F5EF",
    "phase_waiting": "#8C4E03",
    "phase_waiting_tint": "#FDF3E0",
    "phase_neutral": "#5C5260",
    "phase_neutral_tint": "#F3EDE4",
}

DARK = {
    "surface_canvas": "#1A161E",
    "surface_raised": "#231E29",
    "surface_interactive": "#362F3F",
    "surface_hover": "#483F53",
    "surface_quiet": "#2B2533",
    "border_subtle": "#483F53",
    "border_strong": "#625670",
    "ink_primary": "#F7F3EC",
    "ink_muted": "#DED6E0",
    "accent_primary": "#8CE0C0",
    "accent_hover": "#A3E8CE",
    "accent_ink": "#1A151E",
    # CVD-verified categorical phase triad (normal/protan/deutan/tritan PASS)
    "phase_work": "#D94B64",
    "phase_break": "#38B6C9",
    "phase_waiting": "#F2C65A",
    "phase_neutral": "#9A8FA6",
}

# Exact alpha=95 preserved for dim overlay contract (tests/test_pomodoro.py)
DIM_BACKDROP_RGBA = (22, 18, 26, 95)

FONT_UI_FAMILIES = ("Segoe UI Variable Text", "Segoe UI", "Malgun Gothic", "sans-serif")
FONT_DISPLAY_FAMILIES = ("Segoe UI Variable Display", "Segoe UI", "Malgun Gothic", "sans-serif")
FONT_MONO_FAMILIES = ("Cascadia Mono", "Consolas", "Courier New", "monospace")


def _css_font_stack(families):
    return ", ".join(f'"{name}"' if " " in name else name for name in families)


UI_FONT_CSS = _css_font_stack(FONT_UI_FAMILIES)
DISPLAY_FONT_CSS = _css_font_stack(FONT_DISPLAY_FAMILIES)
MONO_FONT_CSS = _css_font_stack(FONT_MONO_FAMILIES)


def make_mono_font(point_size, bold=False):
    font = QFont()
    font.setFamilies(list(FONT_MONO_FAMILIES))
    font.setPointSize(point_size)
    font.setBold(bold)
    font.setStyleHint(QFont.StyleHint.Monospace)
    return font


def make_ui_font(point_size, bold=False):
    font = QFont()
    font.setFamilies(list(FONT_UI_FAMILIES))
    font.setPointSize(point_size)
    font.setBold(bold)
    return font


def phase_accent_dark(phase):
    if phase == "work":
        return DARK["phase_work"]
    if phase == "break":
        return DARK["phase_break"]
    if phase == "waiting":
        return DARK["phase_waiting"]
    return DARK["phase_neutral"]


def phase_badge_colors_light(phase, paused=False):
    """Return (bg, fg, border) for light-studio phase pills."""
    if paused:
        return LIGHT["phase_waiting_tint"], LIGHT["phase_waiting"], "#DFC086"
    if phase == "work":
        return LIGHT["phase_work_tint"], LIGHT["phase_work"], "#E6B5BE"
    if phase == "break":
        return LIGHT["phase_break_tint"], LIGHT["phase_break"], "#A7D4C3"
    if phase == "waiting":
        return LIGHT["phase_waiting_tint"], LIGHT["phase_waiting"], "#DFC086"
    return LIGHT["phase_neutral_tint"], LIGHT["phase_neutral"], LIGHT["border_subtle"]


def edge_color(phase):
    return QColor(phase_accent_dark(phase))


def badge_stylesheet(phase="ready", paused=False):
    """Phase-aware Warm Nocturne stylesheet for the floating companion pill."""
    border = DARK["phase_neutral"] if paused else phase_accent_dark(phase)
    return f"""
        QPushButton {{
            background: {DARK['surface_raised']};
            color: {DARK['ink_primary']};
            border: 1.5px solid {border};
            border-radius: 10px;
            padding: 2px 9px;
            font-family: {UI_FONT_CSS};
            font-weight: 600;
        }}
        QPushButton:hover {{
            background: {DARK['surface_interactive']};
            border-color: {DARK['ink_primary']};
        }}
        QPushButton:pressed {{
            background: {DARK['surface_hover']};
        }}
    """


def cue_panel_stylesheet(phase="work", style="dim"):
    """Warm Nocturne stylesheet for multi-monitor ScreenCue panels."""
    accent = phase_accent_dark(phase)
    radius = 12 if style in ("bubble", "edge", "banner") else 16
    return f"""
        QWidget#cuePanel {{
            background: {DARK['surface_raised']};
            border: 1px solid {DARK['border_subtle']};
            border-radius: {radius}px;
        }}
        QFrame#cueAccentBar {{
            background: {accent};
            border: none;
            border-radius: 2px;
        }}
        QLabel {{
            color: {DARK['ink_primary']};
            background: transparent;
            font-family: {UI_FONT_CSS};
        }}
        QLabel#cuePhasePill {{
            color: {accent};
            background: {DARK['surface_quiet']};
            border: 1px solid {DARK['border_subtle']};
            border-radius: 10px;
            padding: 2px 10px;
            font-size: 11px;
            font-weight: 700;
        }}
        QLabel#cueTitle {{
            color: {DARK['ink_primary']};
            font-family: {DISPLAY_FONT_CSS};
        }}
        QLabel#cueDetail {{
            color: {DARK['ink_primary']};
            background: {DARK['surface_quiet']};
            border: 1px solid {DARK['border_subtle']};
            border-radius: 8px;
            padding: 4px 12px;
            font-family: {MONO_FONT_CSS};
            font-size: 13px;
            font-weight: 600;
        }}
        QLabel#cueTip {{
            color: {DARK['ink_muted']};
            font-size: 12px;
        }}
        QPushButton {{
            background: {DARK['surface_interactive']};
            color: {DARK['ink_primary']};
            border: 1px solid {DARK['border_strong']};
            border-radius: 8px;
            padding: 7px 14px;
            min-height: 20px;
            font-family: {UI_FONT_CSS};
            font-size: 12px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background: {DARK['surface_hover']};
            border-color: {DARK['ink_muted']};
        }}
        QPushButton:pressed {{
            background: {DARK['surface_quiet']};
        }}
        QPushButton#start {{
            background: {DARK['accent_primary']};
            color: {DARK['accent_ink']};
            border: 1px solid {DARK['accent_primary']};
            font-weight: 700;
        }}
        QPushButton#start:hover {{
            background: {DARK['accent_hover']};
            border-color: {DARK['accent_hover']};
        }}
        QPushButton#dismiss, QPushButton#off {{
            background: {DARK['surface_quiet']};
            color: {DARK['ink_muted']};
            border: 1px solid {DARK['border_subtle']};
            font-weight: 500;
        }}
        QPushButton#dismiss:hover, QPushButton#off:hover {{
            background: {DARK['surface_interactive']};
            color: {DARK['ink_primary']};
            border-color: {DARK['border_strong']};
        }}
    """


MENU_STYLESHEET = f"""
    QMenu {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_subtle']};
        border-radius: 8px;
        padding: 4px;
        font-family: {UI_FONT_CSS};
        font-size: 13px;
    }}
    QMenu::item {{
        padding: 6px 24px 6px 12px;
        border-radius: 5px;
    }}
    QMenu::item:selected {{
        background: {LIGHT['accent_tint']};
        color: {LIGHT['accent_primary']};
    }}
    QMenu::item:disabled {{
        color: #9A909E;
    }}
    QMenu::separator {{
        height: 1px;
        background: {LIGHT['border_subtle']};
        margin: 4px 8px;
    }}
"""


OPTIONS_STYLESHEET = f"""
    QDialog {{
        background: {LIGHT['surface_canvas']};
        color: {LIGHT['ink_primary']};
        font-family: {UI_FONT_CSS};
        font-size: 13px;
    }}
    QLabel {{
        color: {LIGHT['ink_primary']};
        background: transparent;
    }}
    QLabel#sectionTitle {{
        color: {LIGHT['ink_primary']};
        font-size: 12px;
        font-weight: 700;
    }}
    QLabel#mutedHelp {{
        color: {LIGHT['ink_muted']};
        font-size: 12px;
    }}
    QLabel#errorBanner {{
        color: {LIGHT['accent_primary']};
        background: {LIGHT['accent_tint']};
        border: 1px solid #E6B5BE;
        border-radius: 6px;
        padding: 6px 10px;
        font-size: 12px;
        font-weight: 600;
    }}
    QLabel#timerReadout {{
        color: {LIGHT['ink_primary']};
        font-family: {MONO_FONT_CSS};
        font-size: 20px;
        font-weight: 700;
    }}
    QFrame#timerCard, QFrame#sectionCard {{
        background: {LIGHT['surface_raised']};
        border: 1px solid {LIGHT['border_subtle']};
        border-radius: 10px;
    }}
    QProgressBar#phaseProgress {{
        background: {LIGHT['surface_recessed']};
        border: none;
        border-radius: 3px;
        max-height: 6px;
        min-height: 6px;
    }}
    QProgressBar#phaseProgress::chunk {{
        background: {LIGHT['accent_primary']};
        border-radius: 3px;
    }}
    QTabWidget#optionsTabs::pane {{
        border: none;
        background: transparent;
        margin-top: 4px;
    }}
    QTabBar::tab {{
        background: {LIGHT['surface_recessed']};
        color: {LIGHT['ink_muted']};
        border: 1px solid {LIGHT['border_subtle']};
        border-radius: 7px;
        padding: 6px 16px;
        margin-right: 6px;
        font-weight: 600;
    }}
    QTabBar::tab:hover {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
    }}
    QTabBar::tab:selected {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['accent_primary']};
        border: 1px solid {LIGHT['accent_primary']};
    }}
    QScrollArea {{
        background: transparent;
        border: none;
    }}
    QWidget#scrollBody {{
        background: transparent;
    }}
    QComboBox, QSpinBox {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_strong']};
        border-radius: 6px;
        padding: 4px 8px;
        min-height: 22px;
    }}
    QComboBox:hover, QSpinBox:hover {{
        border-color: {LIGHT['ink_muted']};
    }}
    QComboBox:focus, QSpinBox:focus {{
        border: 2px solid {LIGHT['accent_primary']};
        padding: 3px 7px;
    }}
    QComboBox:disabled, QSpinBox:disabled {{
        background: {LIGHT['surface_recessed']};
        color: #7D7382;
        border-color: {LIGHT['border_subtle']};
    }}
    QComboBox QAbstractItemView {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_strong']};
        selection-background-color: {LIGHT['accent_tint']};
        selection-color: {LIGHT['accent_primary']};
        outline: none;
    }}
    QCheckBox {{
        color: {LIGHT['ink_primary']};
        spacing: 8px;
        padding: 2px 0;
    }}
    QCheckBox:disabled {{
        color: #7D7382;
    }}
    QCheckBox:focus {{
        outline: 2px solid {LIGHT['accent_primary']};
    }}
    QPushButton {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_strong']};
        border-radius: 7px;
        padding: 5px 12px;
        min-height: 22px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background: {LIGHT['surface_recessed']};
        border-color: {LIGHT['ink_muted']};
    }}
    QPushButton:pressed {{
        background: #E8E0D5;
    }}
    QPushButton:focus {{
        border: 2px solid {LIGHT['accent_primary']};
        padding: 4px 11px;
    }}
    QPushButton:disabled {{
        background: {LIGHT['surface_recessed']};
        color: #8C8290;
        border-color: {LIGHT['border_subtle']};
    }}
    QPushButton#primaryAction {{
        background: {LIGHT['accent_primary']};
        color: #FFFFFF;
        border: 1px solid {LIGHT['accent_primary']};
        padding: 6px 14px;
    }}
    QPushButton#primaryAction:hover {{
        background: {LIGHT['accent_hover']};
        border-color: {LIGHT['accent_hover']};
    }}
    QPushButton#primaryAction:focus {{
        border: 2px solid {LIGHT['ink_primary']};
        padding: 5px 13px;
    }}
    QPushButton#quietAction {{
        background: transparent;
        color: {LIGHT['ink_muted']};
        border: 1px solid {LIGHT['border_subtle']};
        font-weight: 500;
    }}
    QPushButton#quietAction:hover {{
        background: {LIGHT['surface_recessed']};
        color: {LIGHT['ink_primary']};
        border-color: {LIGHT['border_strong']};
    }}
    QPushButton[preset="true"] {{
        background: {LIGHT['surface_recessed']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_subtle']};
        border-radius: 6px;
        padding: 3px 9px;
        min-height: 20px;
        font-size: 12px;
        font-weight: 600;
    }}
    QPushButton[preset="true"]:hover {{
        background: {LIGHT['accent_tint']};
        color: {LIGHT['accent_primary']};
        border-color: #E6B5BE;
    }}
    QPushButton[preset="true"][active="true"] {{
        background: {LIGHT['accent_tint']};
        color: {LIGHT['accent_primary']};
        border: 1.5px solid {LIGHT['accent_primary']};
    }}
    QPushButton[eventCard="true"] {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_subtle']};
        border-radius: 8px;
        padding: 6px 8px;
        text-align: left;
        font-size: 11px;
        font-weight: 600;
    }}
    QPushButton[eventCard="true"]:hover {{
        background: {LIGHT['surface_recessed']};
        border-color: {LIGHT['border_strong']};
    }}
    QPushButton[eventCard="true"][selected="true"] {{
        background: {LIGHT['accent_tint']};
        color: {LIGHT['accent_primary']};
        border: 1.5px solid {LIGHT['accent_primary']};
    }}
    QPushButton#previewButton {{
        background: {LIGHT['surface_recessed']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_strong']};
        padding: 6px 14px;
    }}
    QPushButton#previewButton:hover {{
        background: {LIGHT['accent_tint']};
        color: {LIGHT['accent_primary']};
        border-color: {LIGHT['accent_primary']};
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 2px 0;
    }}
    QScrollBar::handle:vertical {{
        background: {LIGHT['border_strong']};
        border-radius: 4px;
        min-height: 24px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {LIGHT['ink_muted']};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
"""


LICENSES_STYLESHEET = f"""
    QDialog {{
        background: {LIGHT['surface_canvas']};
        color: {LIGHT['ink_primary']};
        font-family: {UI_FONT_CSS};
        font-size: 13px;
    }}
    QTextBrowser {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_subtle']};
        border-radius: 8px;
        padding: 10px;
    }}
    QPushButton {{
        background: {LIGHT['surface_raised']};
        color: {LIGHT['ink_primary']};
        border: 1px solid {LIGHT['border_strong']};
        border-radius: 7px;
        padding: 6px 16px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background: {LIGHT['surface_recessed']};
    }}
"""
