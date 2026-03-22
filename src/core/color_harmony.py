import numpy as np
from typing import List, Tuple
from ..utils.color_utils import rgb_to_hsv
from ..config import (
    HARMONY_SATURATION_PENALTY,
    HARMONY_VALUE_PENALTY,
    HARMONY_IDEAL_DIFFS,
    HARMONY_GAUSSIAN_SIGMA
)


def calculate_color_harmony(
    colors: List[Tuple[int, int, int]],
    percentages: List[float]
) -> Tuple[float, str]:
    if not colors or len(colors) < 2:
        return 40.0, "不和谐"

    hsv_colors = [rgb_to_hsv(c) for c in colors]
    return weighted_harmony_score(hsv_colors, percentages)


def weighted_harmony_score(
    hsv_colors: List[Tuple[int, int, int]],
    percentages: List[float]
) -> Tuple[float, str]:
    if len(hsv_colors) < 2:
        return 40.0, "不和谐"

    hues = [c[0] for c in hsv_colors]
    total_pct = sum(percentages)
    normalized_pcts = [p / total_pct for p in percentages]

    hue_diffs = []
    for i in range(len(hues)):
        for j in range(i + 1, len(hues)):
            diff = abs(hues[i] - hues[j])
            if diff > 180:
                diff = 360 - diff
            hue_diffs.append((diff, normalized_pcts[i], normalized_pcts[j]))

    best_harmony = _find_best_harmony_type(hue_diffs)
    score = best_harmony['score']

    if len(hsv_colors) > 2:
        avg_saturation = sum(hsv_colors[i][1] * normalized_pcts[i] for i in range(len(hsv_colors)))
        if avg_saturation < 30:
            score -= 10

    score = max(0, min(100, score))
    return round(score, 1), best_harmony['type']


def _find_best_harmony_type(hue_diffs: List[Tuple[float, float, float]]) -> dict:
    if not hue_diffs:
        return {'type': '不和谐', 'score': 40}

    weighted_diffs = []
    for diff, pct1, pct2 in hue_diffs:
        weight = pct1 * pct2
        weighted_diffs.append((diff, weight))

    avg_diff = sum(d * w for d, w in weighted_diffs) / sum(w for _, w in weighted_diffs) if weighted_diffs else 0

    harmony_types = [
        {'type': '互补色', 'target': 180, 'tolerance': 20, 'base_score': 90},
        {'type': '三角色', 'target': 120, 'tolerance': 20, 'base_score': 85},
        {'type': '分裂互补', 'target': 150, 'tolerance': 20, 'base_score': 82},
        {'type': '类似色', 'target': 30, 'tolerance': 30, 'base_score': 87},
        {'type': '单色系', 'target': 0, 'tolerance': 15, 'base_score': 85},
    ]

    best = {'type': '不和谐', 'score': 40}
    for ht in harmony_types:
        diff_from_target = abs(avg_diff - ht['target'])
        if diff_from_target <= ht['tolerance']:
            score = ht['base_score'] - (diff_from_target / ht['tolerance']) * 10
            if score > best['score']:
                best = {'type': ht['type'], 'score': round(score, 1)}

    return best


def generate_palette(base_hue: int, palette_type: str = 'complementary') -> List[Tuple[int, int, int]]:
    from ..utils.color_utils import hsv_to_rgb

    palettes = {
        'complementary': [0, 180],
        'triadic': [0, 120, 240],
        'split-complementary': [0, 150, 210],
        'analogous': [-30, 0, 30],
        'monochromatic': [0, 0, 0],
    }

    hue_offsets = palettes.get(palette_type, [0, 180])
    palette = []

    for offset in hue_offsets:
        new_hue = (base_hue + offset) % 360
        if palette_type == 'monochromatic':
            saturation = 50 + offset // 10
            lightness = 50 + offset // 5
            hsv = (new_hue, min(100, saturation), min(100, lightness))
        else:
            hsv = (new_hue, 70, 60)
        palette.append(hsv_to_rgb(hsv))

    return palette


def detect_harmony_type(hues: List[int]) -> str:
    if len(hues) < 2:
        return "不和谐"

    diffs = []
    for i in range(len(hues)):
        for j in range(i + 1, len(hues)):
            diff = abs(hues[i] - hues[j])
            if diff > 180:
                diff = 360 - diff
            diffs.append(diff)

    avg_diff = sum(diffs) / len(diffs)

    if avg_diff <= 15:
        return "单色系"
    elif 20 <= avg_diff <= 60:
        return "类似色"
    elif 100 <= avg_diff <= 140:
        return "三角色"
    elif 160 <= avg_diff <= 200:
        return "互补色"
    elif 140 <= avg_diff <= 160:
        return "分裂互补"
    else:
        return "不和谐"


def _continuous_hue_score(diff: float) -> float:
    """
    diff: 色相角最短弧长（0-180°）
    返回：0-100 的连续评分，在理想差值（0°, 60°, 120°, 180°）处达到峰值。
    """
    scores = [100 * np.exp(-((diff - ideal) ** 2) / (2 * HARMONY_GAUSSIAN_SIGMA ** 2)) for ideal in HARMONY_IDEAL_DIFFS]
    return max(scores)


def _saturation_penalty(sat1: int, sat2: int) -> float:
    diff = abs(sat1 - sat2)
    if diff < 10 or diff > 50:
        return 0.7
    return 1.0


def _value_penalty(val1: int, val2: int) -> float:
    diff = abs(val1 - val2)
    if diff < 20:
        return 0.8
    return 1.0


def evaluate_warm_cold_balance(hsv_colors: List[Tuple[int, int, int]], percentages: List[float]) -> float:
    """
    计算冷暖平衡得分（-1 到 1，0 表示平衡）。
    暖色：Hue 0-60° 或 300-360°（权重 +1）
    冷色：Hue 180-300°（权重 -1）
    中性：Hue 60-180°（权重 0）
    返回加权平均的冷暖倾向值。
    """
    if not hsv_colors or not percentages:
        return 0.0

    total_pct = sum(percentages)
    if total_pct == 0:
        return 0.0

    warm_cold_score = 0.0

    for hsv, pct in zip(hsv_colors, percentages):
        hue = hsv[0]
        weight = pct / total_pct

        if (0 <= hue <= 60) or (300 <= hue <= 360):
            warm_cold_score += 1.0 * weight
        elif 180 <= hue <= 300:
            warm_cold_score -= 1.0 * weight

    return round(warm_cold_score, 3)
