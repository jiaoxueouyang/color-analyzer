from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QImage
import cv2
import numpy as np


class ImageViewer(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("imageViewer")
        self._setup_ui()
        self.current_image = None

    def _setup_ui(self):
        self.setMinimumSize(400, 300)
        self.setStyleSheet("""
            #imageViewer {
                background-color: #F0FDFA;
                border: 2px solid #14B8A6;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)

        self.image_label = QLabel("点击「上传图片」加载图像")
        self.image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.image_label.setStyleSheet("""
            color: #134E4A;
            font-size: 16px;
            font-family: 'Nunito', sans-serif;
        """)

        layout.addWidget(self.image_label)

    def set_image(self, image: np.ndarray):
        if image is None:
            return

        self.current_image = image
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)

        scaled_pixmap = pixmap.scaled(
            self.size(), Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.image_label.setPixmap(scaled_pixmap)
        self.image_label.setText("")

    def get_current_image(self):
        return self.current_image

    def clear(self):
        self.current_image = None
        self.image_label.setPixmap(QPixmap())
        self.image_label.setText("点击「上传图片」加载图像")
