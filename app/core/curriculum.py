from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_curriculum() -> list[dict[str, Any]]:
    data_file = Path(__file__).resolve().parents[1] / "data" / "curriculum.json"
    with data_file.open("r", encoding="utf-8") as source:
        lessons = json.load(source)
    if len(lessons) != 65:
        raise ValueError(f"Kursda 65 dars bo'lishi kerak, topildi: {len(lessons)}")
    return lessons

