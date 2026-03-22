from dataclasses import dataclass
from typing import List, Dict
from ..utils.color_utils import rgb_to_hsl
from .color_harmony import evaluate_warm_cold_balance


@dataclass
class DimensionAdvice:
    dimension: str
    score: float
    level: str
    issues: List[str]
    suggestions: List[str]


class AdviceEngine:
    def analyze_all_dimensions(self, colors, harmony_score: float, contrast_result: Dict, anime_mode: bool = False) -> List[DimensionAdvice]:
        advice_list = []

        advice_list.append(self._analyze_harmony(colors, harmony_score, anime_mode))
        advice_list.append(self._analyze_contrast(contrast_result, anime_mode))
        advice_list.append(self._analyze_saturation(colors, anime_mode))
        advice_list.append(self._analyze_lightness(colors, anime_mode))
        advice_list.append(self._analyze_color_count(colors))

        warm_cold = evaluate_warm_cold_balance(
            [(c.hsl[0], c.hsl[1], c.hsl[2]) for c in colors],
            [c.percentage for c in colors]
        )
        advice_list.append(self._analyze_warm_cold(warm_cold))

        return advice_list

    def _analyze_warm_cold(self, warm_cold_score: float) -> DimensionAdvice:
        dimension = "冷暖平衡"
        score = int((1 - abs(warm_cold_score)) * 100)

        if warm_cold_score > 0.3:
            level = "偏暖"
            issues = []
            suggestions = ["整体偏暖色调，可适当添加冷色增加对比"]
        elif warm_cold_score < -0.3:
            level = "偏冷"
            issues = []
            suggestions = ["整体偏冷色调，可适当添加暖色增加对比"]
        else:
            level = "平衡"
            issues = []
            suggestions = ["冷暖色调平衡"]

        return DimensionAdvice(dimension=dimension, score=score, level=level, issues=issues, suggestions=suggestions)

    def _analyze_harmony(self, colors, harmony_score: float, anime_mode: bool = False) -> DimensionAdvice:
        dimension = "和谐度"
        level, issues, suggestions = self._get_level_and_suggestions(harmony_score, {
            (90, 100): ("优秀", [], ["继续保持当前配色"]),
            (70, 89): ("良好", [], ["配色和谐度良好"]),
            (50, 69): ("一般", ["色相差异不够理想"], ["建议调整色相角度"]),
            (0, 49): ("较差", ["色彩搭配不够协调"], ["建议使用互补色或三角色配色"]),
        })

        if harmony_score < 50:
            suggestions.append("可尝试使用类似色或互补色搭配")
        elif harmony_score < 70:
            suggestions.append("可增加色彩对比度")

        if anime_mode and harmony_score < 70:
            suggestions.append("二次元风格推荐使用高饱和度配色")

        return DimensionAdvice(dimension=dimension, score=harmony_score, level=level, issues=issues, suggestions=suggestions)

    def _analyze_contrast(self, contrast_result: Dict, anime_mode: bool = False) -> DimensionAdvice:
        dimension = "对比度"
        ratio = contrast_result.get('ratio', 0)

        level, issues, suggestions = self._get_level_and_suggestions(ratio, {
            (7.0, 100): ("优秀", [], ["对比度非常适合阅读"]),
            (4.5, 6.99): ("良好", [], ["对比度满足WCAG AA标准"]),
            (3.0, 4.49): ("一般", ["对比度偏低"], ["建议增加对比度"]),
            (0, 2.99): ("较差", ["对比度不足"], ["强烈建议提高对比度"]),
        })

        if ratio < 4.5 and ratio >= 3.0:
            suggestions.append("适合大文本，建议为主要文字增加对比度")
        elif ratio < 3.0:
            suggestions.append("请使用更深的文字颜色或更浅的背景色")

        if anime_mode and ratio < 4.5:
            suggestions.append("二次元插画推荐更强的明暗对比")

        return DimensionAdvice(dimension=dimension, score=min(ratio * 10, 100), level=level, issues=issues, suggestions=suggestions)

    def _analyze_saturation(self, colors, anime_mode: bool = False) -> DimensionAdvice:
        dimension = "饱和度"
        if not colors:
            return DimensionAdvice(dimension=dimension, score=0, level="一般", issues=[], suggestions=[])

        saturations = [c.hsl[1] for c in colors]
        avg_saturation = sum(saturations) / len(saturations)
        saturation_range = max(saturations) - min(saturations)

        score = min(avg_saturation, 100)

        if anime_mode:
            if avg_saturation >= 70:
                level = "高饱和"
                issues = []
                suggestions = ["高饱和度配色，符合二次元风格"]
            elif avg_saturation >= 50:
                level = "适中"
                issues = []
                suggestions = ["饱和度适中，可适当提升增强二次元效果"]
            else:
                level = "偏低"
                issues = ["饱和度偏低"]
                suggestions = ["二次元风格推荐提高饱和度"]
        else:
            if avg_saturation >= 60:
                level = "鲜艳"
                issues = []
                suggestions = ["色彩饱和度高，适合活泼风格"]
            elif avg_saturation >= 40:
                level = "适中"
                issues = []
                suggestions = ["饱和度适中，视觉舒适"]
            elif avg_saturation >= 20:
                level = "柔和"
                issues = []
                suggestions = ["饱和度较低，适合优雅风格"]
            else:
                level = "低沉"
                issues = ["饱和度过低可能显得单调"]
                suggestions = ["可适当增加饱和度提升活力"]

        if saturation_range > 60:
            suggestions.append("注意饱和度差异过大可能影响整体协调")

        return DimensionAdvice(dimension=dimension, score=score, level=level, issues=issues, suggestions=suggestions)

    def _analyze_lightness(self, colors, anime_mode: bool = False) -> DimensionAdvice:
        dimension = "明度"
        if not colors:
            return DimensionAdvice(dimension=dimension, score=0, level="一般", issues=[], suggestions=[])

        lightnesses = [c.hsl[2] for c in colors]
        avg_lightness = sum(lightnesses) / len(lightnesses)
        lightness_range = max(lightnesses) - min(lightnesses)

        score = min(avg_lightness, 100)

        if anime_mode:
            if avg_lightness >= 60:
                level = "明亮"
                issues = []
                suggestions = ["整体明亮，符合二次元清新风格"]
            elif avg_lightness >= 40:
                level = "适中"
                issues = []
                suggestions = ["明度适中，层次感良好"]
            else:
                level = "深沉"
                issues = []
                suggestions = ["低明度适合暗色系二次元"]

            if lightness_range > 50:
                suggestions.append("明暗对比明显，画面更有张力")
        else:
            if avg_lightness >= 70:
                level = "明亮"
                issues = []
                suggestions = ["整体明亮，适合欢快风格"]
            elif avg_lightness >= 40:
                level = "适中"
                issues = []
                suggestions = ["明度适中，视觉平衡"]
            else:
                level = "深沉"
                issues = []
                suggestions = ["明度较低，适合深沉神秘风格"]

            if lightness_range > 70:
                suggestions.append("注意明度差异过大可能影响层次感")

        return DimensionAdvice(dimension=dimension, score=score, level=level, issues=issues, suggestions=suggestions)

    def _analyze_color_count(self, colors) -> DimensionAdvice:
        dimension = "颜色数量"
        color_count = len(colors)
        score = min(color_count * 10, 100)

        if color_count >= 5:
            level = "丰富"
            issues = []
            suggestions = ["颜色丰富，适合多彩风格"]
        elif color_count >= 3:
            level = "适中"
            issues = []
            suggestions = ["颜色数量适中"]
        else:
            level = "简约"
            issues = ["颜色较少"]
            suggestions = ["可适当增加配色层次"]

        return DimensionAdvice(dimension=dimension, score=score, level=level, issues=issues, suggestions=suggestions)

    def _get_level_and_suggestions(self, value: float, ranges: Dict) -> tuple:
        for (min_val, max_val), (level, issues, suggestions) in ranges.items():
            if min_val <= value <= max_val:
                return level, issues, suggestions
        return "一般", [], []
