from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QScrollArea, QFrame, QPushButton, QStackedWidget,
                               QSizePolicy, QSpacerItem)
from PySide6.QtGui import QColor


# ────────────────────────────────────────────────────────────────────────────
# Help-tab card styling constants (mirrors the app dark theme)
# ────────────────────────────────────────────────────────────────────────────
_CARD_BASE = """
    QFrame#helpCard {{
        background-color: {bg};
        border: 1px solid #2F3338;
        border-radius: 10px;
    }}
"""
_CARD_BG_DEFAULT  = "#1A1D20"
_CARD_BG_TIP      = "#1A2420"   # faint green tint
_CARD_BG_WARNING  = "#241D1A"   # faint amber tint
_CARD_BG_INFO     = "#1A1D24"   # faint blue tint


class HelpTab(QWidget):
    """
    Full in-app user manual for the Spectrum Color Management System.

    Layout:
        Left panel  – chapter navigation (TOC sidebar).
        Right panel – scrollable content for the selected chapter.
    """

    # Chapter definitions: (icon, title)
    CHAPTERS = [
        ("🚀", "Quick Start"),
        ("🗺️", "Workspace Overview"),
        ("🎨", "Color Picker"),
        ("🎡", "Color Harmonies"),
        ("📊", "Color Variations"),
        ("📚", "Color Libraries"),
        ("👁️", "Contrast Checker"),
        ("🎭", "Palette & Export"),
        ("🧪", "Color Theory 101"),
        ("📐", "Color Models"),
        ("💡", "Tips & Shortcuts"),
        ("📖", "Glossary"),
        ("❓", "FAQ"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._active_chapter = 0
        self.initUi()

    # ------------------------------------------------------------------ UI
    def initUi(self):
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── LEFT: Chapter sidebar ──────────────────────────────────────
        sidebar = QFrame(self)
        sidebar.setFixedWidth(195)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #16191B;
                border-right: 1px solid #2F3338;
            }
        """)
        sb_layout = QVBoxLayout(sidebar)
        sb_layout.setContentsMargins(10, 15, 10, 15)
        sb_layout.setSpacing(4)

        # Sidebar header
        hdr = QLabel("📘  Help Guide")
        hdr.setStyleSheet("font-size: 14px; font-weight: bold; color: #FFFFFF; padding-bottom: 6px;")
        sb_layout.addWidget(hdr)

        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color: #2F3338;")
        sb_layout.addWidget(sep)
        sb_layout.addSpacing(4)

        self.chapter_btns = []
        for idx, (icon, title) in enumerate(self.CHAPTERS):
            btn = QPushButton(f"{icon}  {title}", sidebar)
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setProperty("ch_idx", idx)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #9CA3AF;
                    border: none;
                    border-radius: 6px;
                    padding: 7px 10px;
                    text-align: left;
                    font-size: 11px;
                    font-weight: 500;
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
            btn.clicked.connect(self._onChapterClicked)
            sb_layout.addWidget(btn)
            self.chapter_btns.append(btn)

        sb_layout.addStretch()

        ver = QLabel("Spectrum v1.0.0")
        ver.setStyleSheet("color: #6B7280; font-size: 9px;")
        ver.setAlignment(Qt.AlignCenter)
        sb_layout.addWidget(ver)

        root.addWidget(sidebar)

        # ── RIGHT: Stacked chapter pages ───────────────────────────────
        self.stack = QStackedWidget(self)
        self.stack.setStyleSheet("background: transparent;")

        # Build every chapter page
        builders = [
            self._buildQuickStart,
            self._buildWorkspaceOverview,
            self._buildColorPicker,
            self._buildColorHarmonies,
            self._buildColorVariations,
            self._buildColorLibraries,
            self._buildContrastChecker,
            self._buildPaletteExport,
            self._buildColorTheory,
            self._buildColorModels,
            self._buildTipsShortcuts,
            self._buildGlossary,
            self._buildFAQ,
        ]
        for build_fn in builders:
            page = self._makeScrollPage(build_fn)
            self.stack.addWidget(page)

        root.addWidget(self.stack)

        # Select first chapter
        self.chapter_btns[0].setChecked(True)
        self.stack.setCurrentIndex(0)

    # ─────────────────────────────── helpers ───────────────────────────
    def _onChapterClicked(self):
        btn = self.sender()
        if btn:
            idx = btn.property("ch_idx")
            self._active_chapter = idx
            self.stack.setCurrentIndex(idx)

    def _makeScrollPage(self, content_builder_fn):
        """Wrap content_builder_fn output inside a scrollable page."""
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 30)
        layout.setSpacing(14)

        content_builder_fn(layout)

        layout.addStretch()
        scroll.setWidget(container)
        return scroll

    # ── Card factories ─────────────────────────────────────────────────
    def _card(self, title, html, *, icon="", bg=_CARD_BG_DEFAULT, border_accent=None):
        """Create a styled help card with optional accent border."""
        card = QFrame()
        card.setObjectName("helpCard")
        style = _CARD_BASE.format(bg=bg)
        if border_accent:
            style = style.replace("border: 1px solid #2F3338;",
                                  f"border: 1px solid {border_accent}; border-left: 3px solid {border_accent};")
        card.setStyleSheet(style)

        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(8)

        if title:
            prefix = f"{icon}  " if icon else ""
            t = QLabel(f"{prefix}{title}", card)
            t.setStyleSheet("font-size: 14px; color: #FFFFFF; font-weight: bold;")
            lay.addWidget(t)

        body = QLabel(card)
        body.setWordWrap(True)
        body.setTextFormat(Qt.RichText)
        body.setOpenExternalLinks(True)
        body.setText(html)
        body.setStyleSheet("color: #B0B7C3; line-height: 1.55; font-size: 12px;")
        lay.addWidget(body)

        return card

    def _tipCard(self, html):
        return self._card("Tip", html, icon="💡", bg=_CARD_BG_TIP, border_accent="#10B981")

    def _noteCard(self, html):
        return self._card("Note", html, icon="📝", bg=_CARD_BG_INFO, border_accent="#6366F1")

    def _warningCard(self, html):
        return self._card("Important", html, icon="⚠️", bg=_CARD_BG_WARNING, border_accent="#F59E0B")

    def _sectionHeader(self, layout, title, subtitle=""):
        t = QLabel(title)
        t.setObjectName("sectionTitle")
        t.setStyleSheet("font-size: 20px; font-weight: bold; color: #FFFFFF;")
        layout.addWidget(t)
        if subtitle:
            s = QLabel(subtitle)
            s.setWordWrap(True)
            s.setStyleSheet("font-size: 12px; color: #9CA3AF; margin-bottom: 4px;")
            layout.addWidget(s)

    # ==================================================================
    #  CHAPTER BUILDERS
    # ==================================================================

    # 0 ─── Quick Start ────────────────────────────────────────────────
    def _buildQuickStart(self, L):
        self._sectionHeader(L, "🚀  Quick Start Guide",
                            "Get up and running with Spectrum in five simple steps.")

        L.addWidget(self._card("Step 1 — Pick a Base Color", """
            <p>Open the <b>Color Picker</b> tab from the left sidebar. You have several ways to choose a color:</p>
            <ul>
              <li><b>Color Wheel</b> — Click and drag anywhere inside the circular wheel. Moving around the
                  circle changes the <em>hue</em> (the pure color), while moving toward or away from the
                  centre changes <em>saturation</em> (vividness).</li>
              <li><b>Lightness Slider</b> — The horizontal slider underneath the wheel adjusts how light
                  or dark the color is without changing its hue or saturation.</li>
              <li><b>HEX Input</b> — Type a value like <code>#FF6600</code> directly into the field
                  overlaid on the large preview swatch.</li>
              <li><b>RGB / HSL / CMYK Sliders</b> — Fine-tune numerical channel values in the right panel.</li>
            </ul>
            <p>All controls stay synchronised — changing one instantly updates every other control.</p>
        """, icon="🎨"))

        L.addWidget(self._card("Step 2 — Sample from Your Screen", """
            <p>Click the <b>Eyedropper</b> button in the Color Picker tab. A full-screen overlay appears
               with a <b>magnifying loupe</b> that zooms into pixels around your cursor.</p>
            <ul>
              <li><b>Left-click</b> any pixel to capture its color and bring it into Spectrum.</li>
              <li><b>Right-click</b> or press <b>Escape</b> to cancel without picking.</li>
            </ul>
            <p>The loupe shows the current pixel's HEX value and a red crosshair for precision.</p>
        """, icon="🔍"))

        L.addWidget(self._card("Step 3 — Explore Related Colors", """
            <p>Switch to any of the discovery tabs to find colors that work with your base:</p>
            <ul>
              <li><b>Color Harmonies</b> — Theory-based schemes like complementary, analogous, and triadic.</li>
              <li><b>Variations</b> — Tints (lighter), shades (darker), tones (muted), and saturation steps.</li>
              <li><b>Color Libraries</b> — Real-world standards: Pantone PMS, RAL Classic, and CSS named colors.</li>
            </ul>
            <p>Click any color card in these tabs to make it the new active color across the entire app.</p>
        """, icon="🌈"))

        L.addWidget(self._card("Step 4 — Save to Your Palette", """
            <p>When you find a color you want to keep, click the <b>+ Add Active</b> button in the
               <b>Palette Sidebar</b> on the right. The color is stored with an auto-generated name
               based on the nearest Pantone or CSS match.</p>
            <ul>
              <li>Saved colors are displayed as a list with swatch icons and HEX codes.</li>
              <li><b>Double-click</b> any saved swatch to make it the active color again.</li>
              <li><b>Drag and drop</b> list items to reorder your palette.</li>
              <li>Click <b>Clear</b> to remove all saved colors (with confirmation).</li>
            </ul>
        """, icon="💾"))

        L.addWidget(self._card("Step 5 — Export Your Palette", """
            <p>At the bottom of the palette sidebar, choose an export format from the dropdown:</p>
            <ul>
              <li><b>CSS Custom Properties</b> — <code>--color-name: #RRGGBB;</code></li>
              <li><b>SASS/SCSS Variables</b> — <code>$color-name: #RRGGBB;</code></li>
              <li><b>Tailwind CSS</b> — JSON color config for <code>tailwind.config.js</code>.</li>
              <li><b>JSON Dataset</b> — Structured data with name, HEX, and RGB.</li>
              <li><b>SVG Swatches</b> — A vector swatch sheet for design tools.</li>
            </ul>
            <p>Click <b>Generate Export</b> to open a dialog with the generated code. Use the
               <b>Copy to Clipboard</b> button to grab it instantly.</p>
        """, icon="📤"))

        L.addWidget(self._tipCard("""
            <p>You can always return to this guide by clicking the <b>Help</b> button in the left sidebar.
               Navigate between chapters using the table of contents on the left.</p>
        """))

    # 1 ─── Workspace Overview ─────────────────────────────────────────
    def _buildWorkspaceOverview(self, L):
        self._sectionHeader(L, "🗺️  Workspace Overview",
                            "Understand the three-panel layout that powers your workflow.")

        L.addWidget(self._card("Application Layout", """
            <p>Spectrum uses a <b>three-panel layout</b> that stays consistent across every feature:</p>
            <table style="border-collapse: collapse; width: 100%; margin-top: 6px;">
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 6px 10px; color: #5850EC; font-weight: bold; width: 140px;">Left Sidebar</td>
                <td style="padding: 6px 10px;">Navigation buttons for switching between feature tabs. The
                    highlighted button indicates the active tab. Tabs include Color Picker, Harmonies,
                    Variations, Libraries, Contrast Checker, and Help.</td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 6px 10px; color: #5850EC; font-weight: bold;">Main Content Area</td>
                <td style="padding: 6px 10px;">The central workspace that shows the selected tab's
                    controls, visualisations, and color grids. This is where you do most of your work.</td>
              </tr>
              <tr>
                <td style="padding: 6px 10px; color: #5850EC; font-weight: bold;">Palette Sidebar</td>
                <td style="padding: 6px 10px;">A persistent panel on the right that holds your saved
                    palette colors and export controls. It stays visible in every tab so you can save
                    a color at any time.</td>
              </tr>
            </table>
        """, icon="📐"))

        L.addWidget(self._card("Resizable Splitter", """
            <p>The vertical divider between the <b>main content area</b> and the <b>palette sidebar</b>
               is draggable. Grab it to give more room to whichever panel you are actively using.</p>
            <ul>
              <li>Drag <b>left</b> to expand the palette sidebar.</li>
              <li>Drag <b>right</b> to expand the main content area.</li>
            </ul>
            <p>This is especially useful when you're working in the libraries tab (which shows a color
               grid) versus exporting (where you need more palette space).</p>
        """, icon="↔️"))

        L.addWidget(self._card("Active Color Concept", """
            <p>Spectrum has a single <b>active color</b> that flows through every tab:</p>
            <ul>
              <li>When you change the color in the <b>Color Picker</b>, all other tabs update automatically.</li>
              <li>When you click a color card in <b>Harmonies</b>, <b>Variations</b>, or <b>Libraries</b>,
                  that color becomes the new active color.</li>
              <li>The <b>Contrast Checker</b> can pull the active color into either the text or
                  background slot via the <em>Use Active</em> buttons.</li>
              <li>The <b>+ Add Active</b> button in the palette always saves the current active color.</li>
            </ul>
            <p>This unified flow means you never need to copy-paste values between tabs.</p>
        """, icon="🎯"))

        L.addWidget(self._noteCard("""
            <p>Tab syncing uses a <b>120 ms debounce</b> timer while you drag sliders or the color wheel,
               so the app stays smooth even on modest hardware. Discrete actions (clicking cards, typing
               HEX values) trigger an immediate sync.</p>
        """))

    # 2 ─── Color Picker ───────────────────────────────────────────────
    def _buildColorPicker(self, L):
        self._sectionHeader(L, "🎨  Color Picker Tab",
                            "The primary workspace for defining and fine-tuning colors.")

        L.addWidget(self._card("Interactive Color Wheel", """
            <p>The large circular wheel is a <b>Hue–Saturation</b> selector:</p>
            <ul>
              <li><b>Angular position</b> determines the <em>Hue</em> (0°–360°). Red is at 0°, green
                  at 120°, and blue at 240°.</li>
              <li><b>Distance from the centre</b> determines <em>Saturation</em> (0–100 %).
                  The centre is fully desaturated (grey/white), while the outer edge is fully vivid.</li>
              <li>Click anywhere or <b>click and drag</b> to explore colours interactively. The wheel
                  adapts its colours in real time based on the current lightness.</li>
            </ul>
            <p>A round <b>handle marker</b> shows your current selection with a white border ring
               filled with the selected colour.</p>
        """, icon="🔵"))

        L.addWidget(self._card("Lightness Slider", """
            <p>Below the wheel sits a horizontal <b>Lightness (L)</b> slider that controls how bright
               or dark the colour is:</p>
            <ul>
              <li><b>0 %</b> — pure black, regardless of hue.</li>
              <li><b>50 %</b> — the "true" colour, as vivid as the hue allows.</li>
              <li><b>100 %</b> — pure white, regardless of hue.</li>
            </ul>
            <p>The slider groove renders a live gradient from black through the current hue to white,
               so you can visually see the entire lightness range. The percentage is displayed on the
               right side of the header.</p>
        """, icon="☀️"))

        L.addWidget(self._card("Eyedropper (Screen Color Picker)", """
            <p>Click the <b>Eyedropper</b> button at the top-right of the Color Specs panel to launch
               the screen capture overlay.</p>
            <p><b>How it works:</b></p>
            <ol>
              <li>The app takes a screenshot of your entire primary display.</li>
              <li>A full-screen overlay appears. Your cursor is replaced by a <b>crosshair</b>.</li>
              <li>A <b>magnifying loupe</b> (circle) follows your cursor, showing a 13×13 pixel zoom
                  of the area under the cursor so you can target individual pixels.</li>
              <li>The <b>HEX value</b> of the pixel under the crosshair is shown at the bottom of the loupe.</li>
              <li><b>Left-click</b> to accept the colour — the overlay closes and the picked colour
                  becomes the active colour.</li>
              <li><b>Right-click</b> or <b>Escape</b> to cancel.</li>
            </ol>
        """, icon="🔍"))

        L.addWidget(self._card("HEX Input Field", """
            <p>The large swatch in the right panel contains a <b>HEX input field</b> overlaid on top.</p>
            <ul>
              <li>Type any valid HEX value (e.g. <code>#FF6600</code>, <code>#F60</code>, or
                  <code>FF6600</code> without the hash). The app auto-prepends <code>#</code> if missing.</li>
              <li>Short-form 3-character HEX (<code>#F60</code>) is automatically expanded to 6 characters
                  (<code>#FF6600</code>).</li>
              <li>If the value is invalid, the colour stays unchanged until a valid code is entered.</li>
            </ul>
        """, icon="#️⃣"))

        L.addWidget(self._card("RGB, HSL & CMYK Sliders", """
            <p>The right panel contains three groups of numerical sliders for precise control:</p>
            <table style="border-collapse: collapse; width: 100%; margin-top: 6px;">
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 5px 10px; color: #EF4444; font-weight: bold; width: 110px;">RGB Model</td>
                <td style="padding: 5px 10px;"><b>R</b> (Red 0–255), <b>G</b> (Green 0–255), <b>B</b> (Blue 0–255).
                    The native model for screens and monitors.</td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 5px 10px; color: #3B82F6; font-weight: bold;">HSL Model</td>
                <td style="padding: 5px 10px;"><b>H</b> (Hue 0°–359°), <b>S</b> (Saturation 0–100 %),
                    <b>L</b> (Lightness 0–100 %). The most intuitive model for humans.</td>
              </tr>
              <tr>
                <td style="padding: 5px 10px; color: #F59E0B; font-weight: bold;">CMYK Model</td>
                <td style="padding: 5px 10px;"><b>C</b> (Cyan 0–100 %), <b>M</b> (Magenta 0–100 %),
                    <b>Y</b> (Yellow 0–100 %), <b>K</b> (Key/Black 0–100 %). Used in print design.</td>
              </tr>
            </table>
            <p style="margin-top: 8px;">Each slider groove renders a <b>live gradient</b> showing what colours you
               would get by adjusting only that channel, making it easy to predict changes before dragging.</p>
        """, icon="🎚️"))

        L.addWidget(self._tipCard("""
            <p>When working with brand colours, start by typing the exact <b>HEX</b> value, then switch
               to HSL sliders to fine-tune brightness or saturation without accidentally shifting the hue.</p>
        """))

    # 3 ─── Color Harmonies ────────────────────────────────────────────
    def _buildColorHarmonies(self, L):
        self._sectionHeader(L, "🎡  Color Harmonies Tab",
                            "Generate coordinated colour schemes based on proven colour theory.")

        L.addWidget(self._card("What Are Color Harmonies?", """
            <p>Color harmonies are groups of colours that look <b>pleasing together</b> because of their
               mathematical relationship on the colour wheel. Designers use them to create balanced,
               visually coherent palettes quickly.</p>
            <p>Spectrum generates six classic harmony types from whatever colour is currently active.</p>
        """, icon="🎓"))

        L.addWidget(self._card("Complementary", """
            <p><b>Formula:</b> Base colour + the colour directly opposite (180° away) on the wheel.</p>
            <p><b>Result:</b> 2 colours with <em>maximum contrast</em>. Great for call-to-action buttons,
               highlights, or any element that needs to pop against its surroundings.</p>
            <p><b>Example:</b> Blue (#0000FF) → Orange (#FF8000).</p>
            <p><b>Use when:</b> You need high visual impact and clear separation between two elements.</p>
        """, icon="🔴🔵", bg=_CARD_BG_INFO, border_accent="#6366F1"))

        L.addWidget(self._card("Analogous", """
            <p><b>Formula:</b> Base colour + the two neighbours at ±30° on the wheel.</p>
            <p><b>Result:</b> 3 colours that sit next to each other, creating a <em>smooth, cohesive</em> feel.
               There is very little contrast between them, so the palette feels calm and unified.</p>
            <p><b>Example:</b> Green (120°) → Yellow-Green (90°) + Teal (150°).</p>
            <p><b>Use when:</b> Designing backgrounds, gradients, or nature-themed interfaces.</p>
        """, icon="🟢🟡", bg=_CARD_BG_INFO, border_accent="#6366F1"))

        L.addWidget(self._card("Triadic", """
            <p><b>Formula:</b> Three colours equally spaced at 120° intervals.</p>
            <p><b>Result:</b> A vibrant, balanced palette. Even when desaturated, triadic schemes
               retain visual richness and energy.</p>
            <p><b>Example:</b> Red (0°) → Green (120°) → Blue (240°).</p>
            <p><b>Use when:</b> Creating playful or energetic designs that need variety without chaos.</p>
        """, icon="🔴🟢🔵", bg=_CARD_BG_INFO, border_accent="#6366F1"))

        L.addWidget(self._card("Split-Complementary", """
            <p><b>Formula:</b> Base colour + the two colours adjacent to its complement (±30° from 180°).</p>
            <p><b>Result:</b> 3 colours with strong contrast but less tension than a direct complement.
               This is a safer alternative that's harder to mess up.</p>
            <p><b>Example:</b> Blue (240°) → Orange-Yellow (30°) + Red-Orange (330° area).</p>
            <p><b>Use when:</b> You want contrast and variety but a more nuanced, less jarring result.</p>
        """, icon="🔵🟠", bg=_CARD_BG_INFO, border_accent="#6366F1"))

        L.addWidget(self._card("Tetradic (Rectangle)", """
            <p><b>Formula:</b> Four colours forming a rectangular shape on the wheel (two complementary pairs).</p>
            <p><b>Result:</b> The richest harmony with four distinct colours. Requires careful balancing —
               typically one colour is dominant and the other three are accents.</p>
            <p><b>Use when:</b> Building complex interfaces with many distinct sections or data categories.</p>
        """, icon="🟡🔴🟢🔵", bg=_CARD_BG_INFO, border_accent="#6366F1"))

        L.addWidget(self._card("Monochromatic", """
            <p><b>Formula:</b> A single hue with varying lightness and saturation levels.</p>
            <p><b>Result:</b> A refined, elegant palette with guaranteed harmony. Monochromatic schemes
               feel professional and are impossible to clash.</p>
            <p><b>Use when:</b> Creating minimalist designs, single-brand themes, or subtle UI layering.</p>
        """, icon="🔵", bg=_CARD_BG_INFO, border_accent="#6366F1"))

        L.addWidget(self._card("Interacting with Harmony Cards", """
            <ul>
              <li><b>Click a card body</b> — sets that harmony colour as the active colour everywhere.</li>
              <li><b>Copy button</b> — copies the HEX value to your clipboard.</li>
              <li><b>••• button</b> — opens a menu with options to copy HEX or RGB format.</li>
            </ul>
            <p>Once you select a harmony colour, all tabs update, and you can explore <em>its</em>
               harmonies, variations, and library matches — enabling deep palette exploration.</p>
        """, icon="🖱️"))

    # 4 ─── Color Variations ───────────────────────────────────────────
    def _buildColorVariations(self, L):
        self._sectionHeader(L, "📊  Color Variations Tab",
                            "Create systematic lighter, darker, muted, or intensified versions of any colour.")

        L.addWidget(self._card("Tints (Add White)", """
            <p>A <b>tint</b> is created by mixing the base colour with <b>white</b>.</p>
            <ul>
              <li>Spectrum generates <b>10 evenly spaced steps</b> from the original colour to pure white.</li>
              <li>The percentage label (e.g. "33% White") indicates how much white has been mixed in.</li>
              <li>Tints are commonly used for hover states, background fills, and pastel palettes.</li>
            </ul>
            <p><b>Example:</b> A deep navy tinted produces increasingly lighter blues, ending at white.</p>
        """, icon="⬜"))

        L.addWidget(self._card("Shades (Add Black)", """
            <p>A <b>shade</b> is created by mixing the base colour with <b>black</b>.</p>
            <ul>
              <li>10 steps from the original colour to pure black.</li>
              <li>Shades add depth and are perfect for borders, pressed button states, and dark-mode
                  accent colours.</li>
              <li>The percentage label shows how much black has been mixed in.</li>
            </ul>
            <p><b>Example:</b> A bright red shaded produces deep maroons and eventually black.</p>
        """, icon="⬛"))

        L.addWidget(self._card("Tones (Add Grey)", """
            <p>A <b>tone</b> is created by mixing the base colour with <b>neutral grey</b> (50 % black, 50 % white).</p>
            <ul>
              <li>10 steps that gradually desaturate the colour towards a middle grey.</li>
              <li>Tones reduce vibrancy without making the colour lighter or darker — ideal for creating
                  muted, sophisticated palettes.</li>
              <li>Think of toned-down colours as what you see in natural light versus studio lighting.</li>
            </ul>
        """, icon="🔘"))

        L.addWidget(self._card("Saturation Range", """
            <p>The <b>saturation range</b> varies the <em>intensity</em> of the colour from completely
               grey (0 % saturation) to maximum vividness (100 % saturation) while keeping hue and
               lightness constant.</p>
            <ul>
              <li>The label shows the saturation percentage for each step (e.g. "Sat: 40%").</li>
              <li>This row is particularly useful for finding the right "energy level" for a colour — too
                  vivid can look garish, too muted can look dull.</li>
            </ul>
        """, icon="📈"))

        L.addWidget(self._card("Interacting with Variation Cards", """
            <ul>
              <li>Each variation card is <b>clickable</b> — click to promote it to the active colour.</li>
              <li>The row scrolls horizontally if the cards overflow the visible area.</li>
              <li>Use the <b>Copy</b> and <b>•••</b> buttons to grab values.</li>
            </ul>
        """, icon="🖱️"))

        L.addWidget(self._tipCard("""
            <p>When designing a button, pick one base brand colour, then use <b>tints</b> for hover,
               <b>shades</b> for active/pressed, and a <b>tone</b> for the disabled state.</p>
        """))

    # 5 ─── Color Libraries ────────────────────────────────────────────
    def _buildColorLibraries(self, L):
        self._sectionHeader(L, "📚  Color Libraries Tab",
                            "Bridge your digital colours with real-world print and industrial standards.")

        L.addWidget(self._card("Nearest Real-World Equivalents", """
            <p>At the top of this tab, Spectrum automatically finds the <b>closest match</b> for your
               active colour in three standard systems:</p>
            <table style="border-collapse: collapse; width: 100%; margin-top: 6px;">
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 5px 10px; font-weight: bold; color: #EC4899; width: 130px;">Pantone PMS</td>
                <td style="padding: 5px 10px;">The global standard for print colour communication.
                    If you send a design to a print shop, specifying a Pantone code guarantees
                    consistent colour reproduction worldwide.</td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 5px 10px; font-weight: bold; color: #F59E0B;">RAL Classic</td>
                <td style="padding: 5px 10px;">A European industrial colour standard (213 colours)
                    used for paints, coatings, powder coating, and plastics. Common in architecture,
                    automotive, and manufacturing.</td>
              </tr>
              <tr>
                <td style="padding: 5px 10px; font-weight: bold; color: #3B82F6;">CSS Named</td>
                <td style="padding: 5px 10px;">The 140+ named colours recognised in CSS/HTML
                    (e.g. <code>tomato</code>, <code>cornflowerblue</code>). Useful for quick web
                    prototyping without remembering HEX values.</td>
              </tr>
            </table>
            <p style="margin-top: 8px;">Each match card displays the <b>colour code</b>, <b>description</b>, and a
               <b>distance score</b>. A distance of 0 means an exact match; higher values mean the
               standard colour is an approximation.</p>
        """, icon="🎯"))

        L.addWidget(self._card("Library Explorer Tabs", """
            <p>Below the nearest-match section, three sub-tabs let you browse and search each library:</p>
            <ul>
              <li><b>Pantone PMS</b> — Search by Pantone code (e.g. "185 C") or colour description
                  (e.g. "Classic Blue").</li>
              <li><b>RAL Classic</b> — Search by RAL code (e.g. "RAL 3000") or colour name
                  (e.g. "Flame red").</li>
              <li><b>CSS Named</b> — Search by CSS colour name (e.g. "coral", "slate").</li>
            </ul>
            <p>Results are displayed in a <b>grid of colour cards</b> (up to 100 results at a time for
               smooth performance). Click any card to make it the active colour.</p>
        """, icon="🔎"))

        L.addWidget(self._warningCard("""
            <p>Pantone and RAL colours shown here are <b>digital approximations</b>. Screen calibration,
               ambient lighting, and manufacturing variables mean the printed or coated result may differ.
               Always consult a physical swatch book for critical colour decisions.</p>
        """))

    # 6 ─── Contrast Checker ───────────────────────────────────────────
    def _buildContrastChecker(self, L):
        self._sectionHeader(L, "👁️  Contrast Checker Tab",
                            "Verify that your text and background colour combinations meet accessibility standards.")

        L.addWidget(self._card("Why Contrast Matters", """
            <p>Low contrast between text and its background makes content hard to read, especially for
               people with visual impairments, colour blindness, or anyone using a screen in bright sunlight.</p>
            <p>The <b>Web Content Accessibility Guidelines (WCAG) 2.1</b> define minimum contrast ratios
               to ensure readability:</p>
            <table style="border-collapse: collapse; width: 100%; margin-top: 6px;">
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 5px 10px; font-weight: bold; width: 180px;">WCAG AA Normal Text</td>
                <td style="padding: 5px 10px;">Ratio ≥ <b>4.5 : 1</b></td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 5px 10px; font-weight: bold;">WCAG AA Large Text</td>
                <td style="padding: 5px 10px;">Ratio ≥ <b>3.0 : 1</b> (text ≥ 18pt or bold ≥ 14pt)</td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 5px 10px; font-weight: bold;">WCAG AAA Normal Text</td>
                <td style="padding: 5px 10px;">Ratio ≥ <b>7.0 : 1</b></td>
              </tr>
              <tr>
                <td style="padding: 5px 10px; font-weight: bold;">WCAG AAA Large Text</td>
                <td style="padding: 5px 10px;">Ratio ≥ <b>4.5 : 1</b></td>
              </tr>
            </table>
        """, icon="📏"))

        L.addWidget(self._card("How to Use the Checker", """
            <ol>
              <li>Set the <b>Text (Foreground) Color</b> — type a HEX value or click <b>Use Active</b>
                  to pull in the current active colour.</li>
              <li>Set the <b>Background Color</b> — same methods apply.</li>
              <li>Read the <b>Contrast Ratio</b> displayed as a large number (e.g. 4.50).</li>
              <li>Check the <b>compliance badges</b> — green "PASS" or red "FAIL" for each WCAG level.</li>
              <li>Use the <b>⇄ Swap Colors</b> button to reverse foreground and background instantly.</li>
            </ol>
        """, icon="🔧"))

        L.addWidget(self._card("Live Preview", """
            <p>The <b>preview panel</b> on the right renders a sample text block ("Aa" heading plus a
               paragraph) using your chosen foreground and background colours. This gives you an
               immediate visual impression of readability at both headline and body-text sizes.</p>
            <p>If the text is hard to read in the preview, the contrast ratio is almost certainly
               too low for real-world use.</p>
        """, icon="👀"))

        L.addWidget(self._tipCard("""
            <p>Aim for <b>WCAG AA</b> as a minimum and <b>AAA</b> when possible. For body text,
               a ratio above <b>7:1</b> provides the best reading experience for all users.</p>
        """))

    # 7 ─── Palette & Export ───────────────────────────────────────────
    def _buildPaletteExport(self, L):
        self._sectionHeader(L, "🎭  Palette Sidebar & Export",
                            "Save, organise, and export your curated colour palette.")

        L.addWidget(self._card("Saving Colors", """
            <ul>
              <li>Click <b>+ Add Active</b> at any time to save the current active colour.</li>
              <li>The app auto-generates a name based on the closest Pantone or CSS colour match.
                  If no close match exists, it names the swatch by its HEX value.</li>
              <li><b>Duplicate prevention:</b> If the exact same RGB value is already in your palette,
                  the app silently ignores the add to keep the palette clean.</li>
            </ul>
        """, icon="➕"))

        L.addWidget(self._card("Managing Your Palette", """
            <ul>
              <li><b>Double-click</b> a saved swatch to make it the active colour across all tabs.</li>
              <li><b>Drag and drop</b> list items to reorder your palette. The export respects the
                  visual order you set.</li>
              <li><b>Clear</b> — removes every saved colour. A confirmation dialog appears first to
                  prevent accidental data loss.</li>
            </ul>
            <p>Each saved item displays a small colour swatch icon, the auto-generated name, and
               the HEX value on a second line.</p>
        """, icon="📋"))

        L.addWidget(self._card("Export Formats Explained", """
            <table style="border-collapse: collapse; width: 100%; margin-top: 4px;">
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 6px 10px; font-weight: bold; color: #3B82F6; width: 145px;">CSS Custom Props</td>
                <td style="padding: 6px 10px;">Generates <code>:root { --color-name: #HEX; }</code> declarations.
                    Paste into your stylesheet and reference via <code>var(--color-name)</code>.</td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 6px 10px; font-weight: bold; color: #EC4899;">SASS/SCSS</td>
                <td style="padding: 6px 10px;">Generates <code>$color-name: #HEX;</code> variables.
                    Use directly in your SCSS files.</td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 6px 10px; font-weight: bold; color: #06B6D4;">Tailwind CSS</td>
                <td style="padding: 6px 10px;">Generates a JSON object to merge into the
                    <code>colors</code> section of <code>tailwind.config.js</code>.</td>
              </tr>
              <tr style="border-bottom: 1px solid #2F3338;">
                <td style="padding: 6px 10px; font-weight: bold; color: #F59E0B;">JSON Dataset</td>
                <td style="padding: 6px 10px;">A structured array of objects with <code>name</code>,
                    <code>hex</code>, and <code>rgb</code> fields. Ideal for APIs, design tokens, or
                    programmatic colour management.</td>
              </tr>
              <tr>
                <td style="padding: 6px 10px; font-weight: bold; color: #10B981;">SVG Swatches</td>
                <td style="padding: 6px 10px;">An SVG document with coloured rectangles and labels.
                    Open in any browser or design tool (Figma, Illustrator, Inkscape) to reference your palette.</td>
              </tr>
            </table>
        """, icon="📤"))

        L.addWidget(self._card("Export Dialog", """
            <p>After clicking <b>Generate Export</b>, a modal dialog opens with:</p>
            <ul>
              <li>A read-only text area containing the generated code.</li>
              <li>A <b>Copy to Clipboard</b> button that copies everything — the button turns green
                  and shows "Copied!" as confirmation.</li>
              <li>A <b>Close</b> button to dismiss the dialog.</li>
            </ul>
        """, icon="📄"))

    # 8 ─── Color Theory 101 ───────────────────────────────────────────
    def _buildColorTheory(self, L):
        self._sectionHeader(L, "🧪  Color Theory 101",
                            "A beginner-friendly primer on the science and art of colour.")

        L.addWidget(self._card("What Is Color?", """
            <p>Colour is how our eyes interpret different wavelengths of <b>visible light</b>
               (approximately 380–700 nanometres). When light hits an object, some wavelengths are
               absorbed and others are reflected — the reflected wavelengths are what we perceive
               as the object's colour.</p>
            <p>On screens, colour is produced by mixing <b>light</b> (additive colour). In print,
               colour is produced by mixing <b>inks</b> or <b>pigments</b> (subtractive colour).
               This fundamental difference is why a colour can look different on screen versus on paper.</p>
        """, icon="🌊"))

        L.addWidget(self._card("The Color Wheel", """
            <p>The <b>colour wheel</b> arranges hues in a circle, making it easy to visualise
               relationships between colours. Sir Isaac Newton created the first colour wheel in 1666.</p>
            <ul>
              <li><b>Primary colours (RGB):</b> Red, Green, Blue — the building blocks of screen colour.
                  These cannot be created by mixing other lights.</li>
              <li><b>Primary colours (RYB):</b> Red, Yellow, Blue — the traditional artist's primaries.
                  These are used in paint mixing and traditional colour theory.</li>
              <li><b>Secondary colours:</b> Created by mixing two primaries (e.g. Red + Blue = Magenta on screen,
                  or Red + Yellow = Orange in paint).</li>
              <li><b>Tertiary colours:</b> Created by mixing a primary with an adjacent secondary (e.g.
                  Yellow-Green, Blue-Violet).</li>
            </ul>
        """, icon="🎡"))

        L.addWidget(self._card("Hue, Saturation & Lightness", """
            <p>Three properties define any colour:</p>
            <ul>
              <li><b>Hue</b> — The "name" of the colour (red, blue, green, etc.). Measured as an angle
                  on the colour wheel (0°–360°).</li>
              <li><b>Saturation</b> — How vivid or muted the colour is. 100 % is fully vivid;
                  0 % is completely grey.</li>
              <li><b>Lightness</b> — How light or dark the colour is. 0 % is black; 100 % is white;
                  50 % is the "pure" colour.</li>
            </ul>
            <p>Understanding these three dimensions is the key to manipulating colours confidently. The
               HSL model maps directly to these concepts, which is why many designers prefer it over RGB.</p>
        """, icon="🎨"))

        L.addWidget(self._card("Warm vs. Cool Colors", """
            <p>Colours carry emotional and psychological weight:</p>
            <ul>
              <li><b>Warm colours</b> (reds, oranges, yellows) — feel energetic, inviting, urgent. They
                  appear to advance towards the viewer. Use for call-to-action elements, warnings, and
                  food-related designs.</li>
              <li><b>Cool colours</b> (blues, greens, purples) — feel calm, professional, trustworthy. They
                  appear to recede. Use for corporate branding, healthcare, technology, and relaxing
                  environments.</li>
            </ul>
            <p>Most effective designs use a <b>dominant temperature</b> with small accents from the
               opposite temperature for contrast and visual interest.</p>
        """, icon="🌡️"))

        L.addWidget(self._card("Tints, Shades & Tones Explained", """
            <p>These are the three ways to create variations of a base colour:</p>
            <ul>
              <li><b>Tint</b> = Base colour + White → Makes the colour lighter and more pastel.</li>
              <li><b>Shade</b> = Base colour + Black → Makes the colour darker and more dramatic.</li>
              <li><b>Tone</b> = Base colour + Grey → Makes the colour more muted and natural.</li>
            </ul>
            <p>A single hue can generate dozens of usable colours through tinting, shading, and toning —
               this is the basis of the <b>Variations</b> tab.</p>
        """, icon="🖌️"))

    # 9 ─── Color Models ──────────────────────────────────────────────
    def _buildColorModels(self, L):
        self._sectionHeader(L, "📐  Understanding Color Models",
                            "Learn the difference between RGB, HSL, HSV, CMYK, and HEX so you always pick the right one.")

        L.addWidget(self._card("RGB (Red, Green, Blue)", """
            <p><b>Type:</b> Additive colour model.</p>
            <p><b>Used by:</b> Monitors, TVs, phone screens, cameras, digital media.</p>
            <p><b>How it works:</b> Three channels of coloured light are combined. Each channel ranges
               from 0 (off) to 255 (maximum brightness).</p>
            <ul>
              <li><code>rgb(255, 0, 0)</code> = pure red</li>
              <li><code>rgb(0, 255, 0)</code> = pure green</li>
              <li><code>rgb(0, 0, 255)</code> = pure blue</li>
              <li><code>rgb(255, 255, 255)</code> = white (all lights on full)</li>
              <li><code>rgb(0, 0, 0)</code> = black (all lights off)</li>
            </ul>
            <p><b>When to use:</b> Any time you're designing for screens or need to pass colours to
               CSS, JavaScript, or game engines.</p>
        """, icon="💡"))

        L.addWidget(self._card("HEX (Hexadecimal Notation)", """
            <p><b>Type:</b> Compact text encoding of RGB values.</p>
            <p><b>Format:</b> <code>#RRGGBB</code> where each pair is a hexadecimal value (00–FF).</p>
            <ul>
              <li><code>#FF0000</code> = rgb(255, 0, 0) = pure red</li>
              <li><code>#00FF00</code> = rgb(0, 255, 0) = pure green</li>
              <li><code>#808080</code> = rgb(128, 128, 128) = medium grey</li>
            </ul>
            <p><b>Shorthand:</b> <code>#F00</code> expands to <code>#FF0000</code>. Each character is
               doubled: R→RR, G→GG, B→BB.</p>
            <p><b>When to use:</b> CSS stylesheets, design handoffs, and anywhere a short text colour
               code is needed. It's the most universal colour format on the web.</p>
        """, icon="#️⃣"))

        L.addWidget(self._card("HSL (Hue, Saturation, Lightness)", """
            <p><b>Type:</b> Perceptual / human-friendly cylindrical model.</p>
            <p><b>How it works:</b></p>
            <ul>
              <li><b>Hue (H):</b> 0°–360° around the colour wheel.</li>
              <li><b>Saturation (S):</b> 0 % (grey) to 100 % (fully vivid).</li>
              <li><b>Lightness (L):</b> 0 % (black) → 50 % (pure colour) → 100 % (white).</li>
            </ul>
            <p><b>Advantage:</b> It's intuitive. Want a darker version? Lower L. Want a pastel? Raise L
               and lower S. This is hard to do in RGB without affecting the hue.</p>
            <p><b>When to use:</b> Creating tints, shades, hover states, and systematic colour scales.
               Spectrum's colour wheel is built on the HSL model.</p>
        """, icon="🌈"))

        L.addWidget(self._card("HSV / HSB (Hue, Saturation, Value/Brightness)", """
            <p><b>Type:</b> Perceptual cylindrical model — similar to HSL but defines brightness differently.</p>
            <p><b>How it differs from HSL:</b></p>
            <ul>
              <li>In HSV, <b>Value = 100 %</b> gives the <em>pure colour</em>, while in HSL
                  <b>Lightness = 50 %</b> gives the pure colour.</li>
              <li>HSV's "Saturation" describes how much white is mixed in; HSL's "Saturation" describes
                  how grey the colour is relative to its lightness.</li>
            </ul>
            <p><b>Used by:</b> Photoshop, colour pickers in many design tools, and digital painting apps.</p>
        """, icon="🎨"))

        L.addWidget(self._card("CMYK (Cyan, Magenta, Yellow, Key/Black)", """
            <p><b>Type:</b> Subtractive colour model.</p>
            <p><b>Used by:</b> Commercial printing (offset, digital, large-format), packaging, publishing.</p>
            <p><b>How it works:</b> Inks absorb (subtract) light wavelengths from white paper. Four
               ink channels are layered:</p>
            <ul>
              <li><b>C (Cyan):</b> Absorbs red light.</li>
              <li><b>M (Magenta):</b> Absorbs green light.</li>
              <li><b>Y (Yellow):</b> Absorbs blue light.</li>
              <li><b>K (Key/Black):</b> Added for deeper blacks and to save coloured ink.</li>
            </ul>
            <p><b>Conversion note:</b> CMYK has a smaller <em>gamut</em> (range of reproducible colours)
               than RGB. Some bright screen colours cannot be exactly reproduced in print. The CMYK sliders
               in Spectrum give you a close digital preview, but always proof with a printer for critical work.</p>
        """, icon="🖨️"))

        L.addWidget(self._noteCard("""
            <p>Spectrum converts between all these models in real time. When you adjust an RGB slider, the
               HSL and CMYK sliders update instantly (and vice versa). This makes it easy to work in
               whichever model suits your current task.</p>
        """))

    # 10 ── Tips & Shortcuts ──────────────────────────────────────────
    def _buildTipsShortcuts(self, L):
        self._sectionHeader(L, "💡  Tips & Shortcuts",
                            "Power-user techniques to speed up your workflow.")

        L.addWidget(self._card("Workflow Tips", """
            <ul>
              <li><b>Start with the picker</b> when you have a specific colour in mind or need an exact
                  HEX value (e.g. matching a brand guideline).</li>
              <li><b>Start with harmonies</b> when you have one colour and need a matching palette
                  quickly — especially for presentations or mood boards.</li>
              <li><b>Start with variations</b> when you already have a brand colour and need a range of
                  lighter and darker versions for UI layering (backgrounds, borders, hover states).</li>
              <li><b>Start with libraries</b> when you must match an industry standard (Pantone for print,
                  RAL for coatings) or want to find a named CSS colour close to your idea.</li>
              <li><b>Always finish with the contrast checker</b> before shipping any text-on-background
                  combination in your UI. Accessibility isn't optional — it's the law in many countries.</li>
            </ul>
        """, icon="🏎️"))

        L.addWidget(self._card("Eyedropper Power Tips", """
            <ul>
              <li><b>Prepare your screen</b> before clicking Eyedropper. Open the website, image, or
                  app you want to sample from — the overlay captures what's on screen at that moment.</li>
              <li>The <b>magnifying loupe</b> zooms 9× so you can target individual pixels in an image.</li>
              <li>Use the <b>HEX readout</b> in the loupe to verify the pixel colour before clicking.</li>
              <li>If you accidentally pick the wrong pixel, just use the eyedropper again — it's instant.</li>
            </ul>
        """, icon="🔍"))

        L.addWidget(self._card("Palette Building Strategy", """
            <ol>
              <li><b>Pick a primary colour</b> — this is your brand anchor.</li>
              <li>Go to <b>Harmonies</b> and pick 1–2 complementary or analogous accent colours.</li>
              <li>For each accent, go to <b>Variations</b> and pick a light tint and dark shade.</li>
              <li>Add all of these to your palette using <b>+ Add Active</b>.</li>
              <li>Use the <b>Contrast Checker</b> to verify text colours against each background.</li>
              <li>Reorder the palette by <b>dragging</b> to group related colours together.</li>
              <li><b>Export</b> in your preferred format.</li>
            </ol>
            <p>This systematic approach gives you a complete, balanced, accessible palette in minutes.</p>
        """, icon="📝"))

        L.addWidget(self._card("HEX Input Shortcuts", """
            <ul>
              <li>You <b>don't need the <code>#</code></b> — typing <code>FF6600</code> works;
                  the app auto-prepends the hash symbol.</li>
              <li><b>3-char shorthand</b> works: typing <code>F60</code> is equivalent to
                  <code>FF6600</code>.</li>
              <li>The input validates in real time — the colour only changes when the value is valid.</li>
            </ul>
        """, icon="⌨️"))

        L.addWidget(self._card("Color Card Interactions", """
            <ul>
              <li><b>Left-click the card body</b> — makes it the active colour everywhere.</li>
              <li><b>"Copy" button</b> — copies the HEX code to clipboard. Turns green with "Copied!"
                  for 1 second as confirmation, then resets.</li>
              <li><b>"•••" button</b> — opens a context menu offering <b>Copy HEX</b> or <b>Copy RGB</b>
                  format (<code>rgb(R, G, B)</code>).</li>
            </ul>
        """, icon="🃏"))

    # 11 ── Glossary ───────────────────────────────────────────────────
    def _buildGlossary(self, L):
        self._sectionHeader(L, "📖  Glossary of Color Terms",
                            "A reference dictionary of terms used throughout Spectrum and colour design.")

        terms = [
            ("Active Color", "The single currently selected colour that flows through all tabs. Changed by the picker, clicking cards, or double-clicking palette items."),
            ("Additive Color", "Colour model where light is added together (RGB). Used by screens. Mixing all primaries at full intensity produces white."),
            ("Analogous", "A colour harmony using colours adjacent to each other on the wheel (typically ±30°)."),
            ("Brightness", "A general term for how light or dark a colour appears. More precisely defined as Lightness (HSL) or Value (HSV)."),
            ("Chroma", "The purity or vividness of a colour independent of lightness. Similar to saturation but technically measured differently."),
            ("CMYK", "Cyan, Magenta, Yellow, Key (Black). The subtractive colour model used in printing."),
            ("Color Gamut", "The range of colours a device or model can reproduce. CMYK's gamut is smaller than RGB's."),
            ("Color Harmony", "A set of colours that are aesthetically pleasing together, derived from geometric relationships on the colour wheel."),
            ("Complementary", "Two colours opposite each other on the colour wheel (180° apart). Maximum contrast."),
            ("Contrast Ratio", "The ratio of relative luminance between the lighter and darker colour in a pair. Used in WCAG accessibility standards."),
            ("CSS Named Colors", "The set of 140+ colour keywords recognised in CSS (e.g. <code>tomato</code>, <code>steelblue</code>)."),
            ("Euclidean Distance", "A mathematical measure of how 'far apart' two colours are in RGB space. Used to find nearest library matches."),
            ("HEX", "A six-character hexadecimal string representing an RGB colour (e.g. <code>#FF6600</code>)."),
            ("HSL", "Hue, Saturation, Lightness. A cylindrical colour model designed to be intuitive for humans."),
            ("HSV / HSB", "Hue, Saturation, Value (or Brightness). Similar to HSL but brightness works differently."),
            ("Hue", "The dominant wavelength of a colour, measured as a 0°–360° angle on the colour wheel."),
            ("Lightness", "How much white or black is mixed with a pure hue. 0% = black, 50% = pure colour, 100% = white."),
            ("Luminance", "The perceived brightness of a colour, weighted to human vision (green contributes most). Used in contrast calculations."),
            ("Monochromatic", "A colour scheme using only one hue with varying saturation and lightness levels."),
            ("Palette", "A curated set of colours saved for a project or design system."),
            ("Pantone (PMS)", "Pantone Matching System — a proprietary, globally standardised colour communication system for print."),
            ("RAL Classic", "A European industrial colour standard with 213 defined colours for paints, coatings, and plastics."),
            ("RGB", "Red, Green, Blue. The additive colour model used by screens, with each channel ranging 0–255."),
            ("Saturation", "The vividness or intensity of a colour. 0% = grey, 100% = fully vivid."),
            ("Shade", "A colour mixed with black, making it darker."),
            ("Split-Complementary", "A harmony using the base colour plus two colours adjacent to its complement."),
            ("Subtractive Color", "Colour model where pigments/inks absorb light (CMYK). Mixing all primaries produces dark brown/black."),
            ("Swatch", "A small sample block displaying a colour for reference."),
            ("Tetradic", "A four-colour harmony forming a rectangle on the colour wheel (two complementary pairs)."),
            ("Tint", "A colour mixed with white, making it lighter and more pastel."),
            ("Tone", "A colour mixed with grey, making it softer and more muted."),
            ("Triadic", "A three-colour harmony with colours equally spaced at 120° intervals."),
            ("Value", "In HSV, the brightness component. 0% = black, 100% = the purest form of the hue."),
            ("WCAG", "Web Content Accessibility Guidelines — international standards defining minimum contrast ratios for accessible web content."),
        ]

        # Build terms in a single visually structured card
        rows = []
        for term, definition in terms:
            rows.append(
                f'<tr style="border-bottom: 1px solid #2F3338;">'
                f'<td style="padding: 7px 10px; color: #A78BFA; font-weight: bold; '
                f'vertical-align: top; white-space: nowrap; width: 170px;">{term}</td>'
                f'<td style="padding: 7px 10px;">{definition}</td></tr>'
            )
        table_html = '<table style="border-collapse: collapse; width: 100%;">' + "".join(rows) + "</table>"

        L.addWidget(self._card("", table_html))

    # 12 ── FAQ ────────────────────────────────────────────────────────
    def _buildFAQ(self, L):
        self._sectionHeader(L, "❓  Frequently Asked Questions",
                            "Quick answers to common questions about Spectrum.")

        faqs = [
            ("Why does my colour look different when printed?",
             """<p>Screens use the <b>RGB</b> (additive) model, while printers use <b>CMYK</b> (subtractive).
                The CMYK gamut is smaller, so some vivid screen colours can't be exactly reproduced.
                Additionally, paper type, ink quality, and printer calibration all affect the final output.</p>
                <p><b>Solution:</b> Use the CMYK sliders in the Color Picker to preview approximate print
                values, and always request a physical proof from your printer for critical work.</p>"""),

            ("Why does the Pantone / RAL match show a distance greater than 0?",
             """<p>Pantone and RAL are finite, standardised colour sets — they don't cover every possible colour.
                Spectrum finds the <b>nearest match</b> using Euclidean distance in RGB space. A distance of
                0 means an exact match; higher numbers mean the standard colour is an approximation.</p>
                <p>Distances below 10 are very close visually. Above 30, the match may be noticeably
                different.</p>"""),

            ("Can I use the eyedropper to pick colours from other monitors?",
             """<p>Currently, the eyedropper captures the <b>primary display</b> only. If you need to sample a
                colour from a secondary monitor, move the target window to your primary display first, then
                use the eyedropper.</p>"""),

            ("Why is my palette limited to unique colours?",
             """<p>Spectrum prevents duplicate RGB values in the palette to keep it clean and meaningful.
                If you try to add a colour that's already saved (exact same R, G, B values), the action is
                silently ignored.</p>
                <p>If you need two entries with the same colour (e.g. for different naming), adjust one
                channel by ±1 to create a visually identical but technically unique entry.</p>"""),

            ("What does 'Large Text' mean in WCAG?",
             """<p>WCAG defines <b>large text</b> as:</p>
                <ul>
                  <li>Regular weight text at <b>18pt or larger</b> (approximately 24px).</li>
                  <li><b>Bold</b> text at <b>14pt or larger</b> (approximately 18.66px).</li>
                </ul>
                <p>Large text has relaxed contrast requirements because bigger characters are inherently
                easier to read.</p>"""),

            ("Why can't I type in the HEX field while sliders are animating?",
             """<p>The app uses a synchronisation guard (<code>is_updating</code>) to prevent infinite
                feedback loops when controls update each other. If you type in the HEX field while a slider
                animation is still settling, the input may be briefly delayed.</p>
                <p><b>Solution:</b> Wait for slider movement to stop, then type. Alternatively, click into
                the HEX field and type quickly — the app only processes valid 6-character values.</p>"""),

            ("How is the contrast ratio calculated?",
             """<p>Spectrum uses the <b>WCAG 2.1 relative luminance</b> formula:</p>
                <ol>
                  <li>Linearise each sRGB channel: if <code>C ≤ 0.04045</code>, use <code>C/12.92</code>;
                      otherwise use <code>((C+0.055)/1.055)^2.4</code>.</li>
                  <li>Calculate luminance: <code>L = 0.2126×R + 0.7152×G + 0.0722×B</code>.</li>
                  <li>Contrast ratio = <code>(L1 + 0.05) / (L2 + 0.05)</code> where L1 &gt; L2.</li>
                </ol>
                <p>The result ranges from <b>1:1</b> (identical colours) to <b>21:1</b> (black on white).</p>"""),

            ("Can I save my palette for later?",
             """<p>Currently, palettes live in memory for the duration of the session. To persist a palette:</p>
                <ul>
                  <li>Use the <b>Export</b> feature to generate CSS, SCSS, JSON, or SVG code.</li>
                  <li>Save the exported text to a file in your project.</li>
                  <li>For JSON exports, you can later re-import the colour values manually.</li>
                </ul>"""),

            ("What is the difference between HSL Saturation and HSV Saturation?",
             """<p>They share the same name but measure different things:</p>
                <ul>
                  <li><b>HSL Saturation</b> — How grey the colour is relative to its lightness. At L=50%,
                      S=100% gives the purest colour. At L=0% or L=100%, saturation has no effect.</li>
                  <li><b>HSV Saturation</b> — How much white is mixed into the colour. At V=100%, S=100%
                      gives the purest colour. At S=0%, you get white (regardless of hue).</li>
                </ul>
                <p>Spectrum's picker and sliders use <b>HSL</b> because it's more intuitive: lightness
                creates a natural dark→colour→light progression.</p>"""),

            ("How many colours are in each library?",
             """<p>The built-in libraries contain:</p>
                <ul>
                  <li><b>Pantone PMS:</b> ~50 curated popular colours (Classic, Trending, and staple shades).</li>
                  <li><b>RAL Classic:</b> All 213 standard RAL colours.</li>
                  <li><b>CSS Named:</b> All 140+ CSS colour keywords defined in the CSS specification.</li>
                </ul>
                <p>The search field filters by name or code. Results are capped at 100 cards for rendering
                performance.</p>"""),
        ]

        for question, answer in faqs:
            L.addWidget(self._card(question, answer, icon="❔", bg=_CARD_BG_INFO, border_accent="#6366F1"))
