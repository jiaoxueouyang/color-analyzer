from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum
import numpy as np


class ActionType(Enum):
    HISTOGRAM_STRETCH = "histogram_stretch"
    CLAHE = "clahe"
    S_CURVE = "s_curve"
    BRIGHTNESS_CONTRAST = "brightness_contrast"
    SATURATION = "saturation"
    HUE_SHIFT = "hue_shift"
    HIGHLIGHT_BOOST = "highlight_boost"
    SHADOW_BOOST = "shadow_boost"
    COLOR_BALANCE = "color_balance"
    UNSHARP_MASK = "unsharp_mask"
    NONE = "none"


@dataclass
class Action:
    action_type: ActionType
    params: Dict[str, Any]
    description: str
    intensity: float = 1.0


class SuggestionMapper:
    def __init__(self):
        self.action_mapping = {
            'dynamic_range_low': self._map_dynamic_range,
            'highlight_low': self._map_highlight,
            'highlight_high': self._map_highlight_reduce,
            'shadow_low': self._map_shadow,
            'shadow_high': self._map_shadow_reduce,
            'midtone_concentrated': self._map_midtone,
            'local_contrast_low': self._map_local_contrast,
            'saturation_low': self._map_saturation,
            'saturation_high': self._map_saturation_reduce,
            'contrast_low': self._map_contrast,
            'color_temperature': self._map_color_balance,
        }

    def map(self, advice_list: List, intensity: float = 1.0) -> List[Action]:
        actions = []
        for advice in advice_list:
            issue = getattr(advice, 'issue', None) or getattr(advice, 'dimension', None)
            if issue and issue in self.action_mapping:
                action = self.action_mapping[issue](advice, intensity)
                if action:
                    actions.append(action)
        return actions

    def _map_dynamic_range(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.HISTOGRAM_STRETCH,
            params={},
            description="拉伸动态范围",
            intensity=intensity
        )

    def _map_highlight(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.HIGHLIGHT_BOOST,
            params={'amount': 20 * intensity},
            description="增强高光区域",
            intensity=intensity
        )

    def _map_highlight_reduce(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.HIGHLIGHT_BOOST,
            params={'amount': -15 * intensity},
            description="减少高光区域",
            intensity=intensity
        )

    def _map_shadow(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.SHADOW_BOOST,
            params={'amount': 15 * intensity},
            description="增强阴影区域",
            intensity=intensity
        )

    def _map_shadow_reduce(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.SHADOW_BOOST,
            params={'amount': -20 * intensity},
            description="减少阴影区域",
            intensity=intensity
        )

    def _map_midtone(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.S_CURVE,
            params={'strength': 0.6 * intensity},
            description="S曲线调整增强对比度",
            intensity=intensity
        )

    def _map_local_contrast(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.CLAHE,
            params={'clip_limit': 2.0 * intensity, 'grid_size': (8, 8)},
            description="CLAHE增强局部对比度",
            intensity=intensity
        )

    def _map_saturation(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.SATURATION,
            params={'delta': 20 * intensity},
            description="提升饱和度",
            intensity=intensity
        )

    def _map_saturation_reduce(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.SATURATION,
            params={'delta': -15 * intensity},
            description="降低饱和度",
            intensity=intensity
        )

    def _map_contrast(self, advice, intensity) -> Optional[Action]:
        return Action(
            action_type=ActionType.BRIGHTNESS_CONTRAST,
            params={'alpha': 1.0 + 0.2 * intensity, 'beta': 0},
            description="增强对比度",
            intensity=intensity
        )

    def _map_color_balance(self, advice, intensity) -> Optional[Action]:
        temp = getattr(advice, 'detail', {}).get('temperature', 0)
        return Action(
            action_type=ActionType.COLOR_BALANCE,
            params={'temperature': temp * intensity},
            description="调整色温",
            intensity=intensity
        )

    def execute_action(self, image: np.ndarray, action: Action) -> np.ndarray:
        from .enhancement_engine import EnhancementEngine
        engine = EnhancementEngine()
        
        if action.action_type == ActionType.NONE or not action.params:
            return image
        elif action.action_type == ActionType.HISTOGRAM_STRETCH:
            return engine.histogram_stretch(image, **action.params)
        elif action.action_type == ActionType.CLAHE:
            valid_params = {k: v for k, v in action.params.items() if k in ['clip_limit', 'grid_size']}
            return engine.apply_clahe(image, **valid_params)
        elif action.action_type == ActionType.S_CURVE:
            return engine.apply_s_curve(image, **action.params)
        elif action.action_type == ActionType.BRIGHTNESS_CONTRAST:
            valid_params = {k: v for k, v in action.params.items() if k in ['alpha', 'beta']}
            return engine.adjust_brightness_contrast(image, **valid_params)
        elif action.action_type == ActionType.SATURATION:
            return engine.adjust_saturation(image, **action.params)
        elif action.action_type == ActionType.HIGHLIGHT_BOOST:
            valid_params = {k: v for k, v in action.params.items() if k in ['amount']}
            return engine.highlight_boost(image, **valid_params)
        elif action.action_type == ActionType.SHADOW_BOOST:
            valid_params = {k: v for k, v in action.params.items() if k in ['amount']}
            return engine.shadow_boost(image, **valid_params)
        elif action.action_type == ActionType.COLOR_BALANCE:
            return engine.adjust_color_balance(image, **action.params)
        elif action.action_type == ActionType.UNSHARP_MASK:
            return engine.unsharp_mask(image, **action.params)
        
        return image
