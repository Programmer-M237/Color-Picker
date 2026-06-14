from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QScrollArea, QFrame)

from ui.widgets.custom_widgets import ColorCard
from core.color_utils import (rgb_to_hsl, hsl_to_rgb, get_complementary,
                             get_monochromatic, get_analogous,
                             get_split_complementary, get_triadic, get_tetradic)

class HarmoniesTab(QWidget):
    """
    Displays harmony combinations for the active color. Clicking any card
    updates the active color, enabling interactive palette exploration.
    """
    colorSelected = Signal(tuple)  # Emits RGB tuple when a card is selected

    def __init__(self, parent=None):
        super().__init__(parent)
        self.r, self.g, self.b = 88, 80, 236
        self.initUi()

    def initUi(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)

        # Header Info
        header_lbl = QLabel("Color Harmonies", self)
        header_lbl.setObjectName("sectionTitle")
        main_layout.addWidget(header_lbl)

        sub_lbl = QLabel("Explore balanced color schemes based on classic color theory. Click a card to set it as active.", self)
        sub_lbl.setObjectName("sectionSub")
        main_layout.addWidget(sub_lbl)

        # Scrollable area for all harmonies
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QVBoxLayout(scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 10, 0)
        self.scroll_layout.setSpacing(15)

        # Create containers for each harmony type
        self.complementary_row = self.createHarmonyRow("Complementary", "Opposite color on the wheel, offering maximum contrast.")
        self.analogous_row = self.createHarmonyRow("Analogous", "Three adjacent colors on the wheel, forming smooth and natural schemes.")
        self.triadic_row = self.createHarmonyRow("Triadic", "Three colors evenly spaced (120° apart) on the wheel, vibrant yet balanced.")
        self.split_row = self.createHarmonyRow("Split-Complementary", "Base color plus two colors adjacent to its complement. High contrast, lower tension.")
        self.tetradic_row = self.createHarmonyRow("Tetradic (Rectangle)", "Four colors arranged in two complementary pairs, rich and complex.")
        self.mono_row = self.createHarmonyRow("Monochromatic", "Varying lightness and saturation of the same base hue.")

        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        self.updateHarmonies()

    def createHarmonyRow(self, title, description):
        container = QFrame(self)
        container.setObjectName("harmonyRowContainer")
        container.setStyleSheet("""
            QFrame#harmonyRowContainer {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 8px;
            }
        """)
        
        row_layout = QVBoxLayout(container)
        row_layout.setContentsMargins(12, 12, 12, 12)
        row_layout.setSpacing(6)

        hdr_layout = QHBoxLayout()
        title_lbl = QLabel(f"<b>{title}</b>", container)
        title_lbl.setStyleSheet("font-size: 13px; color: #FFFFFF;")
        hdr_layout.addWidget(title_lbl)
        
        desc_lbl = QLabel(description, container)
        desc_lbl.setStyleSheet("font-size: 11px; color: #9CA3AF;")
        hdr_layout.addWidget(desc_lbl, 0, Qt.AlignRight)
        
        row_layout.addLayout(hdr_layout)

        # Cards container
        cards_widget = QWidget(container)
        cards_layout = QHBoxLayout(cards_widget)
        cards_layout.setContentsMargins(0, 5, 0, 0)
        cards_layout.setSpacing(10)
        cards_layout.setAlignment(Qt.AlignLeft)
        
        row_layout.addWidget(cards_widget)
        self.scroll_layout.addWidget(container)

        return cards_layout

    def setColor(self, r, g, b):
        self.r, self.g, self.b = r, g, b
        self.updateHarmonies()

    def updateHarmonies(self):
        # Helper to clear a QHBoxLayout
        def clear_layout(layout):
            while layout.count():
                child = layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

        # Clear existing
        clear_layout(self.complementary_row)
        clear_layout(self.analogous_row)
        clear_layout(self.triadic_row)
        clear_layout(self.split_row)
        clear_layout(self.tetradic_row)
        clear_layout(self.mono_row)

        h, s, l = rgb_to_hsl(self.r, self.g, self.b)

        # 1. Complementary
        comp_hsl = get_complementary(h, s, l)
        self.populateRow(self.complementary_row, comp_hsl, ["Base Color", "Complementary"])

        # 2. Analogous
        anal_hsl = get_analogous(h, s, l)
        self.populateRow(self.analogous_row, anal_hsl, ["Analogous Left", "Base Color", "Analogous Right"])

        # 3. Triadic
        tri_hsl = get_triadic(h, s, l)
        self.populateRow(self.triadic_row, tri_hsl, ["Base Color", "Triadic 1", "Triadic 2"])

        # 4. Split Complementary
        split_hsl = get_split_complementary(h, s, l)
        self.populateRow(self.split_row, split_hsl, ["Base Color", "Split Comp 1", "Split Comp 2"])

        # 5. Tetradic
        tet_hsl = get_tetradic(h, s, l)
        self.populateRow(self.tetradic_row, tet_hsl, ["Base Color", "Tetradic 1", "Tetradic 2", "Tetradic 3"])

        # 6. Monochromatic
        mono_hsl = get_monochromatic(h, s, l)
        self.populateRow(self.mono_row, mono_hsl, [f"Mono {i+1}" for i in range(len(mono_hsl))])

    def populateRow(self, row_layout, hsl_list, names):
        for idx, hsl in enumerate(hsl_list):
            rgb = hsl_to_rgb(*hsl)
            name = names[idx] if idx < len(names) else "Color"
            
            card = ColorCard(rgb, name, f"hsl({hsl[0]}, {hsl[1]}%, {hsl[2]}%)", self)
            card.setFixedWidth(110)
            card.colorSelected.connect(self.colorSelected.emit)
            row_layout.addWidget(card)
