from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Any, List, Optional

@dataclass
class StepResult:
    stage: int
    receptivity: int
    action: str
    #p_ctx: Dict[str, float]
    p_profile: Dict[str, float]
    p_final: Dict[str, float]
    code: str  # utterance or code
    thought: str
