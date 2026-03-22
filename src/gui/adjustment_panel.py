from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QSlider, QFrame, QPushButton)
from PyQt6.QtCore import Qt, pyqtSignal
import numpy as np
from ..core.adjustment_engine import AdjustmentEngine


class AdjustmentPanel(QFrame):
    adjustment_changed = pyqtSignal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("adjustmentPanel")
        self._setup_ui()
        self.adjustment_engine = AdjustmentEngine()
        self.original_image = None
        self.adjusted_image = None

    def _setup_ui(self):
        self.setStyleSheet("""
            #adjustmentPanel {
                background-color: white;
                border-radius: 12px;
                padding: 16px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(16)

        title = QLabel("参数调整")
        title.setStyleSheet("""
            color: #134E4A;
            font-size: 16px;
            font-weight: 600;
            font-family: 'Fredoka', sans-serif;
        """)
        layout.addWidget(title)

        self.saturation_slider = self._create_slider("饱和度", -100, 100, 0)
        self.lightness_slider = self._create_slider("亮度", -100, 100, 0)

        layout.addWidget(self.saturation_slider['container'])
        layout.addWidget(self.lightness_slider['container'])

        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self.reset_button = QPushButton("重置")
        self.reset_button.setStyleSheet("""
            QPushButton {
                background-color: #E2E8F0;
                color: #134E4A;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 600;
                font-family: 'Nunito', sans-serif;
            }
            QPushButton:hover {
                background-color: #CBD5E1;
            }
        """)
        self.reset_button.clicked.connect(self._reset_adjustments)

        self.apply_button = QPushButton("应用")
        self.apply_button.setStyleSheet("""
            QPushButton {
                background-color: #0D9488;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 16px;
                font-weight: 600;
                font-family: 'Nunito', sans-serif;
            }
            QPushButton:hover {
                background-color: #0F766E;
            }
        """)
        self.apply_button.clicked.connect(self._apply_adjustments)

        button_layout.addWidget(self.reset_button)
        button_layout.addWidget(self.apply_button)

        layout.addLayout(button_layout)
        layout.addStretch()

    def _create_slider(self, label: str, min_val: int, max_val: int, default_val: int) -> dict:
        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(8)

        label_layout = QHBoxLayout()
        label_layout.setSpacing(8)

        label_widget = QLabel(label)
        label_widget.setStyleSheet("""
            color: #134E4A;
            font-size: 14px;
            font-weight: 500;
            font-family: 'Nunito', sans-serif;
        """)
        label_layout.addWidget(label_widget)

        value_label = QLabel(str(default_val))
        value_label.setStyleSheet("""
            color: #0D9488;
            font-size: 14px;
            font-weight: 600;
            font-family: 'Nunito', sans-serif;
        """)
        label_layout.addWidget(value_label)
        label_layout.addStretch()

        container_layout.addLayout(label_layout)

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setMinimum(min_val)
        slider.setMaximum(max_val)
        slider.setValue(default_val)
        slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 8px;
                background: #E2E8F0;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                width: 20px;
                height: 20px;
                margin: -6px 0;
                background: #0D9488;
                border-radius: 10px;
            }
            QSlider::handle:horizontal:hover {
                background: #14B8A6;
            }
            QSlider::sub-page:horizontal {
                background: #0D9488;
                border-radius: 4px;
            }
        """)
        slider.valueChanged.connect(lambda v: value_label.setText(str(v)))
        slider.valueChanged.connect(self._on_slider_changed)

        container_layout.addWidget(slider)

        return {
            'container': container,
            'slider': slider,
            'value_label': value_label,
            'label': label
        }

    def _on_slider_changed(self):
        if self.original_image is not None:
            saturation = self.saturation_slider['slider'].value()
            lightness = self.lightness_slider['slider'].value()
            self.adjusted_image = self.adjustment_engine.adjust_all(
                self.original_image, saturation, lightness
            )
            self.adjustment_changed.emit(saturation, lightness)

    def set_image(self, image: np.ndarray):
        self.original_image = image
        self._reset_adjustments()

    def get_adjusted_image(self) -> np.ndarray:
        if self.adjusted_image is not None:
            return self.adjusted_image
        return self.original_image

    def _reset_adjustments(self):
        self.saturation_slider['slider'].setValue(0)
        self.lightness_slider['slider'].setValue(0)
        self.adjusted_image = self.original_image

    def _apply_adjustments(self):
        self._on_slider_changed()

    def clear(self):
        self.original_image = None
        self.adjusted_image = None
        self._reset_adjustments()
