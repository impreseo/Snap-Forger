from __future__ import annotations
import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from .paths import HISTORY_FILE, ensure_dirs

@dataclass
class CaptureRecord:
    path: str
    created_at: str
    width: int
    height: int
    mode: str
    ocr_text: str = ""

class HistoryStore:
    def __init__(self, limit: int = 250):
        self.limit = max(10, limit)
        ensure_dirs()

    def load(self) -> list[CaptureRecord]:
        if not HISTORY_FILE.exists(): return []
        try:
            rows = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
            return [CaptureRecord(**r) for r in rows if isinstance(r, dict)]
        except Exception:
            return []

    def add(self, record: CaptureRecord) -> None:
        items = self.load()
        items.insert(0, record)
        items = items[: self.limit]
        HISTORY_FILE.write_text(json.dumps([asdict(i) for i in items], indent=2), encoding="utf-8")

    def update_ocr(self, path: str, text: str) -> None:
        items = self.load()
        for item in items:
            if item.path == path:
                item.ocr_text = text
                break
        HISTORY_FILE.write_text(json.dumps([asdict(i) for i in items], indent=2), encoding="utf-8")

    def prune_missing(self) -> int:
        items = self.load(); kept = [i for i in items if Path(i.path).exists()]
        HISTORY_FILE.write_text(json.dumps([asdict(i) for i in kept], indent=2), encoding="utf-8")
        return len(items) - len(kept)
