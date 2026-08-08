from __future__ import annotations
import os
from pathlib import Path

APP_DIR = Path(os.getenv("LOCALAPPDATA", Path.home() / ".local" / "share")) / "SnapForge"
CONFIG_FILE = APP_DIR / "config.json"
HISTORY_FILE = APP_DIR / "history.json"
LOG_FILE = APP_DIR / "snapforge.log"
DEFAULT_CAPTURE_DIR = Path.home() / "Pictures" / "SnapForge"

def ensure_dirs(capture_dir: Path | None = None) -> None:
    APP_DIR.mkdir(parents=True, exist_ok=True)
    (capture_dir or DEFAULT_CAPTURE_DIR).mkdir(parents=True, exist_ok=True)
