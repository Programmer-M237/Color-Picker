from pathlib import Path

from PySide6.QtCore import Qt, QSize, Slot, QTimer
from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QFrame, QLabel, QSplitter)
from PySide6.QtGui import QIcon, QColor

from ui.style import DARK_STYLE
from ui.widgets.palette_sidebar import PaletteSidebar
from ui.widgets.color_picker_tab import ColorPickerTab
from ui.widgets.harmonies_tab import HarmoniesTab
from ui.widgets.variations_tab import VariationsTab
from ui.widgets.libraries_tab import LibrariesTab
from ui.widgets.contrast_tab import ContrastTab
from ui.widgets.help_tab import HelpTab
from ui.widgets.matching_wheel_tab import MatchingWheelTab

from core.libraries import find_nearest_match
from core.color_utils import rgb_to_hex

APP_ICON_PATH = Path(__file__).resolve().parent.parent / "assets" / "app_icon.ico"

class MainWindow(QMainWindow):
    """
    Main Application Window. Coordinates global color states across tabs
    and manages the split panel layout (Sidebar Navigation, Content, Palette).
    """
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Spectrum - Advanced Color Management System")
        self.setWindowIcon(QIcon(str(APP_ICON_PATH)))
        self.setMinimumSize(1100, 720)
        self.active_color = (88, 80, 236)  # Default color (indigo)
        
        # Apply premium stylesheet
        self.setStyleSheet(DARK_STYLE)
        
        # Setup debounce timer for resource-intensive tab syncs
        self.sync_timer = QTimer(self)
        self.sync_timer.setSingleShot(True)
        self.sync_timer.setInterval(120)  # 120ms debounce interval for buttery smooth drag
        self.sync_timer.timeout.connect(self.performSync)

        self.initUi()
        self.syncTabs(self.active_color)

    def initUi(self):
        # Central Widget layout
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        
        main_h_layout = QHBoxLayout(central_widget)
        main_h_layout.setContentsMargins(0, 0, 0, 0)
        main_h_layout.setSpacing(0)

        # 1. SIDEBAR NAVIGATION PANEL
        sidebar = QFrame(self)
        sidebar.setObjectName("sidebarPanel")
        sidebar.setFixedWidth(180)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 15, 10, 15)
        sidebar_layout.setSpacing(6)

        # App Logo / Header
        logo_layout = QHBoxLayout()
        logo_icon = QLabel("🌈")
        logo_icon.setStyleSheet("font-size: 20px;")
        logo_title = QLabel("Spectrum")
        logo_title.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
        logo_layout.addWidget(logo_icon)
        logo_layout.addWidget(logo_title)
        logo_layout.addStretch()
        sidebar_layout.addLayout(logo_layout)
        sidebar_layout.addSpacing(15)

        # Sidebar navigation buttons
        self.nav_buttons = []
        self.tabs_info = [
            ("Color Picker", "🎨"),
            ("Color Harmonies", "🎡"),
            ("Variations", "📊"),
            ("Color Libraries", "📚"),
            ("Contrast Checker", "👁️"),
            ("Matching Color Wheel", "🧭"),
            ("Help", "?")
        ]

        for idx, (name, icon) in enumerate(self.tabs_info):
            btn = QPushButton(f"{icon}  {name}", sidebar)
            btn.setObjectName(f"navBtn_{idx}")
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setProperty("tab_index", idx)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #9CA3AF;
                    border: none;
                    border-radius: 6px;
                    padding: 10px 12px;
                    text-align: left;
                    font-weight: 500;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background-color: #24272B;
                    color: #FFFFFF;
                }
                QPushButton:checked {
                    background-color: #5850EC;
                    color: #FFFFFF;
                    font-weight: bold;
                }
            """)
            btn.clicked.connect(self.onNavButtonClicked)
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        # Set first checked
        self.nav_buttons[0].setChecked(True)

        sidebar_layout.addStretch()

        # Footer info in sidebar
        footer = QLabel("v1.0.0")
        footer.setStyleSheet("color: #6B7280; font-size: 10px;")
        footer.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(footer)

        main_h_layout.addWidget(sidebar)

        # 2. SPLIT CONTENT AND PALETTE PANEL (allows resizing between main tabs and palette sidebar)
        splitter = QSplitter(Qt.Horizontal, self)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #2F3338;
                width: 1px;
            }
        """)

        # Main content area stacked widget
        self.stacked_widget = QStackedWidget(splitter)
        
        # Instantiate tabs
        self.picker_tab = ColorPickerTab(self)
        self.harmonies_tab = HarmoniesTab(self)
        self.variations_tab = VariationsTab(self)
        self.libraries_tab = LibrariesTab(self)
        self.contrast_tab = ContrastTab(self)
        self.help_tab = HelpTab(self)
        self.matching_tab = MatchingWheelTab(self)

        # Add tabs to stack
        self.stacked_widget.addWidget(self.picker_tab)
        self.stacked_widget.addWidget(self.harmonies_tab)
        self.stacked_widget.addWidget(self.variations_tab)
        self.stacked_widget.addWidget(self.libraries_tab)
        self.stacked_widget.addWidget(self.contrast_tab)
        self.stacked_widget.addWidget(self.matching_tab)
        self.stacked_widget.addWidget(self.help_tab)

        # Persistent Palette Sidebar
        self.palette_sidebar = PaletteSidebar(splitter)
        
        # Connect layout sizing
        splitter.addWidget(self.stacked_widget)
        splitter.addWidget(self.palette_sidebar)
        # Give stacked widget more stretch ratio than palette
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 1)

        main_h_layout.addWidget(splitter)

        # Sync immediately when user switches tabs
        self.stacked_widget.currentChanged.connect(self.onTabChanged)

        # --- EVENT CONNECTIONS ---
        # Picker tab changes color
        self.picker_tab.colorChanged.connect(self.onColorUpdated)
        
        # Harmony, variations, and libraries card clicks update active color
        self.harmonies_tab.colorSelected.connect(self.updateActiveColorSlot)
        self.matching_tab.colorSelected.connect(self.updateActiveColorSlot)
        self.variations_tab.colorSelected.connect(self.updateActiveColorSlot)
        self.libraries_tab.colorSelected.connect(self.updateActiveColorSlot)

        # Palette sidebar color activation updates active color
        self.palette_sidebar.colorSelected.connect(self.updateActiveColorSlot)

        # Save active color to palette connection
        self.palette_sidebar.add_btn.clicked.connect(self.saveActiveColorToPalette)

    def onNavButtonClicked(self):
        btn = self.sender()
        if btn:
            idx = btn.property("tab_index")
            self.stacked_widget.setCurrentIndex(idx)

    def onTabChanged(self, index):
        # Trigger immediate synchronization on tab switch
        self.sync_timer.stop()
        self.performSync()

    @Slot(tuple, str)
    def onColorUpdated(self, rgb, hex_val):
        self.active_color = rgb
        # Restart the timer to debounce heavy tab regenerations during slider/wheel dragging
        self.sync_timer.start()

    @Slot(tuple)
    def updateActiveColorSlot(self, rgb):
        self.active_color = rgb
        # Sync picker tab UI immediately since it's the originator
        self.picker_tab.setColor(*rgb)
        # Force immediate synchronization for discrete actions (clicks/sidebars)
        self.sync_timer.stop()
        self.performSync()

    def performSync(self):
        self.syncTabs(self.active_color)

    def syncTabs(self, rgb):
        """Dispatches color updates to other inactive tabs for state consistency."""
        self.harmonies_tab.setColor(*rgb)
        # Don't overwrite matching tab when it is in auto-select mode
        try:
            if not getattr(self.matching_tab, "auto_select_cb", None) or not self.matching_tab.auto_select_cb.isChecked():
                self.matching_tab.setColor(*rgb)
        except Exception:
            # fallback to setting color if anything unexpected happens
            self.matching_tab.setColor(*rgb)
        self.variations_tab.setColor(*rgb)
        self.libraries_tab.setColor(*rgb)
        self.contrast_tab.setActiveColor(*rgb)

    def saveActiveColorToPalette(self):
        rgb = self.active_color
        
        # Determine a beautiful name based on the closest standard color matching
        # Look up nearest in Pantone first, then Web CSS
        p_match = find_nearest_match(rgb, "pantone")
        css_match = find_nearest_match(rgb, "css")
        
        name = "Color"
        
        # Select whichever has the closer distance
        p_dist = p_match[2] if p_match else float('inf')
        css_dist = css_match[2] if css_match else float('inf')
        
        if p_dist < css_dist and p_dist < 20:
            name = p_match[3]  # Pantone Name description
        elif css_dist < 20:
            name = css_match[0] # CSS Name
        else:
            name = f"Swatch {rgb_to_hex(*rgb)}"

        self.palette_sidebar.addColor(rgb, name)
