from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QListWidget, QListWidgetItem, 
                               QComboBox, QDialog, QTextEdit, QApplication, QMessageBox)
from PySide6.QtGui import QColor, QIcon, QPixmap

from core.color_utils import rgb_to_hex
from core.exporter import (export_to_css, export_to_scss, export_to_tailwind, 
                           export_to_json, export_to_svg)

class PaletteSidebar(QWidget):
    """
    Persistent sidebar showing saved colors, offering copy all, clear, 
    re-ordering, and format exporting (CSS, SCSS, Tailwind, SVG, JSON).
    """
    colorSelected = Signal(tuple)  # Emits RGB tuple when a color item is double-clicked or activated

    def __init__(self, parent=None):
        super().__init__(parent)
        self.palette_colors = []  # List of dicts: [{'rgb': (r,g,b), 'name': 'Color Name'}]
        self.initUi()

    def initUi(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(10)

        # Title / Header
        header_layout = QHBoxLayout()
        title = QLabel("Active Palette", self)
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: white;")
        header_layout.addWidget(title)

        self.clear_btn = QPushButton("Clear", self)
        self.clear_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                color: #9CA3AF;
                font-size: 11px;
            }
            QPushButton:hover {
                color: #EF4444;
            }
        """)
        self.clear_btn.clicked.connect(self.clearPalette)
        header_layout.addWidget(self.clear_btn)
        
        layout.addLayout(header_layout)

        # Saved colors list
        self.color_list = QListWidget(self)
        self.color_list.setDragDropMode(QListWidget.InternalMove)  # Support dragging to reorder!
        self.color_list.setStyleSheet("""
            QListWidget {
                background-color: #16191B;
                border: 1px solid #2F3338;
                border-radius: 6px;
            }
            QListWidget::item {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 4px;
                margin: 4px 4px;
                padding: 6px;
            }
            QListWidget::item:hover {
                border-color: #5850EC;
                background-color: #202327;
            }
        """)
        self.color_list.itemDoubleClicked.connect(self.onItemDoubleClicked)
        layout.addWidget(self.color_list)

        # Action Buttons
        btn_layout = QHBoxLayout()
        self.add_btn = QPushButton("+ Add Active", self)
        self.add_btn.setObjectName("addActiveBtn")
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #5850EC;
                border: 1px solid #5850EC;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #6875F5;
            }
        """)
        btn_layout.addWidget(self.add_btn)

        layout.addLayout(btn_layout)

        # Export Controls panel
        export_frame = QWidget(self)
        export_frame.setStyleSheet("""
            QWidget {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 6px;
            }
        """)
        export_layout = QVBoxLayout(export_frame)
        export_layout.setContentsMargins(8, 8, 8, 8)
        export_layout.setSpacing(8)

        export_title = QLabel("Export Options", export_frame)
        export_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #9CA3AF; border: none;")
        export_layout.addWidget(export_title)

        self.export_combo = QComboBox(export_frame)
        self.export_combo.addItems(["CSS Custom Props", "SASS/SCSS Variables", "Tailwind CSS Code", "JSON Dataset", "SVG Swatches"])
        export_layout.addWidget(self.export_combo)

        self.export_btn = QPushButton("Generate Export", export_frame)
        self.export_btn.clicked.connect(self.triggerExport)
        export_layout.addWidget(self.export_btn)

        layout.addWidget(export_frame)

    def addColor(self, rgb, name="Color"):
        # Prevent duplicates in the active list
        if any(item['rgb'] == rgb for item in self.palette_colors):
            return

        self.palette_colors.append({'rgb': rgb, 'name': name})
        self.refreshListWidget()

    def removeColor(self, index):
        if 0 <= index < len(self.palette_colors):
            self.palette_colors.pop(index)
            self.refreshListWidget()

    def clearPalette(self):
        if not self.palette_colors:
            return
        reply = QMessageBox.question(
            self, 'Clear Palette', 'Are you sure you want to clear all saved colors?',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.palette_colors.clear()
            self.refreshListWidget()

    def refreshListWidget(self):
        # We also need to read the order back if items were dragged
        # Let's rebuild the visual list
        self.color_list.clear()
        
        for idx, item in enumerate(self.palette_colors):
            r, g, b = item['rgb']
            hex_val = rgb_to_hex(r, g, b)
            
            list_item = QListWidgetItem()
            # Set size hint
            list_item.setSizeHint(QSize(60, 42))
            list_item.setData(Qt.UserRole, item['rgb'])  # store rgb tuple
            
            # Swatch thumbnail icon
            pixmap = QPixmap(24, 24)
            pixmap.fill(QColor(r, g, b))
            list_item.setIcon(QIcon(pixmap))
            list_item.setText(f"{item['name']}\n{hex_val}")
            
            self.color_list.addItem(list_item)

    def onItemDoubleClicked(self, item):
        rgb = item.data(Qt.UserRole)
        if rgb:
            self.colorSelected.emit(rgb)

    def triggerExport(self):
        # Sync palette colors with the list ordering in case they dragged to reorder
        sync_colors = []
        for i in range(self.color_list.count()):
            list_item = self.color_list.item(i)
            rgb = list_item.data(Qt.UserRole)
            # Find the original item
            orig = next((x for x in self.palette_colors if x['rgb'] == rgb), None)
            if orig:
                sync_colors.append(orig)
            else:
                sync_colors.append({'rgb': rgb, 'name': f'Color {i+1}'})
        self.palette_colors = sync_colors

        if not self.palette_colors:
            QMessageBox.information(self, "Export Palette", "Add some colors to the palette first!")
            return

        fmt = self.export_combo.currentText()
        if fmt == "CSS Custom Props":
            data = export_to_css(self.palette_colors)
        elif fmt == "SASS/SCSS Variables":
            data = export_to_scss(self.palette_colors)
        elif fmt == "Tailwind CSS Code":
            data = export_to_tailwind(self.palette_colors)
        elif fmt == "JSON Dataset":
            data = export_to_json(self.palette_colors)
        else:  # SVG Swatches
            data = export_to_svg(self.palette_colors)

        # Open Dialog with textbox to copy code
        dialog = ExportDialog(fmt, data, self)
        dialog.exec()
        
from PySide6.QtCore import QSize

class ExportDialog(QDialog):
    def __init__(self, title, content, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Export - {title}")
        self.setMinimumSize(450, 350)
        self.setStyleSheet("""
            QDialog {
                background-color: #121416;
            }
            QTextEdit {
                background-color: #1A1D20;
                border: 1px solid #2F3338;
                border-radius: 6px;
                color: #FFFFFF;
                font-family: monospace;
                font-size: 12px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        desc = QLabel(f"Copy the exported {title} code snippet below:")
        desc.setStyleSheet("color: #9CA3AF; font-size: 12px;")
        layout.addWidget(desc)

        self.text_edit = QTextEdit(self)
        self.text_edit.setPlainText(content)
        self.text_edit.setReadOnly(True)
        layout.addWidget(self.text_edit)

        btn_layout = QHBoxLayout()
        
        self.copy_btn = QPushButton("Copy to Clipboard", self)
        self.copy_btn.setStyleSheet("background-color: #5850EC; border-color: #5850EC; font-weight: bold;")
        self.copy_btn.clicked.connect(self.copyToClipboard)
        btn_layout.addWidget(self.copy_btn)

        self.close_btn = QPushButton("Close", self)
        self.close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.close_btn)

        layout.addLayout(btn_layout)

    def copyToClipboard(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self.text_edit.toPlainText())
        self.copy_btn.setText("Copied!")
        self.copy_btn.setStyleSheet("background-color: #10B981; border-color: #10B981; font-weight: bold;")
