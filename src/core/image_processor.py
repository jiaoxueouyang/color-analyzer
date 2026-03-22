import cv2
import numpy as np
from PIL import Image
import os


class ImageProcessor:
    @staticmethod
    def load_image(path: str) -> np.ndarray:
        if not os.path.exists(path):
            raise FileNotFoundError(f"Image not found: {path}")

        file_bytes = np.fromfile(path, dtype=np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"Failed to load image: {path}")

        return image

    @staticmethod
    def load_image_pil(path: str) -> Image.Image:
        return Image.open(path)

    @staticmethod
    def save_image(image: np.ndarray, path: str) -> bool:
        ext = os.path.splitext(path)[1].lower()
        param = [int(cv2.IMWRITE_JPEG_QUALITY), 95]
        if ext == '.png':
            param = [int(cv2.IMWRITE_PNG_COMPRESSION), 3]
        success, encoded_image = cv2.imencode(ext, image, param)
        if success:
            encoded_image.tofile(path)
            return True
        return False

    @staticmethod
    def resize_image(image: np.ndarray, max_width: int = 800, max_height: int = 600) -> np.ndarray:
        height, width = image.shape[:2]

        if width <= max_width and height <= max_height:
            return image

        scale = min(max_width / width, max_height / height)
        new_width = int(width * scale)
        new_height = int(height * scale)

        return cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)

    @staticmethod
    def create_thumbnail(image: np.ndarray, size: tuple = (150, 150)) -> np.ndarray:
        return cv2.resize(image, size, interpolation=cv2.INTER_AREA)

    @staticmethod
    def get_image_info(path: str) -> dict:
        image = Image.open(path)
        return {
            'width': image.width,
            'height': image.height,
            'format': image.format,
            'mode': image.mode
        }

    @staticmethod
    def convert_to_rgb(image: np.ndarray) -> np.ndarray:
        if len(image.shape) == 2:
            return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        if image.shape[2] == 4:
            return cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
        return image

    @staticmethod
    def crop_center(image: np.ndarray, crop_width: int, crop_height: int) -> np.ndarray:
        height, width = image.shape[:2]
        start_x = max(0, (width - crop_width) // 2)
        start_y = max(0, (height - crop_height) // 2)
        return image[start_y:start_y + crop_height, start_x:start_x + crop_width]
