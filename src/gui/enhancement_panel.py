from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QSlider, QPushButton, QRadioButton, QGroupBox,
    QCheckBox, QFrame, QScrollArea
)
from PyQt6.QtCore import pyqtSignal, Qt
import numpy as np


class EnhancementPanel(QWidget):
    params_changed = pyqtSignal(dict)
    apply_enhance = pyqtSignal()
    reset_enhance = pyqtSignal()
    toggle_preview = pyqtSignal(bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()
    
    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        
        mode_group = QGroupBox("增强模式")
        mode_layout = QVBoxLayout()
        
        self.radio_auto = QRadioButton("一键自动增强")
        self.radio_manual = QRadioButton("手动微调")
        self.radio_suggestion = QRadioButton("建议驱动")
        
        self.radio_auto.setChecked(True)
        
        mode_layout.addWidget(self.radio_auto)
        mode_layout.addWidget(self.radio_manual)
        mode_layout.addWidget(self.radio_suggestion)
        mode_group.setLayout(mode_layout)
        layout.addWidget(mode_group)
        
        intensity_group = QGroupBox("增强强度")
        intensity_layout = QHBoxLayout()
        
        self.intensity_slider = QSlider(Qt.Orientation.Horizontal)
        self.intensity_slider.setMinimum(0)
        self.intensity_slider.setMaximum(100)
        self.intensity_slider.setValue(70)
        self.intensity_label = QLabel("70%")
        
        self.intensity_slider.valueChanged.connect(
            lambda v: self.intensity_label.setText(f"{v}%")
        )
        
        intensity_layout.addWidget(self.intensity_slider)
        intensity_layout.addWidget(self.intensity_label)
        intensity_group.setLayout(intensity_layout)
        layout.addWidget(intensity_group)
        
        self.manual_controls = self._create_manual_controls()
        self.manual_controls.setVisible(False)
        layout.addWidget(self.manual_controls)
        
        self.radio_auto.toggled.connect(self._on_mode_changed)
        self.radio_manual.toggled.connect(self._on_mode_changed)
        
        style_group = QGroupBox("增强风格")
        style_layout = QHBoxLayout()
        
        self.checkbox_anime = QCheckBox("二次元风格")
        self.checkbox_hdr = QCheckBox("HDR风格")
        
        style_layout.addWidget(self.checkbox_anime)
        style_layout.addWidget(self.checkbox_hdr)
        style_group.setLayout(style_layout)
        layout.addWidget(style_group)
        
        button_layout = QHBoxLayout()
        
        self.btn_apply = QPushButton("应用增强")
        self.btn_reset = QPushButton("重置")
        self.btn_compare = QPushButton("对比视图")
        
        self.btn_apply.clicked.connect(self.apply_enhance.emit)
        self.btn_reset.clicked.connect(self.reset_enhance.emit)
        self.btn_compare.clicked.connect(lambda: self.toggle_preview.emit(True))
        
        button_layout.addWidget(self.btn_apply)
        button_layout.addWidget(self.btn_reset)
        button_layout.addWidget(self.btn_compare)
        
        layout.addLayout(button_layout)
        layout.addStretch()
    
    def _create_manual_controls(self) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.sliders = {}
        
        params = [
            ('brightness', '亮度', -100, 100, 0),
            ('contrast', '对比度', 50, 200, 100),
            ('saturation', '饱和度', -100, 100, 0),
            ('highlight', '高光', -100, 100, 0),
            ('shadow', '阴影', -100, 100, 0),
            ('sharpness', '锐度', 0, 200, 0),
            ('temperature', '色温', -100, 100, 0),
        ]
        
        for name, label, min_val, max_val, default in params:
            row = QHBoxLayout()
            
            lbl = QLabel(label)
            lbl.setFixedWidth(50)
            
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setMinimum(min_val)
            slider.setMaximum(max_val)
            slider.setValue(default)
            
            value_label = QLabel(str(default))
            value_label.setFixedWidth(40)
            
            slider.valueChanged.connect(
                lambda v, lbl=value_label: lbl.setText(str(v))
            )
            slider.valueChanged.connect(self._emit_params_changed)
            
            row.addWidget(lbl)
            row.addWidget(slider)
            row.addWidget(value_label)
            
            self.sliders[name] = {'slider': slider, 'label': value_label}
            layout.addLayout(row)
        
        return container
    
    def _on_mode_changed(self):
        is_manual = self.radio_manual.isChecked()
        self.manual_controls.setVisible(is_manual)
    
    def _emit_params_changed(self):
        params = self.get_adjustment_params()
        self.params_changed.emit(params)
    
    def get_adjustment_params(self) -> dict:
        return {
            'mode': 'auto' if self.radio_auto.isChecked() else 
                    'manual' if self.radio_manual.isChecked() else 'suggestion',
            'intensity': self.intensity_slider.value() / 100.0,
            'style': 'anime' if self.checkbox_anime.isChecked() else 
                     'hdr' if self.checkbox_hdr.isChecked() else 'balanced',
            'manual': {
                name: data['slider'].value() 
                for name, data in self.sliders.items()
            }
        }
    
    def set_manual_params(self, params: dict):
        for name, value in params.items():
            if name in self.sliders:
                self.sliders[name]['slider'].setValue(value)
    
    def reset(self):
        self.radio_auto.setChecked(True)
        self.intensity_slider.setValue(70)
        self.checkbox_anime.setChecked(False)
        self.checkbox_hdr.setChecked(False)
        
        for name, data in self.sliders.items():
            default = {'brightness': 0, 'contrast': 100, 'saturation': 0,
                      'highlight': 0, 'shadow': 0, 'sharpness': 0, 'temperature': 0}
            data['slider'].setValue(default.get(name, 0))
    
    def set_mode(self, mode: str):
        if mode == 'auto':
            self.radio_auto.setChecked(True)
        elif mode == 'manual':
            self.radio_manual.setChecked(True)
        elif mode == 'suggestion':
            self.radio_suggestion.setChecked(True)
    
    def get_intensity(self) -> float:
        return self.intensity_slider.value() / 100.0
    
    def get_style(self) -> str:
        if self.checkbox_anime.isChecked():
            return 'anime'
        elif self.checkbox_hdr.isChecked():
            return 'hdr'
        return 'balanced'
