from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QMenuBar, QMenu, QFileDialog, QMessageBox,
                             QStatusBar, QLabel, QSplitter, QFrame, QCheckBox, QTabWidget)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QAction, QFont
import sys
import os
import cv2
import numpy as np
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.gui.image_viewer import ImageViewer
from src.gui.palette_widget import PaletteWidget
from src.gui.suggestion_panel import SuggestionPanel
from src.gui.adjustment_panel import AdjustmentPanel
from src.gui.enhancement_panel import EnhancementPanel
from src.gui.preview_widget import PreviewWidget
from src.core.color_extractor import ColorExtractor, _generate_report
from src.core.color_harmony import calculate_color_harmony, generate_palette, evaluate_warm_cold_balance
from src.core.contrast_checker import ContrastChecker
from src.core.advice_engine import AdviceEngine
from src.core.suggestion_engine import SuggestionEngine
from src.core.hdr_enhancement import analyze_hdr, generate_hdr_report
from src.core.prompt_generator import generate_prompt_report
from src.database.db_manager import DatabaseManager
from src.enhancement import AutoEnhancer, ManualAdjuster, AdjustmentParams


class AnalysisThread(QThread):
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, image_path: str, n_colors: int = 6, check_contrast: bool = False, include_hdr: bool = False, anime_mode: bool = False):
        super().__init__()
        self.image_path = image_path
        self.n_colors = n_colors
        self.check_contrast = check_contrast
        self.include_hdr = include_hdr
        self.anime_mode = anime_mode

    def run(self):
        try:
            file_bytes = np.fromfile(self.image_path, dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            if image is None:
                self.error.emit(f"无法读取图像: {self.image_path}")
                return

            extractor = ColorExtractor(self.n_colors)
            colors = extractor.extract_colors(image)

            color_rgb_list = [c.rgb for c in colors]
            percentages = [c.percentage for c in colors]

            harmony_score, harmony_type = calculate_color_harmony(color_rgb_list, percentages)

            contrast_result = {}
            if self.check_contrast and len(color_rgb_list) >= 2:
                checker = ContrastChecker()
                contrast_result = checker.check_contrast(color_rgb_list[0], color_rgb_list[1])

            advice_engine = AdviceEngine()
            advice = advice_engine.analyze_all_dimensions(colors, harmony_score, contrast_result, anime_mode=self.anime_mode)

            suggestion_engine = SuggestionEngine()
            quick_suggestions = suggestion_engine.get_quick_tips(harmony_type)

            hdr_result = {}
            if self.include_hdr:
                hdr_result = analyze_hdr(image)

            warm_cold_score = 0
            if colors:
                warm_cold_score = evaluate_warm_cold_balance(
                    [(c.hsl[0], c.hsl[1], c.hsl[2]) for c in colors],
                    [c.percentage for c in colors]
                )

            prompt_report = ""
            if self.include_hdr or self.anime_mode:
                prompt_report = generate_prompt_report(
                    colors=colors,
                    harmony_score=harmony_score,
                    harmony_type=harmony_type,
                    contrast_result=contrast_result,
                    hdr_metrics=hdr_result,
                    warm_cold_score=warm_cold_score
                )

            result = {
                'colors': colors,
                'harmony_score': harmony_score,
                'harmony_type': harmony_type,
                'contrast': contrast_result.get('ratio', 0),
                'contrast_result': contrast_result,
                'advice': advice,
                'quick_suggestions': quick_suggestions,
                'suggested_palette': generate_palette(colors[0].hsl[0] if colors else 0, harmony_type),
                'report': _generate_report(colors, harmony_score, harmony_type, contrast_result, advice),
                'hdr': hdr_result,
                'hdr_report': generate_hdr_report(image, colors) if hdr_result else "",
                'prompt_report': prompt_report
            }

            self.finished.emit(result)

        except Exception as e:
            self.error.emit(f"分析失败: {str(e)}")


class EnhancementThread(QThread):
    finished = pyqtSignal(np.ndarray)
    error = pyqtSignal(str)

    def __init__(self, image: np.ndarray, mode: str, intensity: float, style: str, manual_params: dict = None, analysis_result: dict = None):
        super().__init__()
        self.image = image
        self.mode = mode
        self.intensity = intensity
        self.style = style
        self.manual_params = manual_params or {}
        self.analysis_result = analysis_result or {}

    def run(self):
        try:
            if self.mode == 'auto':
                auto_enhancer = AutoEnhancer()
                hdr_report = {}
                
                if self.analysis_result.get('hdr'):
                    hdr_report = self.analysis_result['hdr']
                else:
                    from src.core.hdr_enhancement import analyze_hdr
                    hdr_report = analyze_hdr(self.image)
                
                report = {
                    'hdr_suggestions': hdr_report.get('suggestions', []),
                    'metrics': hdr_report.get('metrics', {}),
                    'advice': self.analysis_result.get('advice', []),
                    'harmony_type': self.analysis_result.get('harmony_type', 'balanced'),
                    'harmony_score': self.analysis_result.get('harmony_score', 0),
                }
                
                result = auto_enhancer.enhance_from_report(self.image, report, self.intensity, self.style)
            elif self.mode == 'manual':
                manual_adjuster = ManualAdjuster()
                params = AdjustmentParams(
                    brightness=self.manual_params.get('brightness', 0),
                    contrast=self.manual_params.get('contrast', 100) / 100.0,
                    saturation=self.manual_params.get('saturation', 0),
                    highlight=self.manual_params.get('highlight', 0),
                    shadow=self.manual_params.get('shadow', 0),
                    sharpness=self.manual_params.get('sharpness', 0),
                    temperature=self.manual_params.get('temperature', 0)
                )
                result = manual_adjuster.adjust(self.image, params, preview=False)
            else:
                result = self.image

            self.finished.emit(result)

        except Exception as e:
            import traceback
            error_detail = traceback.format_exc()
            self.error.emit(f"增强失败: {str(e)}\n{error_detail}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Color Analyzer - 色彩分析工具")
        self.setMinimumSize(1200, 700)
        self.current_image_path = None
        self.current_image = None
        self.enhanced_image = None
        self.current_colors = []
        self.analysis_result = {}
        self.db_manager = DatabaseManager()
        self.analysis_thread = None
        self.enhancement_thread = None
        self._setup_ui()
        self._apply_styles()

    def _setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        self._create_menu_bar()

        splitter = QSplitter(Qt.Orientation.Horizontal)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(16)

        self.image_viewer = ImageViewer()
        self.image_viewer.setMinimumSize(500, 400)
        left_layout.addWidget(self.image_viewer)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)

        self.upload_button = QPushButton("上传图片")
        self.upload_button.clicked.connect(self._upload_image)
        button_layout.addWidget(self.upload_button)

        self.analyze_button = QPushButton("分析图片")
        self.analyze_button.clicked.connect(self._analyze_image)
        self.analyze_button.setEnabled(False)
        button_layout.addWidget(self.analyze_button)

        options_group = QFrame()
        options_group.setStyleSheet("""
            QFrame {
                background-color: #E6FFFA;
                border-radius: 8px;
                padding: 8px;
            }
        """)
        options_layout = QHBoxLayout(options_group)
        options_layout.setSpacing(16)
        options_layout.setContentsMargins(12, 8, 12, 8)

        self.contrast_checkbox = QCheckBox("对比度")
        self.contrast_checkbox.setChecked(False)
        self.contrast_checkbox.setStyleSheet("""
            QCheckBox {
                color: #134E4A;
                font-family: 'Nunito', sans-serif;
                font-size: 13px;
                font-weight: 600;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 2px solid #0D9488;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #0D9488;
            }
        """)
        options_layout.addWidget(self.contrast_checkbox)

        self.hdr_checkbox = QCheckBox("HDR分析")
        self.hdr_checkbox.setChecked(False)
        self.hdr_checkbox.setStyleSheet("""
            QCheckBox {
                color: #0D9488;
                font-family: 'Nunito', sans-serif;
                font-size: 13px;
                font-weight: 600;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 2px solid #0D9488;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #0D9488;
            }
        """)
        options_layout.addWidget(self.hdr_checkbox)

        self.anime_checkbox = QCheckBox("二次元")
        self.anime_checkbox.setChecked(False)
        self.anime_checkbox.setStyleSheet("""
            QCheckBox {
                color: #7C3AED;
                font-family: 'Nunito', sans-serif;
                font-size: 13px;
                font-weight: 600;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 4px;
                border: 2px solid #7C3AED;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #7C3AED;
            }
        """)
        options_layout.addWidget(self.anime_checkbox)

        button_layout.addWidget(options_group)

        button_layout.addStretch()

        self.save_button = QPushButton("保存记录")
        self.save_button.clicked.connect(self._save_record)
        self.save_button.setEnabled(False)
        button_layout.addWidget(self.save_button)

        self.export_button = QPushButton("导出报告")
        self.export_button.clicked.connect(self._export_report)
        self.export_button.setEnabled(False)
        button_layout.addWidget(self.export_button)

        left_layout.addLayout(button_layout)
        splitter.addWidget(left_panel)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(16)

        self.right_tabs = QTabWidget()
        self.right_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
                background-color: white;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #E6FFFA;
                color: #134E4A;
                padding: 10px 20px;
                font-weight: 600;
                font-family: 'Nunito', sans-serif;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background-color: #0D9488;
                color: white;
            }
            QTabBar::tab:hover:!selected {
                background-color: #14B8A6;
                color: white;
            }
        """)

        analysis_tab = QWidget()
        analysis_layout = QVBoxLayout(analysis_tab)
        analysis_layout.setContentsMargins(8, 8, 8, 8)

        self.palette_widget = PaletteWidget()
        analysis_layout.addWidget(self.palette_widget)

        self.adjustment_panel = AdjustmentPanel()
        self.adjustment_panel.adjustment_changed.connect(self._on_adjustment_changed)
        analysis_layout.addWidget(self.adjustment_panel)

        self.suggestion_panel = SuggestionPanel()
        analysis_layout.addWidget(self.suggestion_panel)

        self.right_tabs.addTab(analysis_tab, "色彩分析")

        enhancement_tab = QWidget()
        enhancement_layout = QVBoxLayout(enhancement_tab)
        enhancement_layout.setContentsMargins(8, 8, 8, 8)

        self.enhancement_panel = EnhancementPanel()
        self.enhancement_panel.params_changed.connect(self._on_enhancement_params_changed)
        self.enhancement_panel.apply_enhance.connect(self._apply_enhancement)
        self.enhancement_panel.reset_enhance.connect(self._reset_enhancement)
        self.enhancement_panel.toggle_preview.connect(self._show_enhancement_preview)
        enhancement_layout.addWidget(self.enhancement_panel)

        self.right_tabs.addTab(enhancement_tab, "HDR增强")

        right_layout.addWidget(self.right_tabs)

        splitter.addWidget(right_panel)

        splitter.setSizes([700, 400])

        main_layout.addWidget(splitter)

        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")

    def _create_menu_bar(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu("文件")

        open_action = QAction("打开图像", self)
        open_action.triggered.connect(self._upload_image)
        file_menu.addAction(open_action)

        file_menu.addSeparator()

        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        edit_menu = menubar.addMenu("编辑")

        clear_action = QAction("清除结果", self)
        clear_action.triggered.connect(self._clear_results)
        edit_menu.addAction(clear_action)

        history_action = QAction("查看历史", self)
        history_action.triggered.connect(self._show_history)
        edit_menu.addAction(history_action)

        help_menu = menubar.addMenu("帮助")

        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F0FDFA;
            }
            QPushButton {
                background-color: #0D9488;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: 600;
                font-family: 'Nunito', sans-serif;
            }
            QPushButton:hover {
                background-color: #14B8A6;
            }
            QPushButton:disabled {
                background-color: #94A3B8;
            }
            QMenuBar {
                background-color: white;
                color: #134E4A;
                font-family: 'Nunito', sans-serif;
            }
            QMenuBar::item:selected {
                background-color: #F0FDFA;
            }
            QMenu {
                background-color: white;
                color: #134E4A;
                font-family: 'Nunito', sans-serif;
            }
            QMenu::item:selected {
                background-color: #F0FDFA;
            }
        """)

    def _upload_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择图像",
            "",
            "图像文件 (*.png *.jpg *.jpeg *.bmp *.webp)"
        )

        if file_path:
            self.current_image_path = file_path
            file_bytes = np.fromfile(file_path, dtype=np.uint8)
            image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            if image is not None:
                self.current_image = image
                self.enhanced_image = None
                self.image_viewer.set_image(image)
                self.adjustment_panel.set_image(image)
                self.analyze_button.setEnabled(True)
                self.status_bar.showMessage(f"已加载: {os.path.basename(file_path)}")

    def _analyze_image(self):
        if not self.current_image_path:
            return

        self.status_bar.showMessage("正在分析...")
        self.analyze_button.setEnabled(False)

        check_contrast = self.contrast_checkbox.isChecked()
        include_hdr = self.hdr_checkbox.isChecked()
        anime_mode = self.anime_checkbox.isChecked()
        self.analysis_thread = AnalysisThread(
            self.current_image_path,
            check_contrast=check_contrast,
            include_hdr=include_hdr,
            anime_mode=anime_mode
        )
        self.analysis_thread.finished.connect(self._on_analysis_finished)
        self.analysis_thread.error.connect(self._on_analysis_error)
        self.analysis_thread.start()

    def _on_analysis_finished(self, result):
        self.analysis_result = result
        self.current_colors = result.get('colors', [])

        self.palette_widget.set_colors(self.current_colors)
        self.suggestion_panel.set_analysis_result(result)

        self.save_button.setEnabled(True)
        self.export_button.setEnabled(True)
        self.analyze_button.setEnabled(True)
        self.status_bar.showMessage("分析完成")

    def _on_analysis_error(self, error_msg):
        QMessageBox.critical(self, "错误", error_msg)
        self.analyze_button.setEnabled(True)
        self.status_bar.showMessage("分析失败")

    def _on_adjustment_changed(self, saturation: int, lightness: int):
        adjusted_image = self.adjustment_panel.get_adjusted_image()
        if adjusted_image is not None:
            self.image_viewer.set_image(adjusted_image)

    def _save_record(self):
        if not self.analysis_result:
            return

        try:
            data = {
                'image_path': self.current_image_path,
                'colors': [c.hex for c in self.current_colors],
                'harmony_score': self.analysis_result.get('harmony_score'),
                'harmony_type': self.analysis_result.get('harmony_type'),
                'contrast_ratio': self.analysis_result.get('contrast'),
                'wcag_aa_pass': self.analysis_result.get('contrast_result', {}).get('passes_aa_normal', False),
                'wcag_aaa_pass': self.analysis_result.get('contrast_result', {}).get('passes_aaa_normal', False),
                'color_blind_safe': True,
                'suggestions': [s for a in self.analysis_result.get('advice', []) if hasattr(a, 'suggestions') for s in a.suggestions],
                'emotion_tags': [],
                'hdr_metrics': self.analysis_result.get('hdr', {})
            }

            self.db_manager.save_analysis(data)
            QMessageBox.information(self, "成功", "记录已保存")
            self.status_bar.showMessage("记录已保存")

        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败: {str(e)}")

    def _export_report(self):
        if not self.analysis_result:
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出报告",
            "color_analysis_report.txt",
            "文本文件 (*.txt)"
        )

        if file_path:
            try:
                report_content = self.analysis_result.get('report', '无报告内容')
                
                hdr_report = self.analysis_result.get('hdr_report', '')
                if hdr_report:
                    report_content += "\n\n" + hdr_report
                
                prompt_report = self.analysis_result.get('prompt_report', '')
                if prompt_report:
                    report_content += "\n\n" + prompt_report
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                QMessageBox.information(self, "成功", f"报告已导出至:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")

    def _clear_results(self):
        self.image_viewer.clear()
        self.palette_widget.clear()
        self.adjustment_panel.clear()
        self.suggestion_panel.clear()
        self.enhancement_panel.reset()
        self.current_image_path = None
        self.current_image = None
        self.enhanced_image = None
        self.current_colors = []
        self.analysis_result = {}
        self.analyze_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.export_button.setEnabled(False)
        self.status_bar.showMessage("已清除结果")

    def _on_enhancement_params_changed(self, params: dict):
        if self.current_image is None:
            return
        
        mode = params.get('mode', 'auto')
        if mode == 'manual':
            manual_params = params.get('manual', {})
            self.enhancement_thread = EnhancementThread(
                self.current_image,
                mode='manual',
                intensity=params.get('intensity', 0.7),
                style=params.get('style', 'balanced'),
                manual_params=manual_params,
                analysis_result=self.analysis_result
            )
            self.enhancement_thread.finished.connect(self._on_enhancement_preview)
            self.enhancement_thread.error.connect(self._on_enhancement_error)
            self.enhancement_thread.start()
        return

    def _apply_enhancement(self):
        if self.current_image is None:
            QMessageBox.warning(self, "警告", "请先上传图片")
            return

        self.status_bar.showMessage("正在增强图像...")
        
        params = self.enhancement_panel.get_adjustment_params()
        mode = params.get('mode', 'auto')
        
        self.enhancement_thread = EnhancementThread(
            self.current_image,
            mode=mode,
            intensity=params.get('intensity', 0.7),
            style=params.get('style', 'balanced'),
            manual_params=params.get('manual', {}),
            analysis_result=self.analysis_result
        )
        self.enhancement_thread.finished.connect(self._on_enhancement_finished)
        self.enhancement_thread.error.connect(self._on_enhancement_error)
        self.enhancement_thread.start()

    def _on_enhancement_preview(self, image: np.ndarray):
        if self.enhanced_image is None:
            self.enhanced_image = image
        self.image_viewer.set_image(image)

    def _on_enhancement_finished(self, image: np.ndarray):
        self.enhanced_image = image
        self.image_viewer.set_image(image)
        self.status_bar.showMessage("图像增强完成")

    def _on_enhancement_error(self, error_msg: str):
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QPushButton, QScrollArea, QWidget
        from PyQt6.QtCore import Qt
        
        dialog = QDialog(self)
        dialog.setWindowTitle("错误详情")
        dialog.setMinimumSize(600, 400)
        layout = QVBoxLayout(dialog)
        
        label = QLabel(error_msg)
        label.setWordWrap(True)
        label.setStyleSheet("""
            QLabel {
                background-color: #FEE2E2;
                color: #991B1B;
                padding: 10px;
                border-radius: 4px;
                font-family: monospace;
            }
        """)
        
        scroll = QScrollArea()
        scroll.setWidget(label)
        scroll.setWidgetResizable(True)
        layout.addWidget(scroll)
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.close)
        layout.addWidget(close_btn)
        
        dialog.exec()
        self.status_bar.showMessage("增强失败")

    def _reset_enhancement(self):
        self.enhanced_image = None
        if self.current_image is not None:
            self.image_viewer.set_image(self.current_image)
        self.status_bar.showMessage("已重置增强效果")

    def _show_enhancement_preview(self, show: bool):
        if show and self.current_image is not None and self.enhanced_image is not None:
            self.preview_window = PreviewWidget()
            self.preview_window.set_images(self.current_image, self.enhanced_image)
            self.preview_window.show()
        elif show:
            QMessageBox.information(self, "提示", "请先应用增强效果")

    def _show_history(self):
        history = self.db_manager.get_history(10)
        if not history:
            QMessageBox.information(self, "历史记录", "暂无历史记录")
            return

        msg = "最近的分析记录:\n\n"
        for i, record in enumerate(history[:5], 1):
            msg += f"{i}. {os.path.basename(record.get('image_path', 'Unknown'))}\n"
            msg += f"   和谐度: {record.get('harmony_score', 0):.1f}/100\n\n"

        QMessageBox.information(self, "历史记录", msg)

    def _show_about(self):
        QMessageBox.about(
            self,
            "关于 Color Analyzer",
            "Color Analyzer v1.0\n\n"
            "一款基于 Python 的图像颜色分析工具\n\n"
            "功能特点:\n"
            "• 从图像中提取主色调\n"
            "• 分析色彩和谐度\n"
            "• WCAG 对比度检查\n"
            "• 多维度改进建议\n"
            "• 饱和度/亮度调整\n\n"
            "技术栈: Python | OpenCV | NumPy | PyQt6"
        )
