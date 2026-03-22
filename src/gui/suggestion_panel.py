from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QFrame, QScrollArea, QListWidget, QListWidgetItem,
                             QSizePolicy)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import List


class SuggestionPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("suggestionPanel")
        self._setup_ui()

    def _setup_ui(self):
        self.setStyleSheet("""
            #suggestionPanel {
                background-color: white;
                border-radius: 12px;
            }
        """)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                width: 8px;
                background: #F1F5F9;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #CBD5E1;
                border-radius: 4px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #94A3B8;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(16, 16, 16, 16)
        self.content_layout.setSpacing(12)

        scroll_area.setWidget(self.content_widget)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll_area)

        title = QLabel("优化建议")
        title.setStyleSheet("""
            color: #134E4A;
            font-size: 16px;
            font-weight: 600;
            font-family: 'Fredoka', sans-serif;
        """)
        self.content_layout.addWidget(title)

        self.score_label = QLabel("和谐度: --")
        self.score_label.setStyleSheet("""
            color: #0D9488;
            font-size: 14px;
            font-weight: 500;
            font-family: 'Nunito', sans-serif;
        """)
        self.content_layout.addWidget(self.score_label)

        self.type_label = QLabel("类型: --")
        self.type_label.setStyleSheet("""
            color: #134E4A;
            font-size: 13px;
            font-family: 'Nunito', sans-serif;
        """)
        self.content_layout.addWidget(self.type_label)

        contrast_title = QLabel("对比度检查")
        contrast_title.setStyleSheet("""
            color: #134E4A;
            font-size: 14px;
            font-weight: 600;
            font-family: 'Fredoka', sans-serif;
            margin-top: 8px;
        """)
        self.content_layout.addWidget(contrast_title)

        self.contrast_label = QLabel("未检测")
        self.contrast_label.setStyleSheet("""
            color: #64748B;
            font-size: 13px;
            font-family: 'Nunito', sans-serif;
        """)
        self.contrast_layout = QVBoxLayout()
        self.contrast_layout.setSpacing(4)
        self.contrast_layout.addWidget(self.contrast_label)
        self.content_layout.addLayout(self.contrast_layout)

        suggestions_title = QLabel("改进建议")
        suggestions_title.setStyleSheet("""
            color: #134E4A;
            font-size: 14px;
            font-weight: 600;
            font-family: 'Fredoka', sans-serif;
            margin-top: 8px;
        """)
        self.content_layout.addWidget(suggestions_title)

        self.suggestions_list = QListWidget()
        self.suggestions_list.setMinimumHeight(80)
        self.suggestions_list.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.suggestions_list.setStyleSheet("""
            QListWidget {
                border: none;
                background-color: transparent;
                font-family: 'Nunito', sans-serif;
                font-size: 13px;
            }
            QListWidget::item {
                padding: 8px;
                color: #334155;
                border-bottom: 1px solid #E2E8F0;
            }
            QListWidget::item:hover {
                background-color: #F0FDFA;
            }
        """)
        self.content_layout.addWidget(self.suggestions_list)

        self.emotion_title = QLabel("色彩情绪")
        self.emotion_title.setStyleSheet("""
            color: #134E4A;
            font-size: 14px;
            font-weight: 600;
            font-family: 'Fredoka', sans-serif;
            margin-top: 8px;
        """)
        self.emotion_title.hide()
        self.content_layout.addWidget(self.emotion_title)

        self.emotion_label = QLabel("")
        self.emotion_label.setWordWrap(True)
        self.emotion_label.setStyleSheet("""
            color: #64748B;
            font-size: 13px;
            font-family: 'Nunito', sans-serif;
        """)
        self.emotion_label.hide()
        self.content_layout.addWidget(self.emotion_label)

        self.hdr_title = QLabel("HDR 增强建议")
        self.hdr_title.setStyleSheet("""
            color: #134E4A;
            font-size: 14px;
            font-weight: 600;
            font-family: 'Fredoka', sans-serif;
            margin-top: 8px;
        """)
        self.hdr_title.hide()
        self.content_layout.addWidget(self.hdr_title)

        self.hdr_label = QLabel("")
        self.hdr_label.setWordWrap(True)
        self.hdr_label.setStyleSheet("""
            color: #64748B;
            font-size: 13px;
            font-family: 'Nunito', sans-serif;
        """)
        self.hdr_label.hide()
        self.content_layout.addWidget(self.hdr_label)

        self.content_layout.addStretch()

    def set_analysis_result(self, result: dict):
        harmony_score = result.get('harmony_score', 0)
        self.score_label.setText(f"和谐度: {harmony_score:.1f}/100")

        harmony_type = result.get('harmony_type', '--')
        self.type_label.setText(f"类型: {harmony_type}")

        contrast = result.get('contrast', 0)
        contrast_text = f"对比度: {contrast:.1f}:1"

        contrast_result = result.get('contrast_result', {})
        if contrast_result:
            aa_pass = contrast_result.get('passes_aa_normal', False)
            aaa_pass = contrast_result.get('passes_aaa_normal', False)
            wcag_text = f"<br>WCAG AA: {'✓ 通过' if aa_pass else '✗ 未通过'} | WCAG AAA: {'✓ 通过' if aaa_pass else '✗ 未通过'}"
            contrast_text += wcag_text

        self.contrast_label.setText(contrast_text)

        self.suggestions_list.clear()
        advice = result.get('advice', [])
        for item in advice:
            if hasattr(item, 'suggestions') and item.suggestions:
                for suggestion in item.suggestions[:2]:
                    list_item = QListWidgetItem(f"• {suggestion}")
                    self.suggestions_list.addItem(list_item)

        if not advice:
            suggestions = result.get('quick_suggestions', [])
            for s in suggestions:
                if isinstance(s, str):
                    list_item = QListWidgetItem(f"• {s}")
                    self.suggestions_list.addItem(list_item)

        emotions = result.get('emotions', [])
        if emotions:
            emotion_texts = []
            for e in emotions[:4]:
                if hasattr(e, 'tag') and hasattr(e, 'intensity'):
                    emotion_texts.append(f"{e.tag} ({e.intensity:.0%})")
            if emotion_texts:
                self.emotion_label.setText(" | ".join(emotion_texts))
                self.emotion_title.show()
                self.emotion_label.show()
        else:
            self.emotion_title.hide()
            self.emotion_label.hide()

        hdr = result.get('hdr', {})
        if hdr and hdr.get('suggestions'):
            metrics = hdr.get('metrics', {})
            hdr_text = f"动态范围: {metrics.get('dynamic_range', 0):.0f} | 平均亮度: {metrics.get('mean_luminance', 0):.0f}\n"
            for suggestion in hdr.get('suggestions', [])[:3]:
                hdr_text += f"• {suggestion.get('description', '')}\n"
            self.hdr_label.setText(hdr_text.strip())
            self.hdr_title.show()
            self.hdr_label.show()
        else:
            self.hdr_title.hide()
            self.hdr_label.hide()

    def clear(self):
        self.score_label.setText("和谐度: --")
        self.type_label.setText("类型: --")
        self.contrast_label.setText("未检测")
        self.suggestions_list.clear()
        self.emotion_title.hide()
        self.emotion_label.hide()
        self.hdr_title.hide()
        self.hdr_label.hide()
