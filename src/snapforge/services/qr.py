from __future__ import annotations
from PIL import Image

class QRService:
    @staticmethod
    def status() -> tuple[bool, str]:
        try:
            import cv2; return True, "OpenCV QR detector"
        except Exception: return False, "Optional QR engine not installed"

    @staticmethod
    def decode(image: Image.Image) -> str:
        try:
            import cv2
            import numpy as np
            arr = np.array(image.convert("RGB"))
            value, _, _ = cv2.QRCodeDetector().detectAndDecode(arr)
            return value.strip()
        except Exception: return ""
