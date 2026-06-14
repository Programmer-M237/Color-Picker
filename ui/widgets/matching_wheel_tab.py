import math

from PySide6.QtCore import Qt, QPointF, QRectF, Signal
from PySide6.QtGui import QColor, QPainter, QPen, QBrush, QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QComboBox, QScrollArea, QCheckBox
)

from core.color_utils import rgb_to_hsl, hsl_to_rgb
from ui.widgets.custom_widgets import ColorCard


def hsl_color(h, s=86, l=52):
    return hsl_to_rgb(h % 360, s, l)


class MatchingWheel(QWidget):
    """Draws a 12-step color wheel and highlights the selected relationships."""

    colorPicked = Signal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(300, 300)
        self.angles = []
        self.labels = []

    def setScheme(self, angles, labels):
        self.angles = [angle % 360 for angle in angles]
        self.labels = labels
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        size = min(self.width(), self.height()) - 32
        radius = size / 2
        center = QPointF(self.width() / 2, self.height() / 2)
        wheel_rect = QRectF(center.x() - radius, center.y() - radius, size, size)

        segment_count = 12
        for index in range(segment_count):
            hue = index * 30
            color = QColor(*hsl_color(hue))
            painter.setPen(QPen(QColor("#121416"), 2))
            painter.setBrush(QBrush(color))
            # Qt starts at 3 o'clock and uses sixteenths of a degree.
            painter.drawPie(wheel_rect, int((-hue - 15) * 16), int(-30 * 16))

        inner_radius = radius * 0.45
        painter.setBrush(QBrush(QColor("#121416")))
        painter.setPen(QPen(QColor("#2F3338"), 2))
        painter.drawEllipse(center, inner_radius, inner_radius)

        painter.setPen(QPen(QColor(255, 255, 255, 48), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(center, radius, radius)

        if len(self.angles) > 1:
            points = [self.pointOnWheel(center, radius * 0.72, angle) for angle in self.angles]
            painter.setPen(QPen(QColor("#FFFFFF"), 3))
            for idx, point in enumerate(points):
                painter.drawLine(point, points[(idx + 1) % len(points)])

        for index, angle in enumerate(self.angles):
            point = self.pointOnWheel(center, radius * 0.72, angle)
            rgb = hsl_color(angle)
            painter.setPen(QPen(QColor("#FFFFFF"), 4))
            painter.setBrush(QBrush(QColor(*rgb)))
            painter.drawEllipse(point, 13, 13)

            if index < len(self.labels):
                label_point = self.pointOnWheel(center, radius * 0.93, angle)
                painter.setPen(QColor("#FFFFFF"))
                painter.setFont(QFont("Segoe UI", 8, QFont.Bold))
                painter.drawText(
                    QRectF(label_point.x() - 42, label_point.y() - 10, 84, 20),
                    Qt.AlignCenter,
                    self.labels[index],
                )

    def mousePressEvent(self, event):
        # Determine if a user clicked near one of the displayed hue points
        if not self.angles:
            return super().mousePressEvent(event)

        size = min(self.width(), self.height()) - 32
        radius = size / 2
        center = QPointF(self.width() / 2, self.height() / 2)
        points = [self.pointOnWheel(center, radius * 0.72, angle) for angle in self.angles]

        pos = event.pos()
        # pick the nearest point within a tolerance
        best_idx = None
        best_dist = 1e9
        for idx, pt in enumerate(points):
            dx = pos.x() - pt.x()
            dy = pos.y() - pt.y()
            dist = math.hypot(dx, dy)
            if dist < best_dist:
                best_dist = dist
                best_idx = idx

        if best_idx is not None and best_dist <= 18:
            angle = self.angles[best_idx]
            rgb = hsl_color(angle)
            self.colorPicked.emit(rgb)
            return

        return super().mousePressEvent(event)

    def pointOnWheel(self, center, distance, angle):
        radians = math.radians(-angle)
        return QPointF(
            center.x() + math.cos(radians) * distance,
            center.y() + math.sin(radians) * distance,
        )


class MatchingWheelTab(QWidget):
    """
    Visual color matching tab covering traditional wheel families and common
    active-color harmony systems.
    """

    colorSelected = Signal(tuple)

    SCHEMES = [
        {
            "name": "Primary Colors",
            "mode": "fixed",
            "angles": [0, 120, 240],
            "labels": ["Red", "Blue", "Yellow"],
            "description": "The base painter's wheel: red, blue, and yellow. Use this as the foundation for learning how secondary and tertiary colors are mixed.",
        },
        {
            "name": "Secondary Colors",
            "mode": "fixed",
            "angles": [60, 180, 300],
            "labels": ["Orange", "Green", "Violet"],
            "description": "Colors made by mixing two primaries: orange, green, and violet. These are strong supporting families for playful palettes.",
        },
        {
            "name": "Tertiary Colors",
            "mode": "fixed",
            "angles": [30, 90, 150, 210, 270, 330],
            "labels": ["R-O", "Y-O", "Y-G", "B-G", "B-V", "R-V"],
            "description": "Intermediate colors between primary and secondary colors. They help bridge palettes with smoother transitions.",
        },
        {
            "name": "12-Step Color Wheel",
            "mode": "fixed",
            "angles": list(range(0, 360, 30)),
            "labels": [str(i + 1) for i in range(12)],
            "description": "A full color wheel reference containing primary, secondary, and tertiary positions.",
        },
        {
            "name": "Complementary Match",
            "mode": "active",
            "offsets": [0, 180],
            "labels": ["Base", "Opposite"],
            "description": "Best for high contrast. Use one color as the main color and the opposite color as a deliberate accent.",
        },
        {
            "name": "Split Complementary Match",
            "mode": "active",
            "offsets": [0, 150, 210],
            "labels": ["Base", "Split 1", "Split 2"],
            "description": "Keeps strong contrast while feeling softer and easier to balance than a direct complement.",
        },
        {
            "name": "Analogous Match",
            "mode": "active",
            "offsets": [-30, 0, 30],
            "labels": ["Left", "Base", "Right"],
            "description": "Best for calm, related palettes. Choose one dominant color and use the neighbors for subtle support.",
        },
        {
            "name": "Triadic Match",
            "mode": "active",
            "offsets": [0, 120, 240],
            "labels": ["Base", "Triad 1", "Triad 2"],
            "description": "Three evenly spaced colors. Great when you need a palette that is lively but still balanced.",
        },
        {
            "name": "Tetradic Rectangle Match",
            "mode": "active",
            "offsets": [0, 30, 180, 210],
            "labels": ["Base", "Pair 1", "Opposite", "Pair 2"],
            "description": "Two complementary pairs. Use carefully: one dominant color, one accent pair, and restrained neutrals.",
        },
        {
            "name": "Square Match",
            "mode": "active",
            "offsets": [0, 90, 180, 270],
            "labels": ["Base", "Square 1", "Square 2", "Square 3"],
            "description": "Four colors equally spaced around the wheel. Useful for energetic systems, charts, and game-like UI.",
        },
        {
            "name": "Pentadic Match",
            "mode": "active",
            "offsets": [0, 72, 144, 216, 288],
            "labels": ["Base", "Penta 1", "Penta 2", "Penta 3", "Penta 4"],
            "description": "Five evenly spaced colors. Best for illustration, data categories, and expressive palettes.",
        },
        {
            "name": "Monochromatic Match",
            "mode": "mono",
            "labels": ["Deep", "Dark", "Base", "Light", "Soft"],
            "description": "One hue with different lightness levels. This is the safest matching method for clean interfaces.",
        },
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.r, self.g, self.b = 88, 80, 236
        self.initUi()
        # Auto-select mode: when True, clicking a hue will auto-select the best matching scheme
        # Settable via the checkbox in the UI. This keeps the change reversible.
        self.auto_select_mode = True

    def initUi(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(12)

        title = QLabel("Color Matching Wheel", self)
        title.setObjectName("sectionTitle")
        main_layout.addWidget(title)

        subtitle = QLabel(
            "See which colors work best together across primary, secondary, tertiary, and harmony wheel systems.",
            self,
        )
        subtitle.setObjectName("sectionSub")
        subtitle.setWordWrap(True)
        main_layout.addWidget(subtitle)

        content = QHBoxLayout()
        content.setSpacing(18)
        main_layout.addLayout(content)

        left_panel = QFrame(self)
        left_panel.setStyleSheet("""
            QFrame {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 8px;
            }
            QLabel, QComboBox {
                border: none;
            }
        """)
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(14, 14, 14, 14)
        left_layout.setSpacing(10)

        type_label = QLabel("<b>Wheel Type</b>", left_panel)
        type_label.setStyleSheet("font-size: 12px; color: #FFFFFF;")
        left_layout.addWidget(type_label)

        self.scheme_combo = QComboBox(left_panel)
        self.scheme_combo.addItems([scheme["name"] for scheme in self.SCHEMES])
        self.scheme_combo.currentIndexChanged.connect(self.updateScheme)
        left_layout.addWidget(self.scheme_combo)

        self.auto_select_cb = QCheckBox("Auto-select scheme on click", left_panel)
        self.auto_select_cb.setChecked(True)
        self.auto_select_cb.stateChanged.connect(self._onAutoSelectToggled)
        left_layout.addWidget(self.auto_select_cb)

        self.wheel = MatchingWheel(left_panel)
        left_layout.addWidget(self.wheel, 0, Qt.AlignCenter)
        self.wheel.colorPicked.connect(self.onWheelColorPicked)

        self.description = QLabel(left_panel)
        self.description.setWordWrap(True)
        self.description.setStyleSheet("font-size: 12px; color: #9CA3AF; line-height: 1.35;")
        left_layout.addWidget(self.description)
        left_layout.addStretch()

        content.addWidget(left_panel, 1)

        right_panel = QVBoxLayout()
        right_panel.setSpacing(10)
        content.addLayout(right_panel, 1)

        result_title = QLabel("Matching Colors", self)
        result_title.setObjectName("sectionTitle")
        result_title.setStyleSheet("font-size: 15px;")
        right_panel.addWidget(result_title)

        hint = QLabel("Click any card to make it the active color, then add it to your palette from the sidebar.", self)
        hint.setObjectName("sectionSub")
        hint.setWordWrap(True)
        right_panel.addWidget(hint)

        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.cards_host = QWidget()
        self.cards_host.setStyleSheet("background: transparent;")
        self.cards_layout = QVBoxLayout(self.cards_host)
        self.cards_layout.setContentsMargins(0, 0, 10, 0)
        self.cards_layout.setSpacing(10)
        scroll.setWidget(self.cards_host)
        right_panel.addWidget(scroll)

        self.updateScheme()

    def setColor(self, r, g, b):
        self.r, self.g, self.b = r, g, b
        self.updateScheme()

    def onWheelColorPicked(self, rgb):
        # A color was picked from the wheel graphic — treat like card click
        # Emit upstream and either auto-select the best scheme or simply recenter
        try:
            self.colorSelected.emit(rgb)
        except Exception:
            pass

        # Derive clicked hue
        h, s, l = rgb_to_hsl(*rgb)
        if self.auto_select_cb.isChecked():
            # Choose best scheme and apply it oriented to the clicked hue
            chosen = self.selectBestSchemeForHue(h)
            if chosen:
                scheme_index, base_h = chosen
                # Apply the scheme with the clicked hue as the base/orientation so the
                # wheel graphics and cards update immediately (dynamic lines)
                self.applySchemeWithBase(scheme_index, h)
                # Update combo to reflect which scheme is active
                self.scheme_combo.setCurrentIndex(scheme_index)
                return

        # Default behavior (auto-select disabled): recenter the current scheme on clicked hue
        # This draws matching relationships relative to the clicked hue as well
        current_index = self.scheme_combo.currentIndex()
        self.applySchemeWithBase(current_index, h)
        # Keep the card list consistent
        # Also set internal color so other tabs sync
        self.setColor(*rgb)

    def applySchemeWithBase(self, scheme_index, base_hue):
        """Compute angles, labels and colors for `SCHEMES[scheme_index]` using base_hue.

        Immediately updates the wheel graphic and the cards to reflect the dynamic
        matching relationships that include `base_hue`.
        """
        scheme = self.SCHEMES[scheme_index]
        mode = scheme.get("mode", "active")

        if mode == "fixed":
            # rotate the fixed angles so the nearest angle aligns with base_hue
            fixed_angles = scheme.get("angles", [])
            if not fixed_angles:
                return
            # find nearest fixed angle to base_hue
            best = min(fixed_angles, key=lambda a: self._angle_diff(a, base_hue))
            delta = (base_hue - best) % 360
            angles = [ (a + delta) % 360 for a in fixed_angles ]
            labels = scheme.get("labels", [])
            colors = [ (label, hsl_color(angle), f"Hue {int(angle)%360} deg") for label, angle in zip(labels, angles) ]
        elif mode == "mono":
            labels = scheme.get("labels", [])
            lightness_steps = [18, 32, 52, 68, 84]
            angles = [base_hue for _ in lightness_steps]
            colors = []
            for label, lstep in zip(labels, lightness_steps):
                rgb = hsl_to_rgb(base_hue, max(35, 86), lstep)
                colors.append((label, rgb, f"hsl({base_hue:.0f}, 86%, {lstep}%)"))
        else:
            offsets = scheme.get("offsets", [])
            labels = scheme.get("labels", [])
            angles = [ (base_hue + off) % 360 for off in offsets ]
            colors = []
            # use saturated values from current base color approximation
            for label, angle in zip(labels, angles):
                rgb = hsl_to_rgb(angle, 86, 52)
                colors.append((label, rgb, f"hsl({int(angle)}, 86%, 52%)"))

        # Apply to wheel and cards
        self.wheel.setScheme(angles, labels)
        self.description.setText(scheme.get("description", ""))
        self.populateCards(colors)

    def _onAutoSelectToggled(self, state):
        self.auto_select_mode = bool(state)

    def updateScheme(self):
        scheme = self.SCHEMES[self.scheme_combo.currentIndex()]
        angles, labels, colors = self.buildScheme(scheme)
        self.wheel.setScheme(angles, labels)
        self.description.setText(scheme["description"])
        self.populateCards(colors)

    def buildScheme(self, scheme):
        if scheme["mode"] == "fixed":
            angles = scheme["angles"]
            colors = [
                (label, hsl_color(angle), f"Hue {angle % 360} deg")
                for label, angle in zip(scheme["labels"], angles)
            ]
            return angles, scheme["labels"], colors

        base_h, base_s, base_l = rgb_to_hsl(self.r, self.g, self.b)

        if scheme["mode"] == "mono":
            lightness_steps = [18, 32, base_l, 68, 84]
            angles = [base_h for _ in lightness_steps]
            colors = []
            for label, lightness in zip(scheme["labels"], lightness_steps):
                rgb = hsl_to_rgb(base_h, max(35, base_s), lightness)
                colors.append((label, rgb, f"hsl({base_h}, {max(35, base_s)}%, {lightness}%)"))
            return angles, scheme["labels"], colors

        angles = [(base_h + offset) % 360 for offset in scheme["offsets"]]
        colors = []
        for label, angle in zip(scheme["labels"], angles):
            rgb = hsl_to_rgb(angle, base_s, base_l)
            colors.append((label, rgb, f"hsl({angle}, {base_s}%, {base_l}%)"))
        return angles, scheme["labels"], colors

    def _angle_diff(self, a, b):
        d = abs((a - b + 180) % 360 - 180)
        return d

    def selectBestSchemeForHue(self, hue):
        """Find the best scheme that can include the clicked hue.

        Returns (scheme_index, base_h) where base_h is the base hue used to orient the scheme.
        """
        candidates = []
        for idx, scheme in enumerate(self.SCHEMES):
            mode = scheme.get("mode", "active")
            if mode == "fixed":
                # If the hue is near any fixed angle, offer this scheme (no reorientation)
                for a in scheme.get("angles", []):
                    if self._angle_diff(hue, a) <= 8:
                        # base_h is not relevant; use current hue as base to allow consistent rendering
                        candidates.append((idx, a, 200 - len(scheme.get("angles", []))))
                        break
            elif mode == "mono":
                # Monochrome can always center on the hue
                candidates.append((idx, hue, 80 - len(scheme.get("labels", []))))
            else:
                offsets = scheme.get("offsets", [])
                # For each offset, compute base_h so that clicked hue equals base_h + offset
                for off in offsets:
                    base_h = (hue - off) % 360
                    # score prefers fewer members and active schemes
                    score = 100 - len(offsets)
                    candidates.append((idx, base_h, score))

        if not candidates:
            return None

        # Choose highest score, then smallest member count
        def score_key(item):
            idx, base_h, score = item
            size = len(self.SCHEMES[idx].get("angles", self.SCHEMES[idx].get("offsets", [])))
            return (score, -size)

        candidates.sort(key=score_key, reverse=True)
        chosen_idx, chosen_base, _ = candidates[0]
        return chosen_idx, chosen_base

    def populateCards(self, colors):
        while self.cards_layout.count():
            child = self.cards_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        row = None
        for index, (name, rgb, subtitle) in enumerate(colors):
            if index % 3 == 0:
                row_widget = QWidget(self.cards_host)
                row_widget.setStyleSheet("background: transparent;")
                row = QHBoxLayout(row_widget)
                row.setContentsMargins(0, 0, 0, 0)
                row.setSpacing(10)
                self.cards_layout.addWidget(row_widget)

            card = ColorCard(rgb, name, subtitle, self.cards_host)
            card.setFixedWidth(120)
            card.colorSelected.connect(self.colorSelected.emit)
            row.addWidget(card)

        self.cards_layout.addStretch()
