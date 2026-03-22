from typing import List, Dict, Tuple
from dataclasses import dataclass


@dataclass
class Suggestion:
    priority: str
    dimension: str
    message: str
    reason: str


class SuggestionEngine:
    def generate_suggestions(self, analysis_result: Dict) -> List[Suggestion]:
        suggestions = []

        harmony_score = analysis_result.get('harmony_score', 0)
        if harmony_score < 50:
            suggestions.append(Suggestion(
                priority='high',
                dimension='和谐度',
                message='建议使用互补色或三角色配色方案',
                reason='当前和谐度评分较低，建议调整色相搭配'
            ))
        elif harmony_score < 70:
            suggestions.append(Suggestion(
                priority='medium',
                dimension='和谐度',
                message='可尝试微调色相角度',
                reason='和谐度有提升空间'
            ))

        colors = analysis_result.get('colors', [])
        if len(colors) >= 2:
            saturations = [c.hsl[1] for c in colors]
            saturation_diff = max(saturations) - min(saturations)
            if saturation_diff > 60:
                suggestions.append(Suggestion(
                    priority='medium',
                    dimension='饱和度',
                    message='平衡饱和度差异',
                    reason='饱和度差异较大，可能影响视觉统一性'
                ))

        if len(colors) < 3:
            suggestions.append(Suggestion(
                priority='low',
                dimension='颜色数量',
                message='可适当增加配色层次',
                reason='颜色数量较少，可以增加配色丰富度'
            ))

        hues = [c.hsl[0] for c in colors]
        if len(hues) >= 2:
            hue_diffs = [abs(hues[i] - hues[j]) for i in range(len(hues)) for j in range(i+1, len(hues))]
            avg_diff = sum(hue_diffs) / len(hue_diffs)
            if avg_diff < 20:
                suggestions.append(Suggestion(
                    priority='low',
                    dimension='色彩多样性',
                    message='增加色相变化',
                    reason='色相过于接近，建议增加变化'
                ))

        contrast_ratio = analysis_result.get('contrast', {}).get('ratio', 0)
        if contrast_ratio < 4.5:
            suggestions.append(Suggestion(
                priority='high',
                dimension='对比度',
                message='提高文字与背景对比度',
                reason='对比度不足，影响可读性'
            ))

        return sorted(suggestions, key=lambda x: {'high': 3, 'medium': 2, 'low': 1}[x.priority], reverse=True)

    def get_quick_tips(self, harmony_type: str) -> List[str]:
        tips_map = {
            '互补色': [
                '使用主色和辅色的对比创造视觉冲击',
                '避免两个颜色面积相等',
                '可加入中性色平衡画面'
            ],
            '三角色': [
                '三个颜色形成等边三角形色相环',
                '适合活泼年轻的风格',
                '注意色彩平衡，避免喧宾夺主'
            ],
            '分裂互补': [
                '一个主色搭配两个邻近色的互补色',
                '比互补色更柔和',
                '适合需要和谐但不失活力的设计'
            ],
            '类似色': [
                '相邻色相搭配，自然和谐',
                '适合营造宁静舒适的氛围',
                '注意明度和饱和度的变化'
            ],
            '单色系': [
                '同一色相的不同明度饱和度变化',
                '最安全不容易出错的选择',
                '通过明暗对比创造层次感'
            ],
            '不和谐': [
                '尝试互补色搭配',
                '使用三角色或类似色',
                '可加入中性色过渡'
            ]
        }
        return tips_map.get(harmony_type, ['尝试不同的配色方案'])
