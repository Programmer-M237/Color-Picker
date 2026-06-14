# Premium styling definitions for the Color Picker application using Qt Style Sheets (QSS)

# Color Palette Constants
BG_DARK = "#121416"
BG_PANEL = "#1A1D20"
BG_WIDGET = "#24272B"
BORDER_COLOR = "#2F3338"
ACCENT_PRIMARY = "#5850EC"  # Modern Indigo
ACCENT_SECONDARY = "#00D2FF"  # Neon Cyan
TEXT_PRIMARY = "#FFFFFF"
TEXT_SECONDARY = "#9CA3AF"
TEXT_MUTED = "#6B7280"
BUTTON_HOVER = "#6875F5"
BUTTON_PRESSED = "#4F46E5"

DARK_STYLE = f"""
/* General window styling */
QMainWindow {{
    background-color: {BG_DARK};
}}

QWidget {{
    color: {TEXT_PRIMARY};
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
    font-size: 13px;
}}

/* Sidebar panel */
QFrame#sidebarPanel {{
    background-color: {BG_PANEL};
    border-right: 1px solid {BORDER_COLOR};
}}

/* Sidebar buttons */
QPushButton.sidebar-btn {{
    background-color: transparent;
    color: {TEXT_SECONDARY};
    border: none;
    border-radius: 6px;
    padding: 10px 15px;
    text-align: left;
    font-weight: 500;
}}

QPushButton.sidebar-btn:hover {{
    background-color: {BG_WIDGET};
    color: {TEXT_PRIMARY};
}}

QPushButton.sidebar-btn:checked {{
    background-color: {ACCENT_PRIMARY};
    color: {TEXT_PRIMARY};
    font-weight: bold;
}}

/* Cards and Panels */
QFrame.card {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
}}

/* General buttons */
QPushButton {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    color: {TEXT_PRIMARY};
    border-radius: 6px;
    padding: 6px 14px;
    font-weight: 500;
}}

QPushButton:hover {{
    background-color: {BUTTON_HOVER};
    border-color: {BUTTON_HOVER};
}}

QPushButton:pressed {{
    background-color: {BUTTON_PRESSED};
}}

QPushButton:disabled {{
    background-color: {BG_PANEL};
    color: {TEXT_MUTED};
    border-color: {BORDER_COLOR};
}}

/* Primary Accent buttons */
QPushButton.accent-btn {{
    background-color: {ACCENT_PRIMARY};
    border: 1px solid {ACCENT_PRIMARY};
    color: {TEXT_PRIMARY};
}}

QPushButton.accent-btn:hover {{
    background-color: {BUTTON_HOVER};
}}

QPushButton.accent-btn:pressed {{
    background-color: {BUTTON_PRESSED};
}}

/* Input elements */
QLineEdit {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 6px 10px;
    color: {TEXT_PRIMARY};
    selection-background-color: {ACCENT_PRIMARY};
}}

QLineEdit:focus {{
    border: 1px solid {ACCENT_PRIMARY};
}}

QComboBox {{
    background-color: {BG_WIDGET};
    border: 1px solid {BORDER_COLOR};
    border-radius: 6px;
    padding: 6px 10px;
    color: {TEXT_PRIMARY};
    min-width: 80px;
}}

QComboBox:focus {{
    border: 1px solid {ACCENT_PRIMARY};
}}

QComboBox::drop-down {{
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 25px;
    border-left-width: 0px;
    border-top-right-radius: 6px;
    border-bottom-right-radius: 6px;
}}

QComboBox QAbstractItemView {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER_COLOR};
    selection-background-color: {ACCENT_PRIMARY};
    selection-color: {TEXT_PRIMARY};
    outline: 0;
}}

/* Scrollbars */
QScrollBar:vertical {{
    border: none;
    background: {BG_DARK};
    width: 8px;
    margin: 0px;
}}

QScrollBar::handle:vertical {{
    background: {BORDER_COLOR};
    min-height: 20px;
    border-radius: 4px;
}}

QScrollBar::handle:vertical:hover {{
    background: {TEXT_MUTED};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

QScrollBar:horizontal {{
    border: none;
    background: {BG_DARK};
    height: 8px;
    margin: 0px;
}}

QScrollBar::handle:horizontal {{
    background: {BORDER_COLOR};
    min-width: 20px;
    border-radius: 4px;
}}

QScrollBar::handle:horizontal:hover {{
    background: {TEXT_MUTED};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0px;
}}

/* Sliders */
QSlider::groove:horizontal {{
    border: none;
    height: 6px;
    background: {BG_WIDGET};
    border-radius: 3px;
}}

QSlider::handle:horizontal {{
    background: {TEXT_PRIMARY};
    border: 2px solid {ACCENT_PRIMARY};
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}}

QSlider::handle:horizontal:hover {{
    background: {ACCENT_SECONDARY};
    border-color: {TEXT_PRIMARY};
}}

/* List Views and Tables */
QListView, QListWidget {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER_COLOR};
    border-radius: 8px;
    padding: 5px;
}}

QListView::item {{
    padding: 8px 12px;
    border-radius: 4px;
    margin-bottom: 2px;
}}

QListView::item:hover {{
    background-color: {BG_WIDGET};
}}

QListView::item:selected {{
    background-color: {ACCENT_PRIMARY};
    color: {TEXT_PRIMARY};
}}

/* Labels and Headers */
QLabel {{
    background-color: transparent;
}}

QLabel#sectionTitle {{
    font-size: 18px;
    font-weight: bold;
    color: {TEXT_PRIMARY};
}}

QLabel#sectionSub {{
    font-size: 12px;
    color: {TEXT_SECONDARY};
}}

/* Tooltips */
QToolTip {{
    background-color: {BG_PANEL};
    border: 1px solid {BORDER_COLOR};
    color: {TEXT_PRIMARY};
    padding: 5px;
    border-radius: 4px;
}}
"""
