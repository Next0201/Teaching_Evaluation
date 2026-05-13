from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

@dataclass
class StudentProfile:
    persona: str
    motivation: str
    personality: str = "neutral"       # anxious/introvert/etc
    beliefs: Optional[str] = None
    receptivity: int = 3               # 1..5
