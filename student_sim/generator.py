# student_sim/generator.py
from __future__ import annotations
from typing import Optional, List, Dict, Any, Tuple

from .llm_client import LLMClient
from .profile import StudentProfile
from .state import LearningStage
from .actions import StudentAction
from .prompt_builder import (
    build_student_followup_thought_code_prompt,
    build_student_thought_code_prompt,
)
from .utils import split_thought_and_code

class ResponseGenerator:
    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm

    def generate(
        self,
        profile: StudentProfile,
        stage: LearningStage,
        action: StudentAction,
        teacher_msg: str,
        task_prompt: Optional[str],
        history: List[Dict[str, Any]],
        multi_turn: bool = False,
    ) -> Tuple[str, str, str]:
        if not task_prompt:
            raise ValueError("task_prompt is required for thought+code output.")

        if self.llm is None or not self.llm.is_available():
            raw = "[THOUGHT]\n(LLM 不可用)\n[CODE]\n" + self._fallback_code()
            thought, code = split_thought_and_code(raw)
            return thought, code, raw

        if multi_turn and history:
            system, user = build_student_followup_thought_code_prompt(
                profile=profile,
                stage=stage,
                action=action,
                teacher_msg=teacher_msg,
                task_prompt=task_prompt,
                history=history,
            )
        else:
            system, user = build_student_thought_code_prompt(
                profile=profile,
                stage=stage,
                action=action,
                teacher_msg=teacher_msg,
                task_prompt=task_prompt,
                history=history,
            )

        resp = self.llm.chat(system=system, user=user)

        raw = resp.text if (resp.ok and resp.text) else ""
        thought, code = split_thought_and_code(raw)

        if not code.strip():
            code = self._fallback_code()

        return thought, code, raw

    def _fallback_code(self) -> str:
        return (
            "import sys\n\n"
            "def solve():\n"
            "    _ = sys.stdin.read()\n"
            "    return\n\n"
            "if __name__ == '__main__':\n"
            "    solve()\n"
        )
