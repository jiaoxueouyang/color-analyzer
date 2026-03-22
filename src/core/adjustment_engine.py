import cv2
import numpy as np
from typing import Tuple
from ..config import MIN_ADJUSTMENT, MAX_ADJUSTMENT


class AdjustmentEngine:
    def adjust_saturation(self, image: np.ndarray, amount: int) -> np.ndarray:
        amount = max(MIN_ADJUSTMENT, min(MAX_ADJUSTMENT, amount))
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)

        if amount > 0:
            scale = 1 + (amount / 100)
            hsv[:, :, 1] = np.clip(hsv[:, :, 1] * scale, 0, 255)
        elif amount < 0:
            scale = 1 + (amount / 100)
            hsv[:, :, 1] = np.clip(hsv[:, :, 1] * scale, 0, 255)

        hsv[:, :, 1] = np.clip(hsv[:, :, 1], 0, 255)
        hsv = hsv.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    def adjust_lightness(self, image: np.ndarray, amount: int) -> np.ndarray:
        amount = max(MIN_ADJUSTMENT, min(MAX_ADJUSTMENT, amount))
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)

        offset = (amount / 100) * 255
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] + offset, 0, 255)
        hsv = hsv.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    def adjust_all(self, image: np.ndarray, saturation: int = 0, lightness: int = 0) -> np.ndarray:
        result = image.copy()

        if saturation != 0:
            result = self.adjust_saturation(result, saturation)

        if lightness != 0:
            result = self.adjust_lightness(result, lightness)

        return result

    def adjust_hue(self, image: np.ndarray, amount: int) -> np.ndarray:
        amount = max(MIN_ADJUSTMENT, min(MAX_ADJUSTMENT, amount))
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)

        hsv[:, :, 0] = (hsv[:, :, 0] + (amount / 100) * 180) % 180
        hsv = hsv.astype(np.uint8)
        return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

    def adjust_contrast(self, image: np.ndarray, amount: int) -> np.ndarray:
        amount = max(MIN_ADJUSTMENT, min(MAX_ADJUSTMENT, amount))
        factor = (259 * (amount + 255)) / (255 * (259 - amount))
        return np.clip(image.astype(np.float32) * factor, 0, 255).astype(np.uint8)

    def adjust_temperature(self, image: np.ndarray, amount: int) -> np.ndarray:
        amount = max(MIN_ADJUSTMENT, min(MAX_ADJUSTMENT, amount))
        result = image.copy()

        if amount > 0:
            result[:, :, 0] = np.clip(result[:, :, 0] - int(amount * 2.55), 0, 255)
            result[:, :, 2] = np.clip(result[:, :, 2] + int(amount * 2.55), 0, 255)
        elif amount < 0:
            result[:, :, 0] = np.clip(result[:, :, 0] - int(amount * 2.55), 0, 255)
            result[:, :, 2] = np.clip(result[:, :, 2] + int(amount * 2.55), 0, 255)

        return result
