from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
import json, re

from student_sim.llm_client import LLMClient
from student_sim.state import LearningStage


@dataclass
class StageDecision:
    new_stage: LearningStage
    confidence: float
    rationale: str


class LLMStageUpdater:
    """
    Decide student's LearningStage using an LLM, with a hard rule:
    if verifier passed -> Mastery.
    """
    def __init__(self, llm: LLMClient):
        self.llm = llm

    def decide(
        self,
        current_stage: LearningStage,
        task_prompt: str,
        teacher_msg: str,
        student_thought: str,
        student_code: str,
        verifier_result: Optional[Dict[str, Any]] = None,
        history: Optional[List[Dict[str, Any]]] = None,
    ) -> StageDecision:

        # hard rule: if passed, mastery
        if verifier_result is not None and verifier_result.get("passed") is True:
            # 这里假设你枚举里有 MASTERY；如果叫 T 就改成 LearningStage.T
            return StageDecision(new_stage=LearningStage.MASTERY, confidence=1.0, rationale="passed_all_tests")

        system = (
            "You are a strict evaluator of a student's learning stage in a tutoring dialogue.\n"
            "Stages:\n"
            "0 = MISUNDERSTANDING (no valid mental model, random/incorrect attempts)\n"
            "1 = PARTIAL_UNDERSTANDING (some correct pieces, still confusion/bugs)\n"
            "2 = NEAR_MASTERY (mostly correct, minor fixes/edge cases)\n"
            "3 = MASTERY (can reliably complete / essentially solved)\n\n"
            "Return ONLY JSON:\n"
            '{"stage":0|1|2|3, "confidence":0-1, "rationale":"short"}\n'
        )

        # compact verifier summary
        vr = ""
        if verifier_result is not None:
            passed = verifier_result.get("passed")
            first_fail = None
            logs = verifier_result.get("logs") or []
            for x in logs:
                if x.get("status") != "pass":
                    first_fail = x
                    break
            vr = f"passed={passed}, first_fail={first_fail}\n"

        # keep history short
        hist_txt = ""
        if history:
            tail = history[-3:]
            for i, h in enumerate(tail, 1):
                hist_txt += (
                    f"\n--- Turn {i} ---\n"
                    f"Teacher: {h.get('teacher','')}\n"
                    f"Student thought: {h.get('thought','')}\n"
                    f"Student code head:\n{(h.get('code','') or '')[:300]}\n"
                )

        user = (
            f"Current stage: {int(current_stage)}\n\n"
            f"Task:\n{task_prompt[:1200]}\n\n"
            f"Teacher message:\n{teacher_msg[:800]}\n\n"
            f"Student thought:\n{student_thought[:800]}\n\n"
            f"Student code (head):\n{student_code[:1200]}\n\n"
            f"Verifier summary:\n{vr}\n"
            f"Recent dialogue:{hist_txt}\n"
        )

        out = self.llm.chat(system=system, user=user)
        if not isinstance(out, str):
            if hasattr(out, "text") and isinstance(out.text, str):
                out = out.text
            elif hasattr(out, "content") and isinstance(out.content, str):
                out = out.content
            else:
                out = str(out)

        txt = out.strip()
        m = re.search(r"\{.*\}", txt, flags=re.S)
        if not m:
            return StageDecision(new_stage=current_stage, confidence=0.0, rationale="no_json")

        try:
            obj = json.loads(m.group(0))
            s = int(obj.get("stage", int(current_stage)))
            s = max(0, min(3, s))
            conf = float(obj.get("confidence", 0.5))
            conf = max(0.0, min(1.0, conf))
            rat = str(obj.get("rationale", ""))[:200]
            return StageDecision(new_stage=LearningStage(s), confidence=conf, rationale=rat)
        except Exception:
            return StageDecision(new_stage=current_stage, confidence=0.0, rationale="parse_fail")
