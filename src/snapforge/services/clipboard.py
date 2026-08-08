from __future__ import annotations
import io, os, subprocess, tempfile
from PIL import Image

class ClipboardService:
    @staticmethod
    def copy_image(image: Image.Image) -> bool:
        if os.name != "nt": return False
        try:
            output = io.BytesIO(); image.convert("RGB").save(output, "BMP")
            data = output.getvalue()[14:]
            import ctypes
            CF_DIB = 8; GMEM_MOVEABLE = 0x0002
            user32 = ctypes.windll.user32; kernel32 = ctypes.windll.kernel32
            if not user32.OpenClipboard(None): return False
            try:
                user32.EmptyClipboard(); h = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data)); ptr = kernel32.GlobalLock(h)
                ctypes.memmove(ptr, data, len(data)); kernel32.GlobalUnlock(h)
                user32.SetClipboardData(CF_DIB, h)
            finally: user32.CloseClipboard()
            return True
        except Exception: return False
