import sys
from PySide6.QtCore import Qt, Signal, QPoint, QRect, QSize, QTimer
from PySide6.QtGui import (QColor, QPixmap, QPainter, QPen, QBrush, QFont,
                           QGuiApplication, QCursor, QScreen, QPainterPath)
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QSlider, QLineEdit, QFrame,
                               QGridLayout, QApplication)

from ui.widgets.custom_widgets import InteractiveColorWheel, GradientSlider
from core.color_utils import (rgb_to_hex, hex_to_rgb, rgb_to_hsl, hsl_to_rgb,
                             rgb_to_hsv, hsv_to_rgb, rgb_to_cmyk, cmyk_to_rgb)

class ScreenPickerOverlay(QWidget):
    """
    A full-screen frameless overlay that captures the screen and allows
    the user to pick any pixel color, displaying a magnifying loupe.
    """
    colorPicked = Signal(QColor)
    cancelled = Signal()

    def __init__(self):
        super().__init__()
        # Set full screen overlays
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.SubWindow)
        self.setMouseTracking(True)
        self.setCursor(Qt.BlankCursor) # Hide normal cursor

        # Capture desktop
        screen = QGuiApplication.primaryScreen()
        self.screenshot = screen.grabWindow(0)
        self.screen_img = self.screenshot.toImage()

        # Set geometry to cover all screens
        self.setGeometry(screen.geometry())
        self.mouse_pos = QPoint(0, 0)

    def paintEvent(self, event):
        painter = QPainter(self)
        # Draw background screenshot
        painter.drawPixmap(0, 0, self.screenshot)

        # Draw Loupe Magnifier
        x, y = self.mouse_pos.x(), self.mouse_pos.y()
        loupe_radius = 60
        zoom = 9 # zoom factor
        grid_size = 13 # odd number for center pixel

        # Loupe position (offset slightly so it is visible beside mouse)
        lx = x + 30
        ly = y - 30
        # keep inside window
        if lx + loupe_radius * 2 > self.width():
            lx = x - loupe_radius * 2 - 30
        if ly - loupe_radius < 0:
            ly = y + 30

        # Draw magnified pixels inside circular path
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        
        # Clip area
        clip_path = QPainterPath()
        clip_path.addEllipse(lx, ly, loupe_radius * 2, loupe_radius * 2)
        painter.setClipPath(clip_path)

        # Draw magnified pixels
        half_grid = grid_size // 2
        for i in range(grid_size):
            for j in range(grid_size):
                sx = x - half_grid + i
                sy = y - half_grid + j
                
                # Fetch color safely
                if 0 <= sx < self.screen_img.width() and 0 <= sy < self.screen_img.height():
                    pixel_color = QColor(self.screen_img.pixel(sx, sy))
                else:
                    pixel_color = QColor(0, 0, 0)
                
                px = lx + i * zoom + (loupe_radius * 2 - grid_size * zoom) / 2
                py = ly + j * zoom + (loupe_radius * 2 - grid_size * zoom) / 2
                painter.fillRect(QRect(int(px), int(py), zoom, zoom), QBrush(pixel_color))

        # Reset clip
        painter.restore()

        # Loupe border
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(QPen(QColor(255, 255, 255), 3))
        # Draw circular border
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(lx, ly, loupe_radius * 2, loupe_radius * 2)

        # Draw outer thin black border for contrast
        painter.setPen(QPen(QColor(0, 0, 0, 80), 1))
        painter.drawEllipse(lx - 1.5, ly - 1.5, loupe_radius * 2 + 3, loupe_radius * 2 + 3)

        # Draw crosshair in the center of the loupe
        center_x = lx + loupe_radius
        center_y = ly + loupe_radius
        painter.setPen(QPen(QColor(255, 0, 0, 180), 1))
        # Center pixel box highlight
        painter.drawRect(int(center_x - zoom/2), int(center_y - zoom/2), zoom, zoom)

        # Draw current color swatch details at bottom of loupe
        cur_color = QColor(self.screen_img.pixel(x, y))
        hex_text = cur_color.name().upper()
        
        # Panel background for text
        painter.fillRect(int(lx + 10), int(ly + loupe_radius * 2 - 25), int(loupe_radius * 2 - 20), 20, QColor(0, 0, 0, 180))
        painter.setPen(QColor(255, 255, 255))
        painter.setFont(QFont("Consolas", 8, QFont.Bold))
        painter.drawText(QRect(int(lx), int(ly + loupe_radius * 2 - 25), int(loupe_radius * 2), 20), Qt.AlignCenter, hex_text)
        
        painter.restore()

        # Draw small crosshair on cursor
        painter.setPen(QPen(QColor(255, 255, 255, 200), 1.5))
        painter.drawLine(x - 6, y, x + 6, y)
        painter.drawLine(x, y - 6, x, y + 6)

    def mouseMoveEvent(self, event):
        self.mouse_pos = event.position().toPoint()
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            x, y = event.position().toPoint().x(), event.position().toPoint().y()
            if 0 <= x < self.screen_img.width() and 0 <= y < self.screen_img.height():
                color = QColor(self.screen_img.pixel(x, y))
                self.colorPicked.emit(color)
            self.close()
        elif event.button() == Qt.RightButton:
            self.cancelled.emit()
            self.close()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.cancelled.emit()
            self.close()


class ColorPickerTab(QWidget):
    """
    Main Color Picker tab linking the Custom Color Wheel, RGB/HSL/CMYK sliders,
    Hex inputs, and the screenshot-based screen color picker.
    """
    colorChanged = Signal(tuple, str)  # Emits (RGB, Name/Hex)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.r, self.g, self.b = 88, 80, 236  # Default indigo
        self.is_updating = False
        self.initUi()

    def initUi(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(20)

        # --- LEFT SIDE: Wheel and Lightness slider ---
        left_layout = QVBoxLayout()
        left_layout.setSpacing(15)
        left_layout.setAlignment(Qt.AlignTop)

        # Title
        title_label = QLabel("Visual Color Picker", self)
        title_label.setObjectName("sectionTitle")
        left_layout.addWidget(title_label)

        sub_label = QLabel("Drag on the wheel to adjust Hue/Saturation, use the slider for Lightness.", self)
        sub_label.setWordWrap(True)
        sub_label.setObjectName("sectionSub")
        left_layout.addWidget(sub_label)

        # Wheel container
        self.wheel = InteractiveColorWheel(self)
        self.wheel.colorChanged.connect(self.onWheelColorChanged)
        left_layout.addWidget(self.wheel, 0, Qt.AlignCenter)

        # Lightness slider
        light_layout = QVBoxLayout()
        light_layout.setSpacing(4)
        light_hdr = QHBoxLayout()
        light_lbl = QLabel("Lightness (L)", self)
        light_lbl.setStyleSheet("font-weight: bold; color: #9CA3AF;")
        self.light_val_lbl = QLabel("50%", self)
        self.light_val_lbl.setStyleSheet("color: white;")
        light_hdr.addWidget(light_lbl)
        light_hdr.addWidget(self.light_val_lbl, 0, Qt.AlignRight)
        light_layout.addLayout(light_hdr)

        self.light_slider = GradientSlider(Qt.Horizontal, self)
        self.light_slider.setRange(0, 100)
        self.light_slider.setValue(50)
        self.light_slider.valueChanged.connect(self.onLightnessSliderChanged)
        light_layout.addWidget(self.light_slider)

        left_layout.addLayout(light_layout)

        # Add some stretch
        left_layout.addStretch()
        main_layout.addLayout(left_layout, 1)

        # --- RIGHT SIDE: Preview and Numerical Sliders ---
        right_layout = QVBoxLayout()
        right_layout.setSpacing(12)

        # Header with Eyedropper
        right_header = QHBoxLayout()
        preview_title = QLabel("Color Specs", self)
        preview_title.setObjectName("sectionTitle")
        right_header.addWidget(preview_title)

        self.eyedropper_btn = QPushButton("Eyedropper", self)
        self.eyedropper_btn.setStyleSheet("""
            QPushButton {
                background-color: #24272B;
                border: 1px solid #2F3338;
                font-size: 11px;
                padding: 4px 10px;
            }
            QPushButton:hover {
                background-color: #5850EC;
                border-color: #5850EC;
            }
        """)
        self.eyedropper_btn.clicked.connect(self.activateEyedropper)
        right_header.addWidget(self.eyedropper_btn, 0, Qt.AlignRight)
        right_layout.addLayout(right_header)

        # Large Color Swatch
        self.swatch_preview = QFrame(self)
        self.swatch_preview.setObjectName("swatchPreview")
        self.swatch_preview.setFixedHeight(90)
        self.swatch_preview.setStyleSheet(f"""
            QFrame#swatchPreview {{
                background-color: rgb({self.r}, {self.g}, {self.b});
                border-radius: 8px;
                border: 1px solid rgba(255,255,255,0.15);
            }}
        """)
        
        swatch_layout = QVBoxLayout(self.swatch_preview)
        swatch_layout.setContentsMargins(10, 10, 10, 10)
        swatch_layout.setAlignment(Qt.AlignCenter)
        
        self.hex_input = QLineEdit(self)
        self.hex_input.setText(rgb_to_hex(self.r, self.g, self.b))
        self.hex_input.setAlignment(Qt.AlignCenter)
        self.hex_input.setStyleSheet("""
            QLineEdit {
                background-color: rgba(0, 0, 0, 130);
                border: 1px solid rgba(255, 255, 255, 0.2);
                border-radius: 6px;
                color: #FFFFFF;
                font-family: Consolas, monospace;
                font-size: 18px;
                font-weight: bold;
                max-width: 140px;
                padding: 4px;
            }
            QLineEdit:focus {
                border-color: #5850EC;
            }
        """)
        self.hex_input.textEdited.connect(self.onHexInputEdited)
        swatch_layout.addWidget(self.hex_input)
        right_layout.addWidget(self.swatch_preview)

        # Grids of numerical sliders (RGB, HSL, CMYK)
        sliders_frame = QFrame(self)
        sliders_frame.setObjectName("slidersFrame")
        sliders_frame.setStyleSheet("""
            QFrame#slidersFrame {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 8px;
            }
        """)
        sliders_layout = QVBoxLayout(sliders_frame)
        sliders_layout.setContentsMargins(10, 12, 10, 12)
        sliders_layout.setSpacing(10)

        grid = QGridLayout()
        grid.setSpacing(8)
        grid.setColumnStretch(1, 1)

        # RGB Sliders
        grid.addWidget(QLabel("<b>RGB Color Model</b>"), 0, 0, 1, 3)
        self.r_slider, self.r_val = self.createSliderRow(grid, "R (Red)", 0, 255, 1)
        self.g_slider, self.g_val = self.createSliderRow(grid, "G (Green)", 0, 255, 2)
        self.b_slider, self.b_val = self.createSliderRow(grid, "B (Blue)", 0, 255, 3)
        
        # HSL Sliders
        grid.addWidget(QLabel("<b>HSL Color Model</b>"), 4, 0, 1, 3)
        self.h_slider, self.h_val = self.createSliderRow(grid, "H (Hue)", 0, 359, 5)
        self.s_slider, self.s_val = self.createSliderRow(grid, "S (Sat)", 0, 100, 6)
        self.l_slider, self.l_val = self.createSliderRow(grid, "L (Light)", 0, 100, 7)

        # CMYK Sliders
        grid.addWidget(QLabel("<b>CMYK Color Model</b>"), 8, 0, 1, 3)
        self.c_slider, self.c_val = self.createSliderRow(grid, "C (Cyan)", 0, 100, 9)
        self.m_slider, self.m_val = self.createSliderRow(grid, "M (Magenta)", 0, 100, 10)
        self.y_slider, self.y_val = self.createSliderRow(grid, "Y (Yellow)", 0, 100, 11)
        self.k_slider, self.k_val = self.createSliderRow(grid, "K (Black)", 0, 100, 12)

        # Connections
        self.r_slider.valueChanged.connect(self.onRgbSliderMoved)
        self.g_slider.valueChanged.connect(self.onRgbSliderMoved)
        self.b_slider.valueChanged.connect(self.onRgbSliderMoved)

        self.h_slider.valueChanged.connect(self.onHslSliderMoved)
        self.s_slider.valueChanged.connect(self.onHslSliderMoved)
        self.l_slider.valueChanged.connect(self.onHslSliderMoved)

        self.c_slider.valueChanged.connect(self.onCmykSliderMoved)
        self.m_slider.valueChanged.connect(self.onCmykSliderMoved)
        self.y_slider.valueChanged.connect(self.onCmykSliderMoved)
        self.k_slider.valueChanged.connect(self.onCmykSliderMoved)

        sliders_layout.addLayout(grid)
        right_layout.addWidget(sliders_frame)

        main_layout.addLayout(right_layout, 1)

        # Initialize sliders values
        self.updateUiFromRgb()

    def createSliderRow(self, grid, label_text, min_val, max_val, row_idx):
        lbl = QLabel(label_text, self)
        lbl.setStyleSheet("color: #9CA3AF; font-size: 11px;")
        
        slider = GradientSlider(Qt.Horizontal, self)
        slider.setRange(min_val, max_val)
        
        val_lbl = QLabel(f"{min_val}", self)
        val_lbl.setStyleSheet("font-family: monospace; font-size: 11px; min-width: 30px;")
        val_lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        
        grid.addWidget(lbl, row_idx, 0)
        grid.addWidget(slider, row_idx, 1)
        grid.addWidget(val_lbl, row_idx, 2)
        
        return slider, val_lbl

    def setColor(self, r, g, b):
        self.r, self.g, self.b = r, g, b
        self.updateUiFromRgb()
        self.colorChanged.emit((r, g, b), rgb_to_hex(r, g, b))

    def updateUiFromRgb(self):
        if self.is_updating:
            return
        self.is_updating = True

        r, g, b = self.r, self.g, self.b
        hex_str = rgb_to_hex(r, g, b)
        
        # Swatch / Hex input
        self.swatch_preview.setStyleSheet(f"""
            QFrame#swatchPreview {{
                background-color: {hex_str};
                border-radius: 8px;
                border: 1px solid rgba(255,255,255,0.15);
            }}
        """)
        self.hex_input.setText(hex_str)

        # RGB Sliders
        self.r_slider.setValue(r)
        self.g_slider.setValue(g)
        self.b_slider.setValue(b)
        self.r_val.setText(str(r))
        self.g_val.setText(str(g))
        self.b_val.setText(str(b))

        # Dynamic RGB Slider backgrounds
        self.r_slider.setGradientColors([QColor(0, g, b), QColor(255, g, b)])
        self.g_slider.setGradientColors([QColor(r, 0, b), QColor(r, 255, b)])
        self.b_slider.setGradientColors([QColor(r, g, 0), QColor(r, g, 255)])

        # HSL conversion & Sliders
        h, s, l = rgb_to_hsl(r, g, b)
        self.h_slider.setValue(h)
        self.s_slider.setValue(s)
        self.l_slider.setValue(l)
        self.h_val.setText(f"{h}°")
        self.s_val.setText(f"{s}%")
        self.l_val.setText(f"{l}%")

        # Dynamic HSL Slider backgrounds
        # Hue slider gets full rainbow
        h_stops = [QColor.fromHsl(hue, s, l) for hue in range(0, 360, 60)]
        self.h_slider.setGradientColors(h_stops)
        self.s_slider.setGradientColors([QColor.fromHsl(h, 0, l), QColor.fromHsl(h, 100, l)])
        self.l_slider.setGradientColors([QColor.fromHsl(h, s, 0), QColor.fromHsl(h, s, 50), QColor.fromHsl(h, s, 100)])

        # Wheel update
        self.wheel.setColor(h, s, l)
        self.light_slider.setValue(l)
        self.light_val_lbl.setText(f"{l}%")
        self.light_slider.setGradientColors([QColor.fromHsl(h, s, 0), QColor.fromHsl(h, s, 50), QColor.fromHsl(h, s, 100)])

        # CMYK conversion & Sliders
        c, m, y, k = rgb_to_cmyk(r, g, b)
        self.c_slider.setValue(c)
        self.m_slider.setValue(m)
        self.y_slider.setValue(y)
        self.k_slider.setValue(k)
        self.c_val.setText(f"{c}%")
        self.m_val.setText(f"{m}%")
        self.y_val.setText(f"{y}%")
        self.k_val.setText(f"{k}%")

        # Dynamic CMYK Slider backgrounds
        self.c_slider.setGradientColors([QColor(*cmyk_to_rgb(0, m, y, k)), QColor(*cmyk_to_rgb(100, m, y, k))])
        self.m_slider.setGradientColors([QColor(*cmyk_to_rgb(c, 0, y, k)), QColor(*cmyk_to_rgb(c, 100, y, k))])
        self.y_slider.setGradientColors([QColor(*cmyk_to_rgb(c, m, 0, k)), QColor(*cmyk_to_rgb(c, m, 100, k))])
        self.k_slider.setGradientColors([QColor(*cmyk_to_rgb(c, m, y, 0)), QColor(*cmyk_to_rgb(c, m, y, 100))])

        self.is_updating = False

    def onWheelColorChanged(self, h, s):
        if self.is_updating:
            return
        r, g, b = hsl_to_rgb(h, s, self.light_slider.value())
        self.r, self.g, self.b = r, g, b
        self.updateUiFromRgb()
        self.colorChanged.emit((r, g, b), rgb_to_hex(r, g, b))

    def onLightnessSliderChanged(self, l):
        if self.is_updating:
            return
        h = self.h_slider.value()
        s = self.s_slider.value()
        r, g, b = hsl_to_rgb(h, s, l)
        self.r, self.g, self.b = r, g, b
        self.updateUiFromRgb()
        self.colorChanged.emit((r, g, b), rgb_to_hex(r, g, b))

    def onRgbSliderMoved(self):
        if self.is_updating:
            return
        self.r = self.r_slider.value()
        self.g = self.g_slider.value()
        self.b = self.b_slider.value()
        self.updateUiFromRgb()
        self.colorChanged.emit((self.r, self.g, self.b), rgb_to_hex(self.r, self.g, self.b))

    def onHslSliderMoved(self):
        if self.is_updating:
            return
        h = self.h_slider.value()
        s = self.s_slider.value()
        l = self.l_slider.value()
        self.r, self.g, self.b = hsl_to_rgb(h, s, l)
        self.updateUiFromRgb()
        self.colorChanged.emit((self.r, self.g, self.b), rgb_to_hex(self.r, self.g, self.b))

    def onCmykSliderMoved(self):
        if self.is_updating:
            return
        c = self.c_slider.value()
        m = self.m_slider.value()
        y = self.y_slider.value()
        k = self.k_slider.value()
        self.r, self.g, self.b = cmyk_to_rgb(c, m, y, k)
        self.updateUiFromRgb()
        self.colorChanged.emit((self.r, self.g, self.b), rgb_to_hex(self.r, self.g, self.b))

    def onHexInputEdited(self, text):
        if self.is_updating:
            return
        text = text.strip()
        # auto add # if missing
        if not text.startswith('#'):
            text = '#' + text
        try:
            r, g, b = hex_to_rgb(text)
            self.r, self.g, self.b = r, g, b
            self.updateUiFromRgb()
            self.colorChanged.emit((r, g, b), text)
        except ValueError:
            # color stays unchanged until hex is valid
            pass

    def activateEyedropper(self):
        # Hide parent main window briefly or keep screen picker on top
        # We spawn ScreenPickerOverlay
        self.overlay = ScreenPickerOverlay()
        self.overlay.colorPicked.connect(self.onEyedropperColorPicked)
        self.overlay.show()

    def onEyedropperColorPicked(self, qcolor):
        r, g, b = qcolor.red(), qcolor.green(), qcolor.blue()
        self.setColor(r, g, b)
