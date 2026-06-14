from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QLineEdit, QTabWidget, QScrollArea, QFrame, QGridLayout)

from ui.widgets.custom_widgets import ColorCard
from core.libraries import PANTONE, RAL_CLASSIC, CSS_COLORS, find_nearest_match

class LibrariesTab(QWidget):
    """
    Searchable databases for Pantone (PMS), RAL, and Web colors. 
    Includes real-time 'Nearest Match' calculations to bridge digital colors to print.
    """
    colorSelected = Signal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.r, self.g, self.b = 88, 80, 236
        self.initUi()

    def initUi(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)

        # Header Info
        header_lbl = QLabel("Color Libraries & Standard Systems", self)
        header_lbl.setObjectName("sectionTitle")
        main_layout.addWidget(header_lbl)

        sub_lbl = QLabel("Bridge digital designs with print and industrial standards (Pantone and RAL Classic).", self)
        sub_lbl.setObjectName("sectionSub")
        main_layout.addWidget(sub_lbl)

        # --- TOP SECTION: Closest real-world match ---
        match_frame = QFrame(self)
        match_frame.setObjectName("matchFrame")
        match_frame.setStyleSheet("""
            QFrame#matchFrame {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 8px;
            }
        """)
        match_layout = QVBoxLayout(match_frame)
        match_layout.setContentsMargins(12, 12, 12, 12)
        match_layout.setSpacing(8)

        match_title = QLabel("<b>Nearest Real-World Equivalents</b>", match_frame)
        match_title.setStyleSheet("font-size: 13px; color: white;")
        match_layout.addWidget(match_title)

        self.matches_container = QHBoxLayout()
        self.matches_container.setSpacing(15)
        match_layout.addLayout(self.matches_container)

        main_layout.addWidget(match_frame)

        # --- BOTTOM SECTION: Tabbed Library Explorer ---
        self.tabs = QTabWidget(self)
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #2F3338;
                background-color: #1A1D20;
                border-radius: 6px;
                top: -1px;
            }
            QTabBar::tab {
                background-color: #121416;
                color: #9CA3AF;
                border: 1px solid #2F3338;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 6px 16px;
                margin-right: 4px;
            }
            QTabBar::tab:hover {
                background-color: #1A1D20;
                color: white;
            }
            QTabBar::tab:selected {
                background-color: #1A1D20;
                color: white;
                border-color: #2F3338;
                font-weight: bold;
            }
        """)

        # 1. Pantone Tab
        self.pantone_tab = QWidget()
        self.setupLibraryTab(self.pantone_tab, "pantone")
        self.tabs.addTab(self.pantone_tab, "Pantone PMS")

        # 2. RAL Classic Tab
        self.ral_tab = QWidget()
        self.setupLibraryTab(self.ral_tab, "ral")
        self.tabs.addTab(self.ral_tab, "RAL Classic")

        # 3. CSS/Web Named Colors Tab
        self.css_tab = QWidget()
        self.setupLibraryTab(self.css_tab, "css")
        self.tabs.addTab(self.css_tab, "CSS Named")

        main_layout.addWidget(self.tabs)

        self.updateMatches()

    def setupLibraryTab(self, tab_widget, lib_name):
        layout = QVBoxLayout(tab_widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # Search box
        search = QLineEdit(tab_widget)
        search.setPlaceholderText(f"Search color name or code (e.g. 'Classic', 'RAL 3000')...")
        search.textChanged.connect(lambda text: self.filterLibrary(lib_name, text))
        layout.addWidget(search)

        # Scroll grid
        scroll = QScrollArea(tab_widget)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        content = QWidget()
        content.setObjectName("scrollContent")
        content.setStyleSheet("QWidget#scrollContent { background: transparent; }")
        grid = QGridLayout(content)
        grid.setSpacing(10)
        grid.setContentsMargins(0, 0, 10, 0)
        
        scroll.setWidget(content)
        layout.addWidget(scroll)

        # Keep references for filtering
        if lib_name == "pantone":
            self.pantone_grid = grid
            self.pantone_search = search
        elif lib_name == "ral":
            self.ral_grid = grid
            self.ral_search = search
        else:
            self.css_grid = grid
            self.css_search = search

        # Populate initially
        self.populateGrid(lib_name, "")

    def populateGrid(self, lib_name, filter_text):
        # Determine grid and library dataset
        if lib_name == "pantone":
            grid = self.pantone_grid
            dataset = PANTONE
        elif lib_name == "ral":
            grid = self.ral_grid
            dataset = RAL_CLASSIC
        else:
            grid = self.css_grid
            dataset = CSS_COLORS

        # Clear grid
        while grid.count():
            child = grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        filter_text = filter_text.lower()
        items = []

        if lib_name in ("pantone", "ral"):
            for code, data in dataset.items():
                r, g, b, desc = data
                if filter_text in code.lower() or filter_text in desc.lower():
                    items.append((code, (r, g, b), desc))
        else:  # CSS
            for name, rgb in dataset.items():
                if filter_text in name.lower():
                    items.append((name.title(), rgb, "CSS Color"))

        # Cap items limit to 100 to prevent heavy rendering lag
        items = items[:100]

        columns = 4
        for idx, (name, rgb, desc) in enumerate(items):
            card = ColorCard(rgb, name, desc, self)
            card.colorSelected.connect(self.colorSelected.emit)
            
            row = idx // columns
            col = idx % columns
            grid.addWidget(card, row, col)

    def filterLibrary(self, lib_name, text):
        self.populateGrid(lib_name, text)

    def setColor(self, r, g, b):
        self.r, self.g, self.b = r, g, b
        self.updateMatches()

    def updateMatches(self):
        # Clear matches container
        while self.matches_container.count():
            child = self.matches_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        target_rgb = (self.r, self.g, self.b)

        # Find closest match from all three libraries
        pantone_match = find_nearest_match(target_rgb, "pantone")
        ral_match = find_nearest_match(target_rgb, "ral")
        css_match = find_nearest_match(target_rgb, "css")

        matches = [
            ("Pantone PMS", pantone_match),
            ("RAL Classic", ral_match),
            ("CSS Web Color", css_match)
        ]

        for system, match in matches:
            if match:
                code, rgb, dist, desc = match
                # Wrap card in a small vertical panel containing the title and distance
                wrapper = QFrame(self)
                wrapper.setStyleSheet("background: transparent; border: none;")
                wrapper_layout = QVBoxLayout(wrapper)
                wrapper_layout.setContentsMargins(0, 0, 0, 0)
                wrapper_layout.setSpacing(4)
                
                title = QLabel(f"<b>{system} Match</b>")
                title.setStyleSheet("font-size: 11px; color: #9CA3AF;")
                title.setAlignment(Qt.AlignCenter)
                wrapper_layout.addWidget(title)

                dist_text = f"Exact Match" if dist == 0 else f"Distance: {dist}"
                card = ColorCard(rgb, code, f"{desc}\n({dist_text})", self)
                card.colorSelected.connect(self.colorSelected.emit)
                wrapper_layout.addWidget(card)
                
                self.matches_container.addWidget(wrapper)
