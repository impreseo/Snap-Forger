from __future__ import annotations
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageGrab

class CaptureService:
    @staticmethod
    def fullscreen() -> Image.Image:
        return ImageGrab.grab(all_screens=True)

    @staticmethod
    def region(bbox: tuple[int,int,int,int]) -> Image.Image:
        left, top, right, bottom = bbox
        if right <= left or bottom <= top:
            raise ValueError("Invalid capture region")
        return ImageGrab.grab(bbox=(left, top, right, bottom), all_screens=True)

    @staticmethod
    def filename(pattern: str, fmt: str) -> str:
        now = datetime.now()
        stem = pattern.format(date=now.strftime("%Y-%m-%d"), time=now.strftime("%H-%M-%S"), timestamp=now.strftime("%Y%m%d_%H%M%S"))
        safe = "".join(c if c.isalnum() or c in "-_. " else "_" for c in stem).strip(" .") or "SnapForge"
        ext = {"PNG":".png", "JPEG":".jpg", "JPG":".jpg", "WEBP":".webp"}.get(fmt.upper(), ".png")
        return safe + ext

    @staticmethod
    def save(image: Image.Image, directory: str | Path, pattern: str, fmt: str) -> Path:
        target_dir = Path(directory); target_dir.mkdir(parents=True, exist_ok=True)
        name = CaptureService.filename(pattern, fmt)
        target = target_dir / name
        n = 2
        while target.exists():
            target = target_dir / f"{Path(name).stem}_{n}{Path(name).suffix}"; n += 1
        save_fmt = "JPEG" if fmt.upper() in {"JPG","JPEG"} else fmt.upper()
        kwargs = {"quality": 94} if save_fmt in {"JPEG","WEBP"} else {}
        image.save(target, save_fmt, **kwargs)
        return target
