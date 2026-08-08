from __future__ import annotations
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from .paths import CONFIG_FILE, DEFAULT_CAPTURE_DIR, ensure_dirs

@dataclass
class Config:
    capture_dir: str = str(DEFAULT_CAPTURE_DIR)
    filename_pattern: str = "SnapForge_{date}_{time}"
    image_format: str = "PNG"
    copy_after_capture: bool = True
    save_after_capture: bool = True
    show_capture_window: bool = True
    capture_hotkey: str = "ctrl+shift+2"
    fullscreen_hotkey: str = "ctrl+shift+3"
    textgrab_hotkey: str = "ctrl+shift+t"
    history_limit: int = 250
    start_minimized: bool = False

    @classmethod
    def load(cls) -> "Config":
        ensure_dirs()
        if not CONFIG_FILE.exists():
            return cls()
        try:
            raw = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            allowed = {k: v for k, v in raw.items() if k in cls.__dataclass_fields__}
            return cls(**allowed)
        except Exception:
            return cls()

    def save(self) -> None:
        ensure_dirs(Path(self.capture_dir))
        CONFIG_FILE.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")
