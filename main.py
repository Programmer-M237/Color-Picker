import sys
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon
from ui.main_window import MainWindow


APP_ICON_PATH = Path(__file__).resolve().parent / "assets" / "app_icon.ico"

def main():
    # Configure High-DPI scaling attributes
    # PySide6 handles scaling by default, but this ensures window sharpness
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(APP_ICON_PATH)))
    
    # Use Fusion base style for consistent customization cross-platform
    app.setStyle("Fusion")

    # Launch main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
