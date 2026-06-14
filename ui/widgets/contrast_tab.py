from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QLineEdit, QFrame, QGridLayout)
from PySide6.QtGui import QColor

from core.color_utils import (rgb_to_hex, hex_to_rgb, calculate_contrast_ratio,
                             check_wcag_compliance)

class ContrastTab(QWidget):
    """
    Accessibility contrast checker demonstrating WCAG 2.1 compliance ratings
    (AA/AAA for normal and large text) with text preview and color swap tools.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.active_rgb = (88, 80, 236)
        self.text_rgb = (255, 255, 255)
        self.bg_rgb = (88, 80, 236)
        self.initUi()

    def initUi(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(20)

        # --- LEFT SIDE: Controls ---
        left_panel = QVBoxLayout()
        left_panel.setSpacing(12)
        left_panel.setAlignment(Qt.AlignTop)

        title = QLabel("Contrast Checker", self)
        title.setObjectName("sectionTitle")
        left_panel.addWidget(title)

        sub_lbl = QLabel("Check readability compliance based on WCAG 2.1 contrast ratio guidelines.", self)
        sub_lbl.setObjectName("sectionSub")
        sub_lbl.setWordWrap(True)
        left_panel.addWidget(sub_lbl)

        # Text Color Input
        text_box = QFrame(self)
        text_box.setStyleSheet("background-color: #1A1D20; border: 1px solid #2F3338; border-radius: 8px;")
        tb_layout = QVBoxLayout(text_box)
        tb_layout.setContentsMargins(10, 10, 10, 10)
        tb_layout.setSpacing(6)
        
        text_hdr = QHBoxLayout()
        text_hdr.addWidget(QLabel("<b>Text Color (Foreground)</b>"))
        self.use_active_text_btn = QPushButton("Use Active", text_box)
        self.use_active_text_btn.setStyleSheet("font-size: 10px; padding: 2px 6px;")
        self.use_active_text_btn.clicked.connect(self.setTextToActive)
        text_hdr.addWidget(self.use_active_text_btn, 0, Qt.AlignRight)
        tb_layout.addLayout(text_hdr)

        text_ctrl_layout = QHBoxLayout()
        self.text_swatch = QFrame(text_box)
        self.text_swatch.setFixedSize(24, 24)
        self.text_swatch.setStyleSheet("border-radius: 4px; border: 1px solid rgba(255,255,255,0.1);")
        self.text_input = QLineEdit(text_box)
        self.text_input.setPlaceholderText("#FFFFFF")
        self.text_input.textEdited.connect(self.onTextHexEdited)
        text_ctrl_layout.addWidget(self.text_swatch)
        text_ctrl_layout.addWidget(self.text_input)
        tb_layout.addLayout(text_ctrl_layout)
        left_panel.addWidget(text_box)

        # Background Color Input
        bg_box = QFrame(self)
        bg_box.setStyleSheet("background-color: #1A1D20; border: 1px solid #2F3338; border-radius: 8px;")
        bb_layout = QVBoxLayout(bg_box)
        bb_layout.setContentsMargins(10, 10, 10, 10)
        bb_layout.setSpacing(6)
        
        bg_hdr = QHBoxLayout()
        bg_hdr.addWidget(QLabel("<b>Background Color</b>"))
        self.use_active_bg_btn = QPushButton("Use Active", bg_box)
        self.use_active_bg_btn.setStyleSheet("font-size: 10px; padding: 2px 6px;")
        self.use_active_bg_btn.clicked.connect(self.setBgToActive)
        bg_hdr.addWidget(self.use_active_bg_btn, 0, Qt.AlignRight)
        bb_layout.addLayout(bg_hdr)

        bg_ctrl_layout = QHBoxLayout()
        self.bg_swatch = QFrame(bg_box)
        self.bg_swatch.setFixedSize(24, 24)
        self.bg_swatch.setStyleSheet("border-radius: 4px; border: 1px solid rgba(255,255,255,0.1);")
        self.bg_input = QLineEdit(bg_box)
        self.bg_input.setPlaceholderText("#000000")
        self.bg_input.textEdited.connect(self.onBgHexEdited)
        bg_ctrl_layout.addWidget(self.bg_swatch)
        bg_ctrl_layout.addWidget(self.bg_input)
        bb_layout.addLayout(bg_ctrl_layout)
        left_panel.addWidget(bg_box)

        # Swap button
        self.swap_btn = QPushButton("⇄ Swap Colors", self)
        self.swap_btn.setStyleSheet("font-weight: bold; background-color: #24272B;")
        self.swap_btn.clicked.connect(self.swapColors)
        left_panel.addWidget(self.swap_btn)

        main_layout.addLayout(left_panel, 1)

        # --- RIGHT SIDE: Preview & Compliance ---
        right_panel = QVBoxLayout()
        right_panel.setSpacing(12)

        # 1. Live Preview Panel
        self.preview_frame = QFrame(self)
        self.preview_frame.setObjectName("previewFrame")
        self.preview_frame.setMinimumHeight(140)
        self.preview_layout = QVBoxLayout(self.preview_frame)
        self.preview_layout.setContentsMargins(15, 15, 15, 15)
        
        self.preview_title = QLabel("Aa", self.preview_frame)
        self.preview_title.setStyleSheet("font-size: 28px; font-weight: bold; background: transparent;")
        self.preview_text = QLabel("Lorem ipsum dolor sit amet, consectetur adipiscing elit. Design is intelligence made visible.", self.preview_frame)
        self.preview_text.setWordWrap(True)
        self.preview_text.setStyleSheet("font-size: 13px; background: transparent;")
        
        self.preview_layout.addWidget(self.preview_title)
        self.preview_layout.addWidget(self.preview_text)
        right_panel.addWidget(self.preview_frame)

        # 2. Compliance Results Frame
        results_frame = QFrame(self)
        results_frame.setStyleSheet("background-color: #1A1D20; border: 1px solid #2F3338; border-radius: 8px;")
        res_layout = QGridLayout(results_frame)
        res_layout.setContentsMargins(12, 12, 12, 12)
        res_layout.setSpacing(10)

        # Large ratio circle
        ratio_sub_layout = QVBoxLayout()
        self.ratio_val_lbl = QLabel("4.5", results_frame)
        self.ratio_val_lbl.setStyleSheet("font-size: 32px; font-weight: bold; color: white;")
        self.ratio_val_lbl.setAlignment(Qt.AlignCenter)
        ratio_lbl = QLabel("Contrast Ratio", results_frame)
        ratio_lbl.setStyleSheet("font-size: 10px; color: #9CA3AF;")
        ratio_lbl.setAlignment(Qt.AlignCenter)
        ratio_sub_layout.addWidget(self.ratio_val_lbl)
        ratio_sub_layout.addWidget(ratio_lbl)
        res_layout.addLayout(ratio_sub_layout, 0, 0, 2, 1)

        # Compliance Rows
        self.aa_normal_lbl = self.createComplianceRow(res_layout, "WCAG AA Normal Text (4.5:1)", 0, 1)
        self.aa_large_lbl = self.createComplianceRow(res_layout, "WCAG AA Large Text (3.0:1)", 1, 1)
        self.aaa_normal_lbl = self.createComplianceRow(res_layout, "WCAG AAA Normal Text (7.0:1)", 2, 1)
        self.aaa_large_lbl = self.createComplianceRow(res_layout, "WCAG AAA Large Text (4.5:1)", 3, 1)

        right_panel.addWidget(results_frame)
        main_layout.addLayout(right_panel, 1.2)

        # Initial run
        self.updateUi()

    def createComplianceRow(self, grid_layout, label_text, row, col):
        lbl = QLabel(label_text, self)
        lbl.setStyleSheet("font-size: 11px; color: #9CA3AF;")
        
        status_badge = QLabel("PASS", self)
        status_badge.setAlignment(Qt.AlignCenter)
        status_badge.setFixedSize(50, 18)
        status_badge.setStyleSheet("border-radius: 4px; font-weight: bold; font-size: 10px;")
        
        grid_layout.addWidget(lbl, row, col)
        grid_layout.addWidget(status_badge, row, col + 1)
        
        return status_badge

    def setColors(self, text_rgb, bg_rgb):
        self.text_rgb = text_rgb
        self.bg_rgb = bg_rgb
        self.updateUi()

    def setActiveColor(self, r, g, b):
        self.active_rgb = (r, g, b)

    def setTextToActive(self):
        self.text_rgb = self.active_rgb
        self.updateUi()

    def setBgToActive(self):
        self.bg_rgb = self.active_rgb
        self.updateUi()

    def swapColors(self):
        self.text_rgb, self.bg_rgb = self.bg_rgb, self.text_rgb
        self.updateUi()

    def onTextHexEdited(self, text):
        text = text.strip()
        if not text.startswith('#'):
            text = '#' + text
        try:
            self.text_rgb = hex_to_rgb(text)
            self.updateUi()
        except ValueError:
            pass

    def onBgHexEdited(self, text):
        text = text.strip()
        if not text.startswith('#'):
            text = '#' + text
        try:
            self.bg_rgb = hex_to_rgb(text)
            self.updateUi()
        except ValueError:
            pass

    def updateUi(self):
        text_hex = rgb_to_hex(*self.text_rgb)
        bg_hex = rgb_to_hex(*self.bg_rgb)

        # Swatch and inputs
        self.text_swatch.setStyleSheet(f"background-color: {text_hex}; border-radius: 4px; border: 1px solid rgba(255,255,255,0.1);")
        self.bg_swatch.setStyleSheet(f"background-color: {bg_hex}; border-radius: 4px; border: 1px solid rgba(255,255,255,0.1);")

        # Set input text without overriding cursor focus if they are typing
        if not self.text_input.hasFocus():
            self.text_input.setText(text_hex)
        if not self.bg_input.hasFocus():
            self.bg_input.setText(bg_hex)

        # Update preview frame style
        self.preview_frame.setStyleSheet(f"""
            QFrame#previewFrame {{
                background-color: {bg_hex};
                border: 1px solid #2F3338;
                border-radius: 8px;
            }}
            QLabel {{
                color: {text_hex};
            }}
        """)

        # Contrast calculations
        ratio = calculate_contrast_ratio(self.text_rgb, self.bg_rgb)
        self.ratio_val_lbl.setText(f"{ratio:.2f}")

        # Check compliance
        checks = check_wcag_compliance(ratio)

        # Update compliance badges
        self.updateBadge(self.aa_normal_lbl, checks["AA_normal"])
        self.updateBadge(self.aa_large_lbl, checks["AA_large"])
        self.updateBadge(self.aaa_normal_lbl, checks["AAA_normal"])
        self.updateBadge(self.aaa_large_lbl, checks["AAA_large"])

    def updateBadge(self, badge_label, is_passing):
        if is_passing:
            badge_label.setText("PASS")
            badge_label.setStyleSheet("background-color: #065F46; color: #34D399; border-radius: 4px; font-weight: bold; font-size: 10px;")
        else:
            badge_label.setText("FAIL")
            badge_label.setStyleSheet("background-color: #7F1D1D; color: #FCA5A5; border-radius: 4px; font-weight: bold; font-size: 10px;")
