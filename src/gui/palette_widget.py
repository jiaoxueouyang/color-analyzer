from PyQt6.QtWidgets import (QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame, 
                             QScrollArea, QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QPalette, QFont
from typing import List
from ..core.color_extractor import ColorInfo


class PaletteWidget(QFrame):
    color_clicked = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("paletteWidget")
        self._setup_ui()
        self.color_labels = []

    def _setup_ui(self):
        self.setStyleSheet("""
            #paletteWidget {
                background-color: white;
                border-radius: 12px;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(0)

        title = QLabel("提取的色调")
        title.setStyleSheet("""
            color: #134E4A;
            font-size: 16px;
            font-weight: 600;
            font-family: 'Fredoka', sans-serif;
            margin-bottom: 8px;
        """)
        main_layout.addWidget(title)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setMinimumHeight(100)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:horizontal {
                height: 8px;
                background: #F1F5F9;
                border-radius: 4px;
            }
            QScrollBar::handle:horizontal {
                background: #CBD5E1;
                border-radius: 4px;
                min-width: 30px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #94A3B8;
            }
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
                width: 0px;
            }
        """)

        self.colors_widget = QWidget()
        self.colors_layout = QHBoxLayout(self.colors_widget)
        self.colors_layout.setSpacing(12)
        self.colors_layout.setContentsMargins(0, 4, 0, 4)

        scroll_area.setWidget(self.colors_widget)
        main_layout.addWidget(scroll_area)

    def set_colors(self, colors: List[ColorInfo]):
        self._clear_colors()

        for color_info in colors:
            color_widget = self._create_color_item(color_info)
            self.colors_layout.addWidget(color_widget)
            self.color_labels.append(color_widget)

    def _create_color_item(self, color_info: ColorInfo) -> QWidget:
        container = QWidget()
        container.setCursor(Qt.CursorShape.PointingHandCursor)
        container.setMinimumWidth(80)
        container.setMaximumWidth(100)
        container.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
        container.setStyleSheet("""
            QWidget {
                border-radius: 8px;
                background-color: %s;
                padding: 8px;
            }
            QWidget:hover {
                border: 2px solid #0D9488;
            }
        """ % color_info.hex)

        layout = QVBoxLayout(container)
        layout.setSpacing(4)

        hex_label = QLabel(color_info.hex)
        hex_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hex_label.setStyleSheet("""
            color: %s;
            font-size: 11px;
            font-weight: 600;
            font-family: 'Nunito', monospace;
            background-color: rgba(255,255,255,0.85);
            padding: 4px 6px;
            border-radius: 4px;
        """ % self._get_contrasting_color(color_info.rgb))

        pct_label = QLabel(f"{color_info.percentage:.1f}%")
        pct_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pct_label.setStyleSheet("""
            color: %s;
            font-size: 12px;
            font-weight: 500;
            font-family: 'Nunito', sans-serif;
            background-color: rgba(255,255,255,0.85);
            padding: 4px 6px;
            border-radius: 4px;
        """ % self._get_contrasting_color(color_info.rgb))

        layout.addStretch()
        layout.addWidget(hex_label)
        layout.addWidget(pct_label)
        layout.addStretch()

        container.color_info = color_info
        container.mousePressEvent = lambda e: self.color_clicked.emit(color_info.hex)

        return container

    def _get_contrasting_color(self, rgb: tuple) -> str:
        luminance = (0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]) / 255
        return "#000000" if luminance > 0.5 else "#FFFFFF"

    def _clear_colors(self):
        while self.colors_layout.count():
            item = self.colors_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.color_labels = []

    def clear(self):
        self._clear_colors()
