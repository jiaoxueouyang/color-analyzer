import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Color Analyzer")

    font_style = """
        QWidget {
            font-family: 'Nunito', 'Segoe UI', sans-serif;
        }
    """
    app.setStyleSheet(font_style)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
