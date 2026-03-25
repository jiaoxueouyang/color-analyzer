import cv2
import numpy as np
from typing import Tuple, Optional, List
from dataclasses import dataclass


@dataclass
class EnhancementResult:
    image: np.ndarray
    operations: List[str]
    params: dict


class EnhancementEngine:
    def __init__(self):
        pass

    def adjust_brightness_contrast(
        self, 
        image: np.ndarray, 
        alpha: float = 1.0, 
        beta: int = 0
    ) -> np.ndarray:
        return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)

    def histogram_stretch(
        self, 
        image: np.ndarray, 
        in_min: Optional[int] = None, 
        in_max: Optional[int] = None,
        out_min: int = 0, 
        out_max: int = 255
    ) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        
        if in_min is None:
            in_min = int(np.min(gray))
        if in_max is None:
            in_max = int(np.max(gray))
        
        if in_max == in_min:
            return image
        
        result = np.clip(
            (gray.astype(np.float32) - in_min) * (out_max - out_min) / (in_max - in_min) + out_min,
            0, 255
        ).astype(np.uint8)
        
        if len(image.shape) == 3:
            result = cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)
        
        return result

    def apply_clahe(
        self, 
        image: np.ndarray, 
        clip_limit: float = 2.0, 
        grid_size: Tuple[int, int] = (8, 8)
    ) -> np.ndarray:
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=grid_size)
        
        if len(image.shape) == 3:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            lab[:, :, 0] = clahe.apply(lab[:, :, 0])
            return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        else:
            return clahe.apply(image)

    def apply_s_curve(
        self, 
        image: np.ndarray, 
        strength: float = 1.0
    ) -> np.ndarray:
        if len(image.shape) == 3:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l = lab[:, :, 0].astype(np.float32) / 255.0
            l = l + strength * l * (1 - l) * (1 - 4 * (l - 0.5) ** 2)
            l = np.clip(l * 255, 0, 255).astype(np.uint8)
            lab[:, :, 0] = l
            return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        else:
            l = image.astype(np.float32) / 255.0
            l = l + strength * l * (1 - l) * (1 - 4 * (l - 0.5) ** 2)
            return np.clip(l * 255, 0, 255).astype(np.uint8)

    def adjust_hue(
        self, 
        image: np.ndarray, 
        delta_hue: float
    ) -> np.ndarray:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 0] = (hsv[:, :, 0] + delta_hue) % 180
        hsv = np.clip(hsv, 0, 255).astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    def adjust_saturation(
        self, 
        image: np.ndarray, 
        delta_sat: float
    ) -> np.ndarray:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] + delta_sat * 2.55, 0, 255)
        hsv = hsv.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    def adjust_color_balance(
        self, 
        image: np.ndarray, 
        temperature: float
    ) -> np.ndarray:
        result = image.copy().astype(np.float32)
        result[:, :, 2] = np.clip(result[:, :, 2] + temperature, 0, 255)
        result[:, :, 0] = np.clip(result[:, :, 0] - temperature, 0, 255)
        return result.astype(np.uint8)

    def unsharp_mask(
        self, 
        image: np.ndarray, 
        sigma: float = 1.0, 
        strength: float = 1.0
    ) -> np.ndarray:
        blurred = cv2.GaussianBlur(image, (0, 0), sigma)
        return cv2.addWeighted(image, 1 + strength, blurred, -strength, 0)

    def highlight_boost(
        self, 
        image: np.ndarray, 
        amount: float = 20
    ) -> np.ndarray:
        if len(image.shape) == 3:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l = lab[:, :, 0].astype(np.float32)
            mask = (l > 180).astype(np.float32)
            l = np.clip(l + amount * mask, 0, 255)
            lab[:, :, 0] = l.astype(np.uint8)
            return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        return image

    def shadow_boost(
        self, 
        image: np.ndarray, 
        amount: float = 15
    ) -> np.ndarray:
        if len(image.shape) == 3:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l = lab[:, :, 0].astype(np.float32)
            mask = (l < 80).astype(np.float32)
            l = np.clip(l + amount * mask, 0, 255)
            lab[:, :, 0] = l.astype(np.uint8)
            return cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        return image

    def apply_preset(
        self, 
        image: np.ndarray, 
        preset: str, 
        intensity: float = 1.0
    ) -> np.ndarray:
        presets = {
            'vivid': lambda: self.adjust_saturation(image, 30 * intensity),
            'soft': lambda: self.adjust_brightness_contrast(image, 0.9, 10),
            'high_contrast': lambda: self.apply_s_curve(image, 0.8 * intensity),
            'hdr_like': lambda: self.apply_clahe(image, 2.5 * intensity),
            'anime': lambda: self._anime_enhance(image, intensity),
        }
        
        if preset in presets:
            return presets[preset]()
        return image

    def _anime_enhance(self, image: np.ndarray, intensity: float) -> np.ndarray:
        result = image.copy()
        result = self.apply_clahe(result, clip_limit=1.5, grid_size=(16, 16))
        result = self.adjust_saturation(result, 15 * intensity)
        result = self.unsharp_mask(result, sigma=0.5, strength=0.3 * intensity)
        return result
