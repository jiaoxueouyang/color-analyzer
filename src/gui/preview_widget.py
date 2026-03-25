from PyQt6.QtWidgets import QWidget, QHBoxLayout, QLabel, QSlider, QFrame, QVBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage, QPainter, QPen
import numpy as np
import cv2


class PreviewWidget(QWidget):
    closed = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.original_image = None
        self.enhanced_image = None
        self._init_ui()
    
    def _init_ui(self):
        self.setWindowTitle("增强对比预览")
        self.setMinimumSize(800, 500)
        
        layout = QVBoxLayout(self)
        
        slider_layout = QHBoxLayout()
        slider_layout.addWidget(QLabel("原图"))
        slider_layout.addWidget(QLabel("增强后"))
        
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(100)
        self.slider.setValue(50)
        
        image_layout = QHBoxLayout()
        
        self.left_label = QLabel("原图")
        self.left_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.left_label.setStyleSheet("border: 1px solid #ccc;")
        self.left_label.setMinimumSize(350, 300)
        
        self.right_label = QLabel("增强后")
        self.right_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.right_label.setStyleSheet("border: 1px solid #ccc;")
        self.right_label.setMinimumSize(350, 300)
        
        self.slider.valueChanged.connect(self._on_slider_changed)
        
        layout.addLayout(slider_layout)
        layout.addLayout(image_layout)
        layout.addWidget(self.slider)
        
        image_layout.addWidget(self.left_label, 1)
        image_layout.addWidget(self.right_label, 1)
    
    def set_images(self, original: np.ndarray, enhanced: np.ndarray):
        self.original_image = original
        self.enhanced_image = enhanced
        self._update_display()
    
    def _on_slider_changed(self, value):
        self._update_display()
    
    def _update_display(self):
        if self.original_image is None or self.enhanced_image is None:
            return
        
        self.left_label.setPixmap(self._array_to_pixmap(self.original_image))
        self.right_label.setPixmap(self._array_to_pixmap(self.enhanced_image))
    
    def _array_to_pixmap(self, image: np.ndarray) -> QPixmap:
        if len(image.shape) == 3 and image.shape[2] == 3:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        elif len(image.shape) == 3 and image.shape[2] == 4:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGRA2RGB)
        else:
            rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        h, w, ch = rgb.shape
        bytes_per_line = ch * w
        q_image = QImage(rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        
        pixmap = QPixmap.fromImage(q_image)
        scaled = pixmap.scaled(
            self.left_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        
        return scaled
    
    def closeEvent(self, event):
        self.closed.emit()
        super().closeEvent(event)


class SplitCompareWidget(QWidget):
    split_changed = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.original = None
        self.enhanced = None
        self.split_position = 50
        self._init_ui()
    
    def _init_ui(self):
        self.setMinimumSize(600, 400)
        self.setMouseTracking(True)
    
    def set_images(self, original: np.ndarray, enhanced: np.ndarray):
        self.original = original
        self.enhanced = enhanced
        self.update()
    
    def paintEvent(self, event):
        if self.original is None or self.enhanced is None:
            return
        
        painter = QPainter(self)
        
        orig_pixmap = self._array_to_pixmap(self.original)
        enh_pixmap = self._array_to_pixmap(self.enhanced)
        
        w = self.width()
        h = self.height()
        
        split_x = int(w * self.split_position / 100)
        
        painter.drawPixmap(0, 0, split_x, h, orig_pixmap, 0, 0, split_x, h)
        painter.drawPixmap(split_x, 0, w - split_x, h, enh_pixmap, split_x, 0, enh_pixmap.width() - split_x, h)
        
        pen = QPen()
        pen.setColor(Qt.GlobalColor.red)
        pen.setWidth(2)
        painter.setPen(pen)
        painter.drawLine(split_x, 0, split_x, h)
    
    def mouseMoveEvent(self, event):
        self.split_position = int(event.position().x() / self.width() * 100)
        self.split_position = max(0, min(100, self.split_position))
        self.split_changed.emit(self.split_position)
        self.update()
    
    def _array_to_pixmap(self, image: np.ndarray) -> QPixmap:
        if len(image.shape) == 3 and image.shape[2] == 3:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        else:
            rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        
        h, w, ch = rgb.shape
        bytes_per_line = ch * w
        q_image = QImage(rgb.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        
        pixmap = QPixmap.fromImage(q_image)
        return pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
