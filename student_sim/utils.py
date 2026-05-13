from __future__ import annotations
from typing import Dict, TypeVar, List
import random
import re
import json
from typing import Any

T = TypeVar("T")

def normalize(dist: Dict[T, float]) -> Dict[T, float]:
    s = sum(max(0.0, v) for v in dist.values())
    if s <= 0:
        n = len(dist)
        if n == 0:
            return {}
        return {k: 1.0 / n for k in dist}
    return {k: max(0.0, v) / s for k, v in dist.items()}

def merge_average(a: Dict[T, float], b: Dict[T, float]) -> Dict[T, float]:
    keys = set(a.keys()) | set(b.keys())
    merged = {k: 0.5 * a.get(k, 0.0) + 0.5 * b.get(k, 0.0) for k in keys}
    return normalize(merged)

def sample_from1(dist: Dict[T, float], rng: random.Random) -> T:
    items = list(dist.items())
    keys = [k for k, _ in items]
    weights = [w for _, w in items]
    return rng.choices(keys, weights=weights, k=1)[0]

def sample_from(dist: Dict[T, float], seed: int) -> T:
    keys = list(dist.keys())

    if not keys:
        raise ValueError("Empty action distribution")

    idx = seed % len(keys)

    return keys[idx]

def strip_code_fences(code: str) -> str:
    if not isinstance(code, str):
        return code
    s = code.strip()
    if s.startswith("```"):
        lines = s.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()
    return s


def split_thought_and_code(raw: str):
    text = (raw or "").strip()
    m = re.search(r"\[THOUGHT\](.*)\[CODE\](.*)", text, flags=re.S)
    if m:
        thought = m.group(1).strip()
        code = strip_code_fences(m.group(2).strip())
        return thought, code

    blocks = re.findall(r"```(?:python)?\s*(.*?)```", text, flags=re.S | re.I)
    if blocks:
        return text, blocks[-1].strip()

    if ("def " in text) or ("if __name__" in text):
        return "", text

    return text, ""

def parse_action_distribution(text: str) -> Dict[StudentAction, float]:
    """
    Parse LLM output -> {StudentAction: prob}.
    Accepts:
    - pure JSON object
    - JSON wrapped in markdown fences
    - text containing an embedded JSON object
    Ignores unknown keys, normalizes probabilities.
    """
    if not text:
        return {}

    t = strip_code_fences(text)

    obj: Dict[str, Any] | None = None
    # Try direct JSON
    try:
        obj = json.loads(t)
    except Exception:
        # Try embedded JSON
        js = extract_first_json_object(t)
        if js:
            try:
                obj = json.loads(js)
            except Exception:
                obj = None

    if not isinstance(obj, dict):
        return {}

    out: Dict[StudentAction, float] = {}
    for k, v in obj.items():
        # k should be action string like "guess"
        try:
            a = StudentAction(k)
        except Exception:
            continue
        try:
            out[a] = float(v)
        except Exception:
            continue

    return normalize(out)

def parse_action_distribution(text) -> Dict[Any, float]:
    """
    Parse LLM output into a distribution over StudentAction.

    Accepts:
    - str
    - LLMResponse-like objects (with .text / .content / .message)

    Output:
    - Dict[StudentAction, float], normalized
    - {} if parsing fails
    """
    if text is None:
        return {}

    # -------- compatibility: LLMResponse -> str --------
    if not isinstance(text, str):
        if hasattr(text, "text") and isinstance(text.text, str):
            text = text.text
        elif hasattr(text, "content") and isinstance(text.content, str):
            text = text.content
        elif hasattr(text, "message") and isinstance(text.message, str):
            text = text.message
        else:
            text = str(text)

    if not text.strip():
        return {}

    # local import to avoid circular dependency
    try:
        from student_sim.actions import StudentAction
    except Exception:
        return {}

    # -------- helpers --------
    def _extract_first_json_object(s: str) -> str:
        s = strip_code_fences(s)
        start = s.find("{")
        end = s.rfind("}")
        if start >= 0 and end > start:
            return s[start:end + 1]
        return ""

    # -------- parse JSON --------
    import json

    s = strip_code_fences(text).strip()
    obj = None

    # 1) try direct JSON
    try:
        obj = json.loads(s)
    except Exception:
        # 2) try embedded JSON
        js = _extract_first_json_object(s)
        if js:
            try:
                obj = json.loads(js)
            except Exception:
                obj = None

    if not isinstance(obj, dict):
        return {}

    # -------- convert to StudentAction distribution --------
    dist: Dict[StudentAction, float] = {}
    for k, v in obj.items():
        try:
            action = StudentAction(str(k))
        except Exception:
            continue
        try:
            dist[action] = float(v)
        except Exception:
            continue

    # -------- normalize using your existing helper --------
    return normalize(dist)

