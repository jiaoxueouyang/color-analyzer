import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass

from .enhancement_engine import EnhancementEngine
from .suggestion_mapper import SuggestionMapper, Action


@dataclass
class EnhancementPlan:
    operations: List[Action]
    total_intensity: float


class AutoEnhancer:
    def __init__(self):
        self.engine = EnhancementEngine()
        self.mapper = SuggestionMapper()

    def generate_plan(
        self, 
        analysis_report: Dict, 
        intensity: float = 1.0,
        style: str = 'balanced'
    ) -> EnhancementPlan:
        operations = []
        
        if style == 'anime':
            operations.extend(self._generate_anime_plan(analysis_report, intensity))
        elif style == 'hdr':
            operations.extend(self._generate_hdr_plan(analysis_report, intensity))
        else:
            operations.extend(self._generate_balanced_plan(analysis_report, intensity))
        
        return EnhancementPlan(operations=operations, total_intensity=intensity)

    def _generate_anime_plan(self, report: Dict, intensity: float) -> List[Action]:
        from .suggestion_mapper import ActionType
        actions = []
        
        actions.append(Action(
            action_type=ActionType.CLAHE,
            params={'clip_limit': 1.5, 'grid_size': (16, 16)},
            description="CLAHE二次元风格"
        ))
        
        actions.append(Action(
            action_type=ActionType.SATURATION,
            params={'delta': 15 * intensity},
            description="适度提升饱和度"
        ))
        
        actions.append(Action(
            action_type=ActionType.UNSHARP_MASK,
            params={'sigma': 0.5, 'strength': 0.3 * intensity},
            description="轻微锐化"
        ))
        
        return actions

    def _generate_hdr_plan(self, report: Dict, intensity: float) -> List[Action]:
        from .suggestion_mapper import ActionType
        actions = []
        metrics = report.get('metrics', {})
        
        if metrics.get('dynamic_range', 200) < 180:
            actions.append(Action(
                action_type=ActionType.HISTOGRAM_STRETCH,
                params={},
                description="动态范围拉伸"
            ))
        
        if metrics.get('highlight_ratio', 15) < 10:
            actions.append(Action(
                action_type=ActionType.HIGHLIGHT_BOOST,
                params={'amount': 25 * intensity},
                description="高光增强"
            ))
        
        if metrics.get('shadow_ratio', 20) > 35:
            actions.append(Action(
                action_type=ActionType.SHADOW_BOOST,
                params={'amount': 20 * intensity},
                description="阴影增强"
            ))
        
        if metrics.get('local_contrast_improvement', 10) < 5:
            actions.append(Action(
                action_type=ActionType.CLAHE,
                params={'clip_limit': 2.5 * intensity, 'grid_size': (8, 8)},
                description="局部对比度增强"
            ))
        
        return actions

    def _generate_balanced_plan(self, report: Dict, intensity: float) -> List[Action]:
        actions = []
        
        if 'advice' in report:
            actions.extend(self.mapper.map(report['advice'], intensity))
        
        if 'hdr_suggestions' in report:
            for suggestion in report['hdr_suggestions']:
                action = self._map_hdr_suggestion(suggestion, intensity)
                if action:
                    actions.append(action)
        
        return actions

    def _map_hdr_suggestion(self, suggestion: Dict, intensity: float) -> Optional[Action]:
        from .suggestion_mapper import ActionType
        
        issue = suggestion.get('issue', '')
        action_type = suggestion.get('action', '')
        params = suggestion.get('params', {})
        
        if issue == 'highlight_low':
            return Action(
                action_type=ActionType.HIGHLIGHT_BOOST,
                params={'amount': params.get('highlight_boost', 20) * intensity},
                description=suggestion.get('description', '')
            )
        elif issue == 'highlight_high':
            return Action(
                action_type=ActionType.HIGHLIGHT_BOOST,
                params={'amount': -params.get('highlight_reduce', 15) * intensity},
                description=suggestion.get('description', '')
            )
        elif issue == 'shadow_low':
            return Action(
                action_type=ActionType.SHADOW_BOOST,
                params={'amount': params.get('shadow_boost', 15) * intensity},
                description=suggestion.get('description', '')
            )
        elif issue == 'shadow_high':
            return Action(
                action_type=ActionType.SHADOW_BOOST,
                params={'amount': -params.get('shadow_reduce', 20) * intensity},
                description=suggestion.get('description', '')
            )
        
        action_map = {
            'levels': (ActionType.HISTOGRAM_STRETCH, {}),
            's_curve': (ActionType.S_CURVE, {'strength': 0.5 * intensity}),
            'clahe': (ActionType.CLAHE, {'clip_limit': params.get('clipLimit', 2.0), 'grid_size': (params.get('tileSize', 8), params.get('tileSize', 8))}),
            'none': (ActionType.NONE, {}),
        }
        
        if action_type in action_map:
            atype, aparams = action_map[action_type]
            return Action(
                action_type=atype,
                params=aparams,
                description=suggestion.get('description', '')
            )
        
        return None

    def enhance(
        self, 
        image: np.ndarray, 
        plan: EnhancementPlan
    ) -> np.ndarray:
        result = image.copy()
        
        for action in plan.operations:
            result = self.mapper.execute_action(result, action)
        
        return result

    def enhance_from_report(
        self, 
        image: np.ndarray, 
        report: Dict, 
        intensity: float = 1.0,
        style: str = 'balanced'
    ) -> np.ndarray:
        plan = self.generate_plan(report, intensity, style)
        return self.enhance(image, plan)
