import cv2
import numpy as np
from dataclasses import dataclass
from typing import List, Tuple, Optional
from ..config import DEFAULT_COLOR_COUNT, RANDOM_STATE, LAB_SIMILARITY_THRESHOLD, BACKGROUND_RATIO_THRESHOLD
from ..utils.color_utils import rgb_to_hex, rgb_to_hsl


@dataclass(frozen=True)
class ColorInfo:
    hex: str
    rgb: Tuple[int, int, int]
    hsl: Tuple[int, int, int]
    percentage: float


class ColorExtractor:
    def __init__(self, n_colors: int = DEFAULT_COLOR_COUNT):
        self.n_colors = n_colors

    def extract_colors(self, image: np.ndarray) -> List[ColorInfo]:
        image = self._ensure_rgb(image)
        lab_image = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        pixels = lab_image.reshape(-1, 3)

        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
        _, labels, centers = cv2.kmeans(
            np.float32(pixels),
            self.n_colors,
            None,
            criteria,
            10,
            cv2.KMEANS_RANDOM_CENTERS
        )

        label_counts = np.bincount(labels.flatten())
        total_pixels = len(labels)
        percentages = (label_counts / total_pixels * 100).tolist()

        sorted_indices = np.argsort(percentages)[::-1]
        colors = []
        for idx in sorted_indices:
            lab_center = centers[idx].astype(np.int32)
            rgb = self._lab_to_rgb(lab_center)
            hsl = rgb_to_hsl(rgb)
            hex_color = rgb_to_hex(rgb)
            colors.append(ColorInfo(
                hex=hex_color,
                rgb=rgb,
                hsl=hsl,
                percentage=round(percentages[idx], 2)
            ))

        return colors

    def extract_colors_with_warnings(self, image: np.ndarray) -> Tuple[List[ColorInfo], List[str]]:
        colors = self.extract_colors(image)
        warnings = []

        if len(colors) < 3:
            warnings.append("颜色数量较少，可能无法准确评估色彩和谐度")

        percentages = [c.percentage for c in colors]
        if percentages and max(percentages) > 70:
            warnings.append("主色调占比过高，色彩可能过于单调")

        return colors, warnings

    def merge_similar_colors(
        self,
        colors: List[Tuple[int, int, int]],
        percentages: List[float],
        threshold: float = LAB_SIMILARITY_THRESHOLD
    ) -> Tuple[List[Tuple[int, int, int]], List[float]]:
        if len(colors) <= 1:
            return colors, percentages

        lab_colors = [self._rgb_to_lab(c) for c in colors]
        merged_indices = set()
        merged_colors = []
        merged_percentages = []

        for i in range(len(colors)):
            if i in merged_indices:
                continue

            similar_indices = [i]
            for j in range(i + 1, len(colors)):
                if j not in merged_indices:
                    dist = self._lab_distance(lab_colors[i], lab_colors[j])
                    if dist <= threshold:
                        similar_indices.append(j)
                        merged_indices.add(j)

            total_pct = sum(percentages[idx] for idx in similar_indices)
            avg_lab = tuple(
                sum(lab_colors[idx][k] for idx in similar_indices) / len(similar_indices)
                for k in range(3)
            )
            merged_rgb = self._lab_to_rgb(avg_lab)
            merged_colors.append(merged_rgb)
            merged_percentages.append(total_pct)

        return merged_colors, merged_percentages

    def _ensure_rgb(self, image: np.ndarray) -> np.ndarray:
        if len(image.shape) == 2:
            return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        if image.shape[2] == 4:
            return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
        return image

    def _rgb_to_lab(self, rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
        bgr = (rgb[2], rgb[1], rgb[0])
        lab = cv2.cvtColor(np.uint8([[bgr]]), cv2.COLOR_BGR2LAB)[0][0]
        return tuple(lab.astype(float))

    def _lab_to_rgb(self, lab: Tuple[float, float, float]) -> Tuple[int, int, int]:
        lab_uint8 = np.uint8([[lab]])
        bgr = cv2.cvtColor(lab_uint8, cv2.COLOR_LAB2BGR)[0][0]
        return (int(bgr[2]), int(bgr[1]), int(bgr[0]))

    def _lab_distance(self, lab1: Tuple[float, float, float], lab2: Tuple[float, float, float]) -> float:
        return sum((a - b) ** 2 for a, b in zip(lab1, lab2)) ** 0.5


def detect_background(
    colors_rgb: List[Tuple[int, int, int]],
    percentages: List[float],
    ratio_threshold: float = BACKGROUND_RATIO_THRESHOLD,
    luminance_threshold: Tuple[int, int] = (10, 245)
) -> Optional[int]:
    """
    检测是否存在大面积单一颜色背景。

    参数：
        ratio_threshold: 占比阈值（%）
        luminance_threshold: 亮度范围（0-255），若超出则视为背景（如纯白或纯黑）

    返回：背景色索引，若无则返回 None
    """
    if not colors_rgb or len(colors_rgb) != len(percentages):
        return None

    max_idx = None
    max_pct = 0

    for i, (rgb, pct) in enumerate(zip(colors_rgb, percentages)):
        if pct > max_pct:
            max_pct = pct
            max_idx = i

    if max_idx is not None and max_pct >= ratio_threshold:
        r, g, b = colors_rgb[max_idx]
        luminance = 0.299 * r + 0.587 * g + 0.114 * b

        if luminance_threshold[0] <= luminance <= luminance_threshold[1]:
            return max_idx

    return None


def analyze_and_advise(image_path: str, n_colors: int = DEFAULT_COLOR_COUNT) -> dict:
    import os
    from .color_harmony import calculate_color_harmony, generate_palette
    from .contrast_checker import ContrastChecker
    from .advice_engine import AdviceEngine
    from .image_processor import ImageProcessor
    from ..models.color_emotion import ColorEmotionAnalyzer

    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    image = ImageProcessor.load_image(image_path)
    extractor = ColorExtractor(n_colors)
    colors = extractor.extract_colors(image)

    color_rgb_list = [c.rgb for c in colors]
    percentages = [c.percentage for c in colors]

    harmony_score, harmony_type = calculate_color_harmony(color_rgb_list, percentages)

    checker = ContrastChecker()
    contrast_result = checker.check_contrast(color_rgb_list[0], color_rgb_list[1]) if len(color_rgb_list) >= 2 else {
        'ratio': 0, 'passes_aa_normal': False, 'passes_aaa_normal': False
    }

    advice_engine = AdviceEngine()
    advice = advice_engine.analyze_all_dimensions(colors, harmony_score, contrast_result)

    suggested_palette = generate_palette(colors[0].hsl[0] if colors else 0, harmony_type)

    emotion_analyzer = ColorEmotionAnalyzer()
    emotions = emotion_analyzer.analyze_emotion(color_rgb_list)

    report = _generate_report(colors, harmony_score, harmony_type, contrast_result, advice)

    return {
        'current_palette': color_rgb_list,
        'harmony_score': harmony_score,
        'harmony_type': harmony_type,
        'contrast': contrast_result.get('ratio', 0),
        'advice': advice,
        'suggested_palette': suggested_palette,
        'emotions': emotions,
        'report': report
    }


def _generate_report(colors: List[ColorInfo], harmony_score: float, harmony_type: str, contrast_result: dict, advice: List) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append("🎨 色彩分析报告")
    lines.append("=" * 60)
    lines.append("")

    lines.append("【1. 主色调与色彩结构】")
    lines.append("")
    lines.append("  | 序号 | 色值(HEX)   | 占比    | HSL |")
    lines.append("  |------|------------|---------|-----|")
    
    for i, color in enumerate(colors[:6], 1):
        h, s, l = color.hsl
        lines.append(f"  | {i}    | {color.hex}      | {color.percentage:5.1f}%  | H:{h:3d} S:{s:3d} L:{l:3d} |")
    lines.append("")
    
    if colors:
        avg_sat = sum(c.hsl[1] for c in colors[:6]) / min(len(colors), 6)
        avg_light = sum(c.hsl[2] for c in colors[:6]) / min(len(colors), 6)
        
        sat_desc = "极低" if avg_sat < 15 else "低" if avg_sat < 40 else "适中" if avg_sat < 70 else "高"
        light_desc = "偏暗" if avg_light < 40 else "适中" if avg_light < 70 else "明亮"
        
        lines.append(f"  📊 饱和度: 平均{avg_sat:.0f}% ({sat_desc})")
        lines.append(f"  📊 明度:   平均{avg_light:.0f}% ({light_desc})")
    lines.append("")

    lines.append("【2. 色彩和谐度分析】")
    lines.append(f"  和谐度得分: {harmony_score:.1f}/100 ({harmony_type})")
    
    if harmony_score >= 80:
        lines.append("  ✅ 配色和谐，视觉效果良好")
    elif harmony_score >= 60:
        lines.append("  🟡 配色基本和谐，可适当优化")
    else:
        lines.append("  ⚠️ 配色和谐度较低，建议调整色相搭配")
    lines.append("")

    if contrast_result and contrast_result.get('ratio', 0) > 0:
        ratio = contrast_result.get('ratio', 0)
        lines.append("【3. 可读性对比度】")
        lines.append(f"  主色对比度: {ratio:.1f}:1")
        
        if ratio >= 7:
            lines.append("  ✅ 对比度优秀，适合各类文本应用")
        elif ratio >= 4.5:
            lines.append("  🟡 对比度良好，满足WCAG AA标准")
        elif ratio >= 3:
            lines.append("  ⚠️ 对比度偏低，建议增加对比")
        else:
            lines.append("  🔴 对比度不足，严重影响可读性")
        lines.append("")
    else:
        lines.append("【3. 可读性对比度】")
        lines.append("  未检测对比度（需在分析时勾选对比度选项）")
        lines.append("")

    if advice:
        lines.append("【4. 改进建议】")
        lines.append("")
        
        for a in advice[:6]:
            if hasattr(a, 'suggestions') and a.suggestions:
                lines.append(f"  ▸ {a.dimension}: {a.level}")
                for s in a.suggestions[:2]:
                    lines.append(f"    • {s}")
                lines.append("")
    
    lines.append("=" * 60)
    return "\n".join(lines)
