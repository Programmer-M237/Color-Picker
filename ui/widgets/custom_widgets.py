import math
from PySide6.QtCore import Qt, QPoint, QSize, Signal, QRectF
from PySide6.QtGui import (QPainter, QColor, QBrush, QPen, QLinearGradient,
                           QConicalGradient, QRadialGradient, QMouseEvent, QPainterPath)
from PySide6.QtWidgets import (QWidget, QSlider, QLabel, QPushButton, QVBoxLayout,
                               QHBoxLayout, QMenu, QApplication)

from core.color_utils import rgb_to_hex, rgb_to_hsl, hsl_to_rgb

class InteractiveColorWheel(QWidget):
    """
    A beautiful, custom circular color wheel displaying Hue & Saturation.
    Uses conical and radial gradients for high-performance rendering.
    """
    colorChanged = Signal(int, int)  # Emits (Hue: 0-360, Saturation: 0-100)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 200)
        self.h = 0   # 0 - 360
        self.s = 100 # 0 - 100
        self.l = 50  # Lightness (fixed for visual display, controlled by slider)
        self.is_dragging = False

    def setColor(self, h, s, l=50):
        self.h = h % 360
        self.s = max(0, min(100, s))
        self.l = l
        self.update()

    def setLightness(self, l):
        self.l = l
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Calculate wheel dimensions
        width = self.width()
        height = self.height()
        radius = min(width, height) / 2.0 - 15  # leave margin for handle
        center = QPoint(width / 2, height / 2)

        # 1. Draw Conical Hue Gradient
        conical_grad = QConicalGradient(center, 0)
        # Add color stops (rainbow)
        conical_grad.setColorAt(0.0, QColor.fromHslF(0.0, 1.0, self.l / 100.0))
        conical_grad.setColorAt(1/6., QColor.fromHslF(5/6., 1.0, self.l / 100.0))
        conical_grad.setColorAt(2/6., QColor.fromHslF(4/6., 1.0, self.l / 100.0))
        conical_grad.setColorAt(3/6., QColor.fromHslF(3/6., 1.0, self.l / 100.0))
        conical_grad.setColorAt(4/6., QColor.fromHslF(2/6., 1.0, self.l / 100.0))
        conical_grad.setColorAt(5/6., QColor.fromHslF(1/6., 1.0, self.l / 100.0))
        conical_grad.setColorAt(1.0, QColor.fromHslF(0.0, 1.0, self.l / 100.0))

        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(conical_grad))
        painter.drawEllipse(center, radius, radius)

        # 2. Draw Radial Saturation Gradient (white at center, fading out)
        radial_grad = QRadialGradient(center, radius)
        # White at center, transparent at edges
        radial_grad.setColorAt(0.0, QColor(255, 255, 255, 255))
        radial_grad.setColorAt(1.0, QColor(255, 255, 255, 0))

        painter.setBrush(QBrush(radial_grad))
        painter.drawEllipse(center, radius, radius)

        # 3. Draw Selected Color Marker / Handle
        # Convert H, S to polar coordinates
        angle_rad = math.radians(-self.h)  # Qt conical gradient goes counter-clockwise
        r_dist = (self.s / 100.0) * radius

        hx = center.x() + r_dist * math.cos(angle_rad)
        hy = center.y() + r_dist * math.sin(angle_rad)

        # Selected color preview for handle interior
        selected_color = QColor.fromHsl(self.h, self.s, self.l)

        # Handle outer ring
        painter.setPen(QPen(QColor("#FFFFFF"), 2.5))
        painter.setBrush(QBrush(selected_color))
        painter.drawEllipse(QPoint(int(hx), int(hy)), 10, 10)

        # Subtle shadow ring on handle
        painter.setPen(QPen(QColor(0, 0, 0, 80), 1))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QPoint(int(hx), int(hy)), 11, 11)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = True
            self.updateColorFromPosition(event.position())

    def mouseMoveEvent(self, event):
        if self.is_dragging:
            self.updateColorFromPosition(event.position())

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.is_dragging = False

    def updateColorFromPosition(self, pos):
        width = self.width()
        height = self.height()
        radius = min(width, height) / 2.0 - 15
        center = QPoint(width / 2, height / 2)

        dx = pos.x() - center.x()
        dy = pos.y() - center.y()
        dist = math.sqrt(dx*dx + dy*dy)

        # Saturation is distance / radius (capped at 1.0)
        s = min(100, int((dist / radius) * 100))

        # Hue is calculated from angle
        angle_rad = math.atan2(dy, dx)
        h = int(math.degrees(-angle_rad)) % 360

        self.h = h
        self.s = s
        self.colorChanged.emit(self.h, self.s)
        self.update()


class GradientSlider(QSlider):
    """
    A premium slider with custom paintEvent that renders a multi-color gradient
    in the groove behind the handle. Perfect for RGB and HSV adjustments.
    """
    def __init__(self, orientation=Qt.Horizontal, parent=None):
        super().__init__(orientation, parent)
        self.setFixedHeight(24)
        self.colors = [QColor("#000000"), QColor("#FFFFFF")]

    def setGradientColors(self, colors):
        """Accepts a list of QColor objects to define the track gradient."""
        self.colors = colors
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        # Groove geometry
        margin_x = 8
        groove_h = 8
        y = (self.height() - groove_h) / 2
        w = self.width() - 2 * margin_x
        rect = QRectF(margin_x, y, w, groove_h)

        # Create gradient
        gradient = QLinearGradient(rect.topLeft(), rect.topRight())
        num_stops = len(self.colors)
        for i, color in enumerate(self.colors):
            stop = i / max(1, num_stops - 1)
            gradient.setColorAt(stop, color)

        # Draw rounded groove
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(gradient))
        painter.drawRoundedRect(rect, 4, 4)

        # Draw handle
        val_range = self.maximum() - self.minimum()
        if val_range == 0:
            val_pct = 0
        else:
            val_pct = (self.value() - self.minimum()) / val_range

        handle_x = margin_x + val_pct * w
        handle_y = self.height() / 2

        # Outer ring
        painter.setPen(QPen(QColor("#FFFFFF"), 2))
        painter.setBrush(QBrush(QColor("#24272B")))
        painter.drawEllipse(QPoint(int(handle_x), int(handle_y)), 7, 7)

        # Inner Accent Dot
        painter.setPen(Qt.NoPen)
        # Use value-based color or primary accent
        painter.setBrush(QBrush(QColor("#5850EC")))
        painter.drawEllipse(QPoint(int(handle_x), int(handle_y)), 3, 3)


class ColorCard(QWidget):
    """
    A premium card component that showcases a color swatch, HEX text, RGB text,
    and includes hover effects, click-to-copy, and a secondary action menu.
    """
    colorSelected = Signal(tuple)  # Emits RGB tuple when clicked

    def __init__(self, rgb, name="Color", subtitle="", parent=None):
        super().__init__(parent)
        self.rgb = rgb
        self.color_name = name
        self.subtitle = subtitle
        self.setCursor(Qt.PointingHandCursor)
        self.initUi()

    def initUi(self):
        # Layout
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(8, 8, 8, 8)
        self.layout.setSpacing(6)

        # Custom card container frame (uses styled classes from QSS)
        self.frame = QWidget(self)
        self.frame.setObjectName("cardFrame")
        self.frame.setStyleSheet("""
            QWidget#cardFrame {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 8px;
            }
            QWidget#cardFrame:hover {
                border-color: #5850EC;
                background-color: #202327;
            }
        """)
        
        frame_layout = QVBoxLayout(self.frame)
        frame_layout.setContentsMargins(6, 6, 6, 6)
        frame_layout.setSpacing(6)

        # 1. Color Swatch
        self.swatch = QWidget(self)
        hex_val = rgb_to_hex(*self.rgb)
        self.swatch.setStyleSheet(f"""
            background-color: {hex_val};
            border-radius: 6px;
            border: 1px solid rgba(255, 255, 255, 0.1);
        """)
        self.swatch.setFixedHeight(80)
        frame_layout.addWidget(self.swatch)

        # 2. Text Content Row
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        self.name_label = QLabel(self.color_name, self)
        self.name_label.setStyleSheet("font-weight: bold; font-size: 12px; color: #FFFFFF;")
        self.name_label.setWordWrap(True)
        info_layout.addWidget(self.name_label)

        self.hex_label = QLabel(hex_val, self)
        self.hex_label.setStyleSheet("font-family: monospace; font-size: 11px; color: #9CA3AF;")
        info_layout.addWidget(self.hex_label)

        if self.subtitle:
            self.sub_label = QLabel(self.subtitle, self)
            self.sub_label.setStyleSheet("font-size: 10px; color: #6B7280;")
            info_layout.addWidget(self.sub_label)

        # Copy & Actions Row
        action_layout = QHBoxLayout()
        action_layout.setSpacing(4)
        
        self.copy_btn = QPushButton("Copy", self)
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #24272B;
                font-size: 10px;
                padding: 3px 8px;
                border-radius: 4px;
                border: 1px solid #2F3338;
            }
            QPushButton:hover {
                background-color: #5850EC;
                border-color: #5850EC;
            }
        """)
        self.copy_btn.clicked.connect(self.copyToClipboard)
        
        self.more_btn = QPushButton("•••", self)
        self.more_btn.setStyleSheet("""
            QPushButton {
                background-color: #24272B;
                font-size: 10px;
                padding: 3px 6px;
                border-radius: 4px;
                border: 1px solid #2F3338;
            }
            QPushButton:hover {
                background-color: #2F3338;
            }
        """)
        self.more_btn.clicked.connect(self.showMenu)

        action_layout.addWidget(self.copy_btn)
        action_layout.addWidget(self.more_btn)
        
        frame_layout.addLayout(info_layout)
        frame_layout.addLayout(action_layout)
        
        self.layout.addWidget(self.frame)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            # Check if clicked on the card but not button
            self.colorSelected.emit(self.rgb)

    def copyToClipboard(self):
        clipboard = QApplication.clipboard()
        hex_val = rgb_to_hex(*self.rgb)
        clipboard.setText(hex_val)
        
        # Micro-animation / feedback
        self.copy_btn.setText("Copied!")
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #10B981;
                color: white;
                font-size: 10px;
                padding: 3px 8px;
                border-radius: 4px;
                border: 1px solid #10B981;
            }
        """)
        # Reset text after 1 second
        from PySide6.QtCore import QTimer
        QTimer.singleShot(1000, self.resetCopyButton)

    def resetCopyButton(self):
        self.copy_btn.setText("Copy")
        self.copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #24272B;
                font-size: 10px;
                padding: 3px 8px;
                border-radius: 4px;
                border: 1px solid #2F3338;
            }
            QPushButton:hover {
                background-color: #5850EC;
                border-color: #5850EC;
            }
        """)

    def showMenu(self):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                color: white;
            }
            QMenu::item:selected {
                background-color: #5850EC;
            }
        """)
        
        copy_hex_action = menu.addAction("Copy HEX")
        copy_rgb_action = menu.addAction("Copy RGB")
        
        action = menu.exec(self.more_btn.mapToGlobal(QPoint(0, self.more_btn.height())))
        
        clipboard = QApplication.clipboard()
        if action == copy_hex_action:
            clipboard.setText(rgb_to_hex(*self.rgb))
        elif action == copy_rgb_action:
            r, g, b = self.rgb
            clipboard.setText(f"rgb({r}, {g}, {b})")
