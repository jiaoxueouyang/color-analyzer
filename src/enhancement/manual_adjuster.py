import cv2
import numpy as np
from typing import Dict, Optional, Callable
from dataclasses import dataclass, field

from .enhancement_engine import EnhancementEngine


@dataclass
class AdjustmentParams:
    brightness: float = 0
    contrast: float = 1.0
    saturation: float = 0
    hue: float = 0
    highlight: float = 0
    shadow: float = 0
    sharpness: float = 0
    temperature: float = 0


class ManualAdjuster:
    def __init__(self):
        self.engine = EnhancementEngine()
        self.current_params = AdjustmentParams()
        self.preview_scale = 0.5

    def adjust(
        self, 
        image: np.ndarray, 
        params: AdjustmentParams,
        preview: bool = False
    ) -> np.ndarray:
        if preview:
            h, w = image.shape[:2]
            preview_img = cv2.resize(image, (int(w * self.preview_scale), int(h * self.preview_scale)))
        else:
            preview_img = image.copy()
        
        result = preview_img
        
        if params.brightness != 0 or params.contrast != 1.0:
            beta = int(params.brightness)
            alpha = params.contrast
            result = self.engine.adjust_brightness_contrast(result, alpha, beta)
        
        if params.saturation != 0:
            result = self.engine.adjust_saturation(result, params.saturation)
        
        if params.hue != 0:
            result = self.engine.adjust_hue(result, params.hue)
        
        if params.highlight != 0:
            result = self.engine.highlight_boost(result, params.highlight)
        
        if params.shadow != 0:
            result = self.engine.shadow_boost(result, params.shadow)
        
        if params.sharpness > 0:
            result = self.engine.unsharp_mask(result, sigma=0.5, strength=params.sharpness)
        
        if params.temperature != 0:
            result = self.engine.adjust_color_balance(result, params.temperature)
        
        return result

    def adjust_realtime(
        self,
        image: np.ndarray,
        callback: Callable[[np.ndarray], None],
        params: AdjustmentParams
    ):
        result = self.adjust(image, params, preview=True)
        callback(result)

    def apply_to_full_image(
        self, 
        original: np.ndarray, 
        params: AdjustmentParams
    ) -> np.ndarray:
        return self.adjust(original, params, preview=False)

    def reset(self) -> AdjustmentParams:
        self.current_params = AdjustmentParams()
        return self.current_params

    def get_params(self) -> AdjustmentParams:
        return self.current_params

    def set_params(self, params: AdjustmentParams):
        self.current_params = params

    def to_dict(self, params: AdjustmentParams) -> Dict:
        return {
            'brightness': params.brightness,
            'contrast': params.contrast,
            'saturation': params.saturation,
            'hue': params.hue,
            'highlight': params.highlight,
            'shadow': params.shadow,
            'sharpness': params.sharpness,
            'temperature': params.temperature,
        }

    def from_dict(self, data: Dict) -> AdjustmentParams:
        return AdjustmentParams(
            brightness=data.get('brightness', 0),
            contrast=data.get('contrast', 1.0),
            saturation=data.get('saturation', 0),
            hue=data.get('hue', 0),
            highlight=data.get('highlight', 0),
            shadow=data.get('shadow', 0),
            sharpness=data.get('sharpness', 0),
            temperature=data.get('temperature', 0),
        )
