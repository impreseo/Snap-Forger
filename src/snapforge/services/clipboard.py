from __future__ import annotations
import io
import os
import time
from PIL import Image

class ClipboardService:
    @staticmethod
    def copy_image(image: Image.Image) -> bool:
        if os.name != "nt":
            return False
        try:
            import ctypes
            from ctypes import wintypes

            output = io.BytesIO()
            image.convert("RGB").save(output, "BMP")
            data = output.getvalue()[14:]  # CF_DIB excludes the BMP file header.

            user32 = ctypes.WinDLL("user32", use_last_error=True)
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            CF_DIB = 8
            GMEM_MOVEABLE = 0x0002

            user32.OpenClipboard.argtypes = [wintypes.HWND]
            user32.OpenClipboard.restype = wintypes.BOOL
            user32.EmptyClipboard.restype = wintypes.BOOL
            user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
            user32.SetClipboardData.restype = wintypes.HANDLE
            user32.CloseClipboard.restype = wintypes.BOOL
            kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
            kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]

            opened = False
            for _ in range(8):
                if user32.OpenClipboard(None):
                    opened = True
                    break
                time.sleep(0.04)
            if not opened:
                return False

            hmem = None
            try:
                if not user32.EmptyClipboard():
                    return False
                hmem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
                if not hmem:
                    return False
                ptr = kernel32.GlobalLock(hmem)
                if not ptr:
                    kernel32.GlobalFree(hmem)
                    return False
                ctypes.memmove(ptr, data, len(data))
                kernel32.GlobalUnlock(hmem)
                if not user32.SetClipboardData(CF_DIB, hmem):
                    kernel32.GlobalFree(hmem)
                    return False
                # Clipboard owns hmem after successful SetClipboardData.
                hmem = None
                return True
            finally:
                user32.CloseClipboard()
                if hmem:
                    kernel32.GlobalFree(hmem)
        except Exception:
            return False
