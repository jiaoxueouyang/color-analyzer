from dataclasses import dataclass
from typing import List, Tuple, Dict
from ..utils.color_utils import rgb_to_hsl, rgb_to_hsv


@dataclass
class EmotionTag:
    tag: str
    intensity: float
    keywords: List[str]


EMOTION_RULES = {
    'warm': {'hue_range': (0, 60), 'keywords': ['温暖', '活力', '热情']},
    'cool': {'hue_range': (180, 300), 'keywords': ['冷静', '专业', '沉稳']},
    'vibrant': {'saturation_min': 70, 'keywords': ['鲜艳', '活泼', '张扬']},
    'muted': {'saturation_max': 40, 'keywords': ['沉稳', '优雅', '低调']},
    'bright': {'lightness_min': 70, 'keywords': ['明亮', '欢快', '希望']},
    'dark': {'lightness_max': 30, 'keywords': ['深沉', '神秘', '高级']},
    'natural': {'hue_range': (60, 150), 'saturation_range': (30, 80), 'lightness_range': (30, 70), 'keywords': ['自然', '和谐', '舒适']},
    'professional': {'hue_range': (200, 280), 'saturation_max': 50, 'keywords': ['专业', '商务', '可靠']},
}


class ColorEmotionAnalyzer:
    def analyze_emotion(self, colors: List[Tuple[int, int, int]]) -> List[EmotionTag]:
        if not colors:
            return []

        all_emotions: Dict[str, List[float]] = {}

        for rgb in colors:
            hsl = rgb_to_hsl(rgb)
            hsv = rgb_to_hsv(rgb)
            h, s, l = hsl
            _, sv, v = hsv

            for emotion, rule in EMOTION_RULES.items():
                score = self._calculate_emotion_score(emotion, rule, h, s, l, sv, v)
                if score > 0:
                    if emotion not in all_emotions:
                        all_emotions[emotion] = []
                    all_emotions[emotion].append(score)

        result = []
        for emotion, scores in all_emotions.items():
            avg_score = sum(scores) / len(scores)
            keywords = EMOTION_RULES[emotion]['keywords']
            result.append(EmotionTag(tag=emotion, intensity=avg_score, keywords=keywords))

        result.sort(key=lambda x: x.intensity, reverse=True)
        return result

    def _calculate_emotion_score(self, emotion: str, rule: Dict, h: int, s: int, l: int, sv: int, v: int) -> float:
        score = 0.0

        if 'hue_range' in rule:
            h_min, h_max = rule['hue_range']
            if h_min <= h <= h_max:
                score += 0.5
            elif emotion == 'natural' and h > 60 and h < 150:
                score += 0.3

        if 'saturation_min' in rule:
            if s >= rule['saturation_min']:
                score += 0.4

        if 'saturation_max' in rule:
            if s <= rule['saturation_max']:
                score += 0.4

        if 'saturation_range' in rule:
            s_min, s_max = rule['saturation_range']
            if s_min <= s <= s_max:
                score += 0.3

        if 'lightness_min' in rule:
            if l >= rule['lightness_min']:
                score += 0.4

        if 'lightness_max' in rule:
            if l <= rule['lightness_max']:
                score += 0.4

        if 'lightness_range' in rule:
            l_min, l_max = rule['lightness_range']
            if l_min <= l <= l_max:
                score += 0.3

        return min(score, 1.0)
