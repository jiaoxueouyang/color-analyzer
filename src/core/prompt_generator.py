from typing import List, Dict, Optional
from dataclasses import dataclass


POSITIVE_TEMPLATES = {
    'dynamic_range': "high dynamic range, balanced exposure, well-lit",
    'highlight_low': "increased highlight area, bright accents",
    'highlight_high': "controlled highlights, no overexposure, detailed highlights",
    'shadow_low': "visible shadow detail, rich shadow tones",
    'shadow_high': "reduced shadow area, no crushed blacks",
    'midtone_concentrated': "enhanced midtone contrast, balanced tonal range",
    'local_contrast_low': "enhanced local contrast, CLAHE texture, crisp details",
    'saturation_low': "slight color vibrance, rich midtones",
    'saturation_high': "vibrant colors, high saturation, bold color palette",
    'lightness_low': "brighter tones, lifted shadows",
    'lightness_high': "deep shadows, cinematic mood",
    'warm_cold_imbalance': "balanced warm and cool tones",
    'harmony_low': "harmonious color palette, cohesive composition",
    'contrast_low': "strong contrast, dramatic lighting",
    'general': "professional color grading, clean composition, filmic quality"
}

NEGATIVE_TEMPLATES = {
    'underexposed': "underexposed, dark image",
    'overexposed': "overexposed, washed out, blown highlights",
    'low_contrast': "low contrast, flat lighting",
    'shadow_crushed': "murky shadows, dead black areas, crushed blacks",
    'low_saturation': "dull colors, low saturation, desaturated, pale colors",
    'high_saturation': "oversaturated, neon colors, garish",
    'no_highlights': "no highlights, flat dynamic range",
    'hazy': "hazy, blurry texture, low clarity, mushy details",
    'cold_tint': "cold tint only, blue cast, cool tones only",
    'warm_tint': "warm tint only, orange cast, hot tones only",
    'unbalanced': "unbalanced composition, clashing colors",
    'grainy': "noisy, grainy, high ISO noise",
    'general': "bad quality, blurry, low resolution, worst quality"
}


@dataclass
class PromptResult:
    positive_prompt: str
    negative_prompt: str
    has_adjustments: bool


def analyze_conditions(
    colors: List,
    harmony_score: float,
    contrast_result: Dict,
    hdr_metrics: Dict
) -> Dict[str, bool]:
    conditions = {
        'dynamic_range_low': False,
        'highlight_low': False,
        'highlight_high': False,
        'shadow_low': False,
        'shadow_high': False,
        'midtone_concentrated': False,
        'local_contrast_low': False,
        'saturation_low': False,
        'saturation_high': False,
        'lightness_low': False,
        'lightness_high': False,
        'warm_cold_imbalance': False,
        'harmony_low': False,
        'contrast_low': False,
        'underexposed': False,
        'overexposed': False
    }
    
    if colors:
        avg_saturation = sum(c.hsl[1] for c in colors[:6]) / min(len(colors), 6) if colors else 0
        avg_lightness = sum(c.hsl[2] for c in colors[:6]) / min(len(colors), 6) if colors else 0
        
        conditions['saturation_low'] = avg_saturation < 25
        conditions['saturation_high'] = avg_saturation > 70
        conditions['lightness_low'] = avg_lightness < 35
        conditions['lightness_high'] = avg_lightness > 75
    
    if harmony_score < 50:
        conditions['harmony_low'] = True
    
    if contrast_result:
        ratio = contrast_result.get('ratio', 0)
        conditions['contrast_low'] = ratio < 4.5 if ratio > 0 else False
    
    if hdr_metrics:
        metrics = hdr_metrics.get('metrics', {}) if isinstance(hdr_metrics, dict) else hdr_metrics
        
        dynamic_range = metrics.get('dynamic_range', 0)
        conditions['dynamic_range_low'] = dynamic_range < 180
        
        highlight_ratio = metrics.get('highlight_ratio', 0)
        conditions['highlight_low'] = highlight_ratio < 8
        conditions['highlight_high'] = highlight_ratio > 20
        
        shadow_ratio = metrics.get('shadow_ratio', 0)
        conditions['shadow_low'] = shadow_ratio < 10
        conditions['shadow_high'] = shadow_ratio > 35
        
        midtone_ratio = metrics.get('midtone_ratio', 0)
        conditions['midtone_concentrated'] = midtone_ratio > 70
        
        mean_luminance = metrics.get('mean_luminance', 128)
        conditions['underexposed'] = mean_luminance < 80
        conditions['overexposed'] = mean_luminance > 200
        
        local_contrast = metrics.get('local_contrast_improvement', 10)
        conditions['local_contrast_low'] = local_contrast < 5
    
    return conditions


def generate_prompts(
    colors: List = None,
    harmony_score: float = 0,
    harmony_type: str = "",
    contrast_result: Dict = None,
    hdr_metrics: Dict = None,
    warm_cold_score: float = 0
) -> PromptResult:
    if contrast_result is None:
        contrast_result = {}
    if hdr_metrics is None:
        hdr_metrics = {}
    
    conditions = analyze_conditions(colors, harmony_score, contrast_result, hdr_metrics)
    
    positive_parts = []
    negative_parts = []
    
    if conditions['dynamic_range_low'] or conditions['underexposed']:
        positive_parts.append(POSITIVE_TEMPLATES['dynamic_range'])
        negative_parts.append(NEGATIVE_TEMPLATES['underexposed'])
    
    if conditions['highlight_low']:
        positive_parts.append(POSITIVE_TEMPLATES['highlight_low'])
        negative_parts.append(NEGATIVE_TEMPLATES['no_highlights'])
    elif conditions['highlight_high']:
        positive_parts.append(POSITIVE_TEMPLATES['highlight_high'])
        negative_parts.append(NEGATIVE_TEMPLATES['overexposed'])
    
    if conditions['shadow_low']:
        positive_parts.append(POSITIVE_TEMPLATES['shadow_low'])
    elif conditions['shadow_high']:
        positive_parts.append(POSITIVE_TEMPLATES['shadow_high'])
        negative_parts.append(NEGATIVE_TEMPLATES['shadow_crushed'])
    
    if conditions['midtone_concentrated']:
        positive_parts.append("expanded tonal range, balanced histogram")
    
    if conditions['local_contrast_low']:
        positive_parts.append(POSITIVE_TEMPLATES['local_contrast_low'])
        negative_parts.append(NEGATIVE_TEMPLATES['hazy'])
    
    if conditions['saturation_low']:
        positive_parts.append(POSITIVE_TEMPLATES['saturation_low'])
        negative_parts.append(NEGATIVE_TEMPLATES['low_saturation'])
    elif conditions['saturation_high']:
        positive_parts.append(POSITIVE_TEMPLATES['saturation_high'])
        negative_parts.append(NEGATIVE_TEMPLATES['high_saturation'])
    
    if conditions['lightness_low']:
        positive_parts.append(POSITIVE_TEMPLATES['lightness_low'])
    elif conditions['lightness_high']:
        positive_parts.append(POSITIVE_TEMPLATES['lightness_high'])
    
    if conditions['contrast_low']:
        positive_parts.append(POSITIVE_TEMPLATES['contrast_low'])
        negative_parts.append(NEGATIVE_TEMPLATES['low_contrast'])
    
    if conditions['harmony_low']:
        positive_parts.append(POSITIVE_TEMPLATES['harmony_low'])
        negative_parts.append(NEGATIVE_TEMPLATES['unbalanced'])
    
    if warm_cold_score > 0.3:
        positive_parts.append("warm color accents")
        negative_parts.append(NEGATIVE_TEMPLATES['cold_tint'])
    elif warm_cold_score < -0.3:
        positive_parts.append("cool color accents")
        negative_parts.append(NEGATIVE_TEMPLATES['warm_tint'])
    
    if positive_parts:
        positive_parts.append(POSITIVE_TEMPLATES['general'])
    else:
        positive_parts = [POSITIVE_TEMPLATES['general']]
    
    if not negative_parts:
        negative_parts = [NEGATIVE_TEMPLATES['general']]
    else:
        negative_parts.append(NEGATIVE_TEMPLATES['general'])
    
    positive_prompt = ", ".join(positive_parts)
    negative_prompt = ", ".join(negative_parts)
    
    has_adjustments = any([
        conditions['highlight_low'], conditions['highlight_high'],
        conditions['shadow_low'], conditions['shadow_high'],
        conditions['local_contrast_low'], conditions['saturation_low'],
        conditions['saturation_high'], conditions['contrast_low'],
        conditions['underexposed'], conditions['overexposed']
    ])
    
    return PromptResult(
        positive_prompt=positive_prompt,
        negative_prompt=negative_prompt,
        has_adjustments=has_adjustments
    )


def generate_prompt_report(
    colors: List = None,
    harmony_score: float = 0,
    harmony_type: str = "",
    contrast_result: Dict = None,
    hdr_metrics: Dict = None,
    warm_cold_score: float = 0
) -> str:
    result = generate_prompts(colors, harmony_score, harmony_type, contrast_result, hdr_metrics, warm_cold_score)
    
    lines = []
    lines.append("")
    lines.append("=" * 60)
    lines.append("📝 AI绘画提示词（基于分析结果生成）")
    lines.append("=" * 60)
    lines.append("")
    
    if result.has_adjustments:
        lines.append("【正向提示词】（推荐使用）")
        lines.append(f"  {result.positive_prompt}")
        lines.append("")
        lines.append("【反向提示词】（建议排除）")
        lines.append(f"  {result.negative_prompt}")
    else:
        lines.append("【提示词】")
        lines.append("  图像分析结果良好，无需特殊调整")
        lines.append(f"  {result.positive_prompt}")
    
    lines.append("")
    lines.append("=" * 60)
    
    return "\n".join(lines)


def get_quick_prompts(hdr_metrics: Dict = None) -> Dict[str, str]:
    if hdr_metrics is None:
        hdr_metrics = {}
    
    metrics = hdr_metrics.get('metrics', {}) if isinstance(hdr_metrics, dict) else hdr_metrics
    
    quick_prompts = {}
    
    highlight_ratio = metrics.get('highlight_ratio', 15)
    shadow_ratio = metrics.get('shadow_ratio', 20)
    local_contrast = metrics.get('local_contrast_improvement', 10)
    mean_lum = metrics.get('mean_luminance', 128)
    
    if highlight_ratio < 10:
        quick_prompts['highlight'] = "bright highlights, light areas"
    elif highlight_ratio > 20:
        quick_prompts['highlight'] = "controlled highlights"
    
    if shadow_ratio > 30:
        quick_prompts['shadow'] = "lifted shadows, no crushed blacks"
    elif shadow_ratio < 10:
        quick_prompts['shadow'] = "deep shadows, rich blacks"
    
    if local_contrast < 5:
        quick_prompts['clarity'] = "enhanced clarity, crisp details"
    
    if mean_lum < 80:
        quick_prompts['exposure'] = "bright exposure, well-lit"
    elif mean_lum > 180:
        quick_prompts['exposure'] = "dark moody atmosphere"
    
    return quick_prompts
