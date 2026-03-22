import cv2
import numpy as np
from typing import List, Dict, Tuple
from ..config import (
    HDR_HIGHLIGHT_THRESHOLD,
    HDR_SHADOW_THRESHOLD,
    HDR_HIGHLIGHT_LOW_RATIO,
    HDR_HIGHLIGHT_HIGH_RATIO,
    HDR_SHADOW_LOW_RATIO,
    HDR_SHADOW_HIGH_RATIO,
    HDR_MIDTONE_HIGH_RATIO,
    HDR_DYNAMIC_RANGE_LOW
)


def analyze_hdr(image_bgr: np.ndarray) -> Dict:
    """
    分析图像亮度特性，生成 HDR 增强建议。

    返回：
    {
        'metrics': {
            'dynamic_range': float,
            'highlight_ratio': float,
            'shadow_ratio': float,
            'midtone_ratio': float,
            'mean_luminance': float,
            'std_luminance': float,
            'local_contrast_improvement': float
        },
        'suggestions': List[dict]
    }
    """
    lab = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2LAB)
    luminance = lab[:, :, 0].astype(np.float32)

    min_l = np.min(luminance)
    max_l = np.max(luminance)
    dynamic_range = max_l - min_l

    mean_luminance = np.mean(luminance)
    std_luminance = np.std(luminance)

    total_pixels = luminance.size
    highlight_pixels = np.sum(luminance > HDR_HIGHLIGHT_THRESHOLD)
    shadow_pixels = np.sum(luminance < HDR_SHADOW_THRESHOLD)
    midtone_pixels = np.sum((luminance >= 80) & (luminance <= 180))

    highlight_ratio = (highlight_pixels / total_pixels) * 100
    shadow_ratio = (shadow_pixels / total_pixels) * 100
    midtone_ratio = (midtone_pixels / total_pixels) * 100

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    lab_enhanced = lab.copy()
    lab_enhanced[:, :, 0] = clahe.apply(lab[:, :, 0])
    enhanced_luminance = lab_enhanced[:, :, 0].astype(np.float32)
    enhanced_std = np.std(enhanced_luminance)
    local_contrast_improvement = enhanced_std - std_luminance

    suggestions = []

    if dynamic_range < HDR_DYNAMIC_RANGE_LOW:
        suggestions.append({
            'issue': 'dynamic_range_low',
            'description': f'动态范围较窄 ({dynamic_range:.0f})，画面对比度不足',
            'action': 'levels',
            'params': {'black_point': 0, 'white_point': 255}
        })

    if highlight_ratio < HDR_HIGHLIGHT_LOW_RATIO:
        suggestions.append({
            'issue': 'highlight_low',
            'description': f'高光区域不足 ({highlight_ratio:.1f}%)，画面偏暗沉',
            'action': 'curves',
            'params': {'highlight_boost': 20}
        })
    elif highlight_ratio > HDR_HIGHLIGHT_HIGH_RATIO:
        suggestions.append({
            'issue': 'highlight_high',
            'description': f'高光区域过多 ({highlight_ratio:.1f}%)，存在过曝风险',
            'action': 'curves',
            'params': {'highlight_reduce': 15}
        })

    if shadow_ratio < HDR_SHADOW_LOW_RATIO:
        suggestions.append({
            'issue': 'shadow_low',
            'description': f'阴影区域不足 ({shadow_ratio:.1f}%)，画面缺乏层次',
            'action': 'curves',
            'params': {'shadow_boost': 15}
        })
    elif shadow_ratio > HDR_SHADOW_HIGH_RATIO:
        suggestions.append({
            'issue': 'shadow_high',
            'description': f'阴影区域过多 ({shadow_ratio:.1f}%)，画面偏暗',
            'action': 'curves',
            'params': {'shadow_reduce': 20}
        })

    if midtone_ratio > HDR_MIDTONE_HIGH_RATIO:
        suggestions.append({
            'issue': 'midtone_concentrated',
            'description': f'画面集中在中间调 ({midtone_ratio:.1f}%)，对比度不足',
            'action': 's_curve',
            'params': {}
        })

    if local_contrast_improvement < 5:
        suggestions.append({
            'issue': 'local_contrast_low',
            'description': '局部对比度较低，可使用 CLAHE 增强',
            'action': 'clahe',
            'params': {'clipLimit': 2.0, 'tileSize': 8}
        })

    if not suggestions:
        suggestions.append({
            'issue': 'good',
            'description': 'HDR 特性良好，无需调整',
            'action': 'none',
            'params': {}
        })

    return {
        'metrics': {
            'dynamic_range': round(dynamic_range, 1),
            'highlight_ratio': round(highlight_ratio, 2),
            'shadow_ratio': round(shadow_ratio, 2),
            'midtone_ratio': round(midtone_ratio, 2),
            'mean_luminance': round(mean_luminance, 1),
            'std_luminance': round(std_luminance, 1),
            'local_contrast_improvement': round(local_contrast_improvement, 2)
        },
        'suggestions': suggestions
    }


def generate_hdr_report(image_bgr: np.ndarray, colors=None) -> str:
    """
    返回格式化的专业 HDR 文本报告。
    """
    result = analyze_hdr(image_bgr)
    metrics = result['metrics']
    suggestions = result['suggestions']

    def get_status_icon(value, low_thresh, high_thresh, reverse=False):
        if reverse:
            if value > high_thresh:
                return "🔴"
            elif value < low_thresh:
                return "🟢"
            return "🟡"
        else:
            if value < low_thresh:
                return "🔴"
            elif value > high_thresh:
                return "🟢"
            return "🟡"

    def get_brightness_desc(mean_l):
        if mean_l < 80:
            return "整体偏暗，接近欠曝状态"
        elif mean_l < 150:
            return "亮度适中，画面通透"
        else:
            return "整体偏亮，画面明亮"

    def get_harmony_summary(colors, metrics):
        if not colors:
            return "色彩分析数据不可用"
        
        avg_saturation = sum(c.hsl[1] for c in colors[:6]) / min(len(colors), 6) if colors else 0
        avg_lightness = sum(c.hsl[2] for c in colors[:6]) / min(len(colors), 6) if colors else 0
        
        if avg_saturation < 15:
            return f"画面发灰，平均饱和度仅{avg_saturation:.0f}%，视觉冲击力不足"
        elif avg_saturation < 40:
            return f"饱和度适中，平均{avg_saturation:.0f}%，画面色彩温和"
        else:
            return f"色彩饱和，平均{avg_saturation:.0f}%，视觉冲击力强"

    lines = []
    lines.append("=" * 60)
    lines.append("🌟 色彩与HDR效果综合分析报告")
    lines.append("=" * 60)
    lines.append("")

    lines.append("【1. 视觉摘要】")
    summary_parts = []
    
    highlight_ratio = metrics.get('highlight_ratio', 0)
    shadow_ratio = metrics.get('shadow_ratio', 0)
    mean_lum = metrics.get('mean_luminance', 0)
    
    if shadow_ratio > 40:
        summary_parts.append(f"阴影区域占比{shadow_ratio:.1f}%")
    if highlight_ratio < 10:
        summary_parts.append(f"高光区域仅占{highlight_ratio:.1f}%")
    if mean_lum < 100:
        summary_parts.append("画面整体偏暗")
    
    if colors:
        avg_sat = sum(c.hsl[1] for c in colors[:6]) / min(len(colors), 6)
        if avg_sat < 15:
            summary_parts.append("色彩饱和度偏低")
    
    if summary_parts:
        lines.append(f"  当前画面{'；'.join(summary_parts)}。")
        lines.append(f"  {get_brightness_desc(mean_lum)}。")
    else:
        lines.append(f"  画面亮度分布均匀，{get_brightness_desc(mean_lum)}。")
    lines.append("")

    lines.append("【2. HDR效果量化指标】")
    lines.append("")
    lines.append("  | 指标                    | 数值      | 状态 | 解读 |")
    lines.append("  |------------------------|----------|------|------|")
    
    dynamic_range = metrics.get('dynamic_range', 0)
    dr_status = "✅" if dynamic_range >= 180 else "🟡"
    lines.append(f"  | 动态范围（最大亮度差） | {dynamic_range:.1f}    | {dr_status} | 理论充足，分布需优化 |")
    
    mean_l = metrics.get('mean_luminance', 0)
    ml_status = get_status_icon(mean_l, 100, 150)
    lines.append(f"  | 平均亮度               | {mean_l:.1f}    | {ml_status} | {'偏低，欠曝' if mean_l < 100 else '适中' if mean_l < 150 else '偏高'} |")
    
    std_l = metrics.get('std_luminance', 0)
    std_status = get_status_icon(std_l, 40, 70)
    lines.append(f"  | 亮度标准差             | {std_l:.1f}    | {std_status} | {'明暗变化不足' if std_l < 40 else '中等层次' if std_l < 70 else '对比强烈'} |")
    
    hl_ratio = metrics.get('highlight_ratio', 0)
    hl_status = get_status_icon(hl_ratio, 10, 20)
    lines.append(f"  | 高光区域占比(L>200)   | {hl_ratio:.1f}%   | {hl_status} | {'严重不足' if hl_ratio < 8 else '适中' if hl_ratio < 20 else '过多'} |")
    
    mt_ratio = metrics.get('midtone_ratio', 0)
    mt_status = get_status_icon(mt_ratio, 50, 70)
    lines.append(f"  | 中间调占比(80≤L≤180) | {mt_ratio:.1f}%   | {mt_status} | {'偏少' if mt_ratio < 50 else '适中' if mt_ratio < 70 else '过多'} |")
    
    sh_ratio = metrics.get('shadow_ratio', 0)
    sh_status = get_status_icon(sh_ratio, 20, 40, reverse=True)
    lines.append(f"  | 阴影区域占比(L<55)   | {sh_ratio:.1f}%   | {sh_status} | {'过多，死黑' if sh_ratio > 35 else '适中' if sh_ratio > 15 else '不足'} |")
    
    lc_imp = metrics.get('local_contrast_improvement', 0)
    lc_status = get_status_icon(lc_imp, 5, 8)
    lines.append(f"  | 局部对比度(CLAHE提升) | {lc_imp:.1f}    | {lc_status} | {'较弱，发糊' if lc_imp < 5 else '中等' if lc_imp < 8 else '细节丰富'} |")
    lines.append("")

    lines.append("【3. 优化建议】")
    lines.append("")
    
    has_suggestions = False
    for i, suggestion in enumerate(suggestions[:5], 1):
        if suggestion.get('issue') == 'good':
            continue
        has_suggestions = True
        lines.append(f"  {i}. {suggestion.get('description', '')}")
    
    if not has_suggestions:
        lines.append("  HDR效果良好，无需调整")
    lines.append("")
    
    lines.append("【4. 优化优先级】")
    lines.append("")
    
    priorities = []
    if hl_ratio < 10:
        priorities.append("🔴 高: 增加高光区域比例 (目标≥15%)")
    if sh_ratio > 35:
        priorities.append("🔴 高: 压缩阴影区域 (目标≤35%)")
    if lc_imp < 5:
        priorities.append("🔴 高: 提升局部对比度 (目标≥6.0)")
    
    if colors:
        avg_sat = sum(c.hsl[1] for c in colors[:6]) / min(len(colors), 6)
        if avg_sat < 30:
            priorities.append("🟡 中: 引入高饱和点缀色 (目标>60%)")
    
    for p in priorities:
        lines.append(f"  {p}")
    
    if not priorities:
        lines.append("  ✅ 所有指标处于良好范围")
    lines.append("")
    
    lines.append("=" * 60)
    lines.append("报告生成完成")
    lines.append("=" * 60)
    
    return "\n".join(lines)


def apply_hdr_adjustment(image_bgr: np.ndarray, action: str, params: Dict) -> np.ndarray:
    """
    根据建议应用 HDR 调整。

    参数:
        action: 'levels', 'curves', 's_curve', 'clahe', 'none'
        params: 调整参数

    返回调整后的图像 (BGR 格式)
    """
    result = image_bgr.copy()

    if action == 'levels':
        result = cv2.normalize(result, None, 0, 255, cv2.NORM_MINMAX)

    elif action == 'curves':
        curve_type = params.get('type', 'linear')
        if curve_type == 'gamma':
            gamma = params.get('gamma', 1.0)
            result = np.power(result / 255.0, gamma) * 255
            result = np.clip(result, 0, 255).astype(np.uint8)

    elif action == 's_curve':
        lab = cv2.cvtColor(result, cv2.COLOR_BGR2LAB)
        l = lab[:, :, 0].astype(np.float32)
        l = l / 255.0
        l = np.power(l, 0.8) * 255
        l = np.clip(l, 0, 255).astype(np.uint8)
        lab[:, :, 0] = l
        result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    elif action == 'clahe':
        clip_limit = params.get('clipLimit', 2.0)
        tile_size = params.get('tileSize', 8)
        clahe = cv2.createCLAHE(clipLimit=clipLimit, tileGridSize=(tile_size, tile_size))
        lab = cv2.cvtColor(result, cv2.COLOR_BGR2LAB)
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        result = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

    return result
