import math
from typing import Tuple, Dict
from ..config import WCAG_AA_RATIO, WCAG_AAA_RATIO


class ContrastChecker:
    def __init__(self):
        self.aa_ratio = WCAG_AA_RATIO
        self.aaa_ratio = WCAG_AAA_RATIO

    def check_contrast(self, color1: Tuple[int, int, int], color2: Tuple[int, int, int]) -> Dict:
        l1 = self._relative_luminance(color1)
        l2 = self._relative_luminance(color2)

        lighter = max(l1, l2)
        darker = min(l1, l2)

        contrast_ratio = (lighter + 0.05) / (darker + 0.05)

        return {
            'ratio': round(contrast_ratio, 2),
            'passes_aa_normal': contrast_ratio >= self.aa_ratio,
            'passes_aa_large': contrast_ratio >= 3.0,
            'passes_aaa_normal': contrast_ratio >= self.aaa_ratio,
            'passes_aaa_large': contrast_ratio >= 4.5,
            'luminance1': l1,
            'luminance2': l2
        }

    def _relative_luminance(self, rgb: Tuple[int, int, int]) -> float:
        r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0

        r = self._linearize(r)
        g = self._linearize(g)
        b = self._linearize(b)

        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    def _linearize(self, value: float) -> float:
        if value <= 0.03928:
            return value / 12.92
        else:
            return ((value + 0.055) / 1.055) ** 2.4

    def check_text_legibility(self, text_color: Tuple[int, int, int], bg_color: Tuple[int, int, int]) -> Dict:
        result = self.check_contrast(text_color, bg_color)

        result['recommendation'] = self._get_legibility_recommendation(result['ratio'])

        return result

    def _get_legibility_recommendation(self, ratio: float) -> str:
        if ratio >= 7.0:
            return "优秀 - 适合所有文本"
        elif ratio >= 4.5:
            return "良好 - 适合普通文本"
        elif ratio >= 3.0:
            return "可接受 - 仅适合大文本"
        else:
            return "不推荐 - 请调整对比度"
