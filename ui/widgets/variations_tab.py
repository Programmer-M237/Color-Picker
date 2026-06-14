from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QScrollArea, QFrame)

from ui.widgets.custom_widgets import ColorCard
from core.color_utils import (rgb_to_hsl, hsl_to_rgb, get_shades, get_tints,
                             get_tones, get_saturations)

class VariationsTab(QWidget):
    """
    Displays lists of tints, shades, tones, and saturation increments.
    Helps designers find the exact brightness/saturation step they need.
    """
    colorSelected = Signal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.r, self.g, self.b = 88, 80, 236
        self.initUi()

    def initUi(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)

        # Header Info
        header_lbl = QLabel("Color Variations", self)
        header_lbl.setObjectName("sectionTitle")
        main_layout.addWidget(header_lbl)

        sub_lbl = QLabel("Fine-tune color selection with gradients of shades, tints, tones, and saturations.", self)
        sub_lbl.setObjectName("sectionSub")
        main_layout.addWidget(sub_lbl)

        # Scroll area
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        scroll_content = QWidget()
        scroll_content.setStyleSheet("background: transparent;")
        self.scroll_layout = QVBoxLayout(scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 10, 0)
        self.scroll_layout.setSpacing(15)

        # Setup rows
        self.tints_row = self.createVariationRow("Tints (Add White)", "Gently lighten the color towards pure white.")
        self.shades_row = self.createVariationRow("Shades (Add Black)", "Gradually darken the color towards pure black.")
        self.tones_row = self.createVariationRow("Tones (Add Grey)", "Desaturate and soften the color towards medium grey.")
        self.sats_row = self.createVariationRow("Saturation Range", "Scale the color intensity from grey to maximum saturation.")

        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        self.updateVariations()

    def createVariationRow(self, title, description):
        container = QFrame(self)
        container.setObjectName("variationRowContainer")
        container.setStyleSheet("""
            QFrame#variationRowContainer {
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

        # Scroll area for cards (since there are 10 of them, they might wrap or need horizontal scroll)
        sub_scroll = QScrollArea(container)
        sub_scroll.setWidgetResizable(True)
        sub_scroll.setFixedHeight(175)
        sub_scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        cards_widget = QWidget()
        cards_widget.setStyleSheet("background: transparent;")
        cards_layout = QHBoxLayout(cards_widget)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(10)
        cards_layout.setAlignment(Qt.AlignLeft)

        sub_scroll.setWidget(cards_widget)
        row_layout.addWidget(sub_scroll)
        
        self.scroll_layout.addWidget(container)

        return cards_layout

    def setColor(self, r, g, b):
        self.r, self.g, self.b = r, g, b
        self.updateVariations()

    def updateVariations(self):
        # Clear helper
        def clear_layout(layout):
            while layout.count():
                child = layout.takeAt(0)
                if child.widget():
                    child.widget().deleteLater()

        clear_layout(self.tints_row)
        clear_layout(self.shades_row)
        clear_layout(self.tones_row)
        clear_layout(self.sats_row)

        steps = 10

        # 1. Tints (Base to white)
        tints_rgb = get_tints(self.r, self.g, self.b, steps)
        for idx, rgb in enumerate(tints_rgb):
            pct = int((idx / (steps - 1)) * 100)
            card = ColorCard(rgb, f"{pct}% White", "", self)
            card.setFixedWidth(100)
            card.colorSelected.connect(self.colorSelected.emit)
            self.tints_row.addWidget(card)

        # 2. Shades (Base to black)
        shades_rgb = get_shades(self.r, self.g, self.b, steps)
        for idx, rgb in enumerate(shades_rgb):
            pct = int((idx / (steps - 1)) * 100)
            card = ColorCard(rgb, f"{pct}% Black", "", self)
            card.setFixedWidth(100)
            card.colorSelected.connect(self.colorSelected.emit)
            self.shades_row.addWidget(card)

        # 3. Tones (Base to grey)
        tones_rgb = get_tones(self.r, self.g, self.b, steps)
        for idx, rgb in enumerate(tones_rgb):
            pct = int((idx / (steps - 1)) * 100)
            card = ColorCard(rgb, f"{pct}% Grey", "", self)
            card.setFixedWidth(100)
            card.colorSelected.connect(self.colorSelected.emit)
            self.tones_row.addWidget(card)

        # 4. Saturation (0% to 100%)
        h, s, l = rgb_to_hsl(self.r, self.g, self.b)
        sats_hsl = get_saturations(h, s, l, steps)
        for idx, hsl in enumerate(sats_hsl):
            rgb = hsl_to_rgb(*hsl)
            card = ColorCard(rgb, f"Sat: {hsl[1]}%", "", self)
            card.setFixedWidth(100)
            card.colorSelected.connect(self.colorSelected.emit)
            self.sats_row.addWidget(card)
