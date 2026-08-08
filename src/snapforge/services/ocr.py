from __future__ import annotations
from PIL import Image

class OCRResult:
    def __init__(self, text: str = "", provider: str = "Unavailable", error: str = ""):
        self.text, self.provider, self.error = text, provider, error

class OCRService:
    _engine = None

    @classmethod
    def status(cls) -> tuple[bool, str]:
        try:
            import rapidocr_onnxruntime  # noqa: F401
            return True, "RapidOCR (offline)"
        except Exception:
            return False, "Offline OCR component not installed in this source environment"

    @classmethod
    def extract(cls, image: Image.Image) -> OCRResult:
        try:
            import numpy as np
            from rapidocr_onnxruntime import RapidOCR
            if cls._engine is None:
                cls._engine = RapidOCR()
            result, _ = cls._engine(np.array(image.convert("RGB")))
            if not result:
                return OCRResult("", "RapidOCR (offline)")
            text = "\n".join(str(item[1]) for item in result if len(item) > 1)
            return OCRResult(text.strip(), "RapidOCR (offline)")
        except Exception as exc:
            return OCRResult(error=f"OCR engine unavailable: {exc}")
