from typing import Dict, Optional
from student_sim.actions import StudentAction
from student_sim.state import LearningStage
from student_sim.llm_client import LLMClient
from student_sim.utils import parse_action_distribution


class ActionPolicy:
    def __init__(self, llm: Optional[LLMClient] = None):
        self.llm = llm

    def contextual_prior(
        self,
        teacher_msg: str,
        task_prompt: Optional[str],
        stage: LearningStage,
        receptivity: int,
    ) -> Dict[StudentAction, float]:
        """
        Use LLM to estimate a context-aware action distribution.
        Returns {} if LLM is not available.
        """
        if self.llm is None or not self.llm.is_available():
            return {}

        system = (
            "You are a student behavior policy.\n"
            "Given the teacher message and student state, "
            "return ONLY a JSON object mapping action to probability.\n"
            "Valid actions are:\n"
            + ", ".join([a.value for a in StudentAction])
        )

        user = (
            f"Teacher message:\n{teacher_msg}\n\n"
            f"Learning stage: {int(stage)}\n"
            f"Receptivity: {receptivity}\n\n"
        )

        if task_prompt:
            user += f"Task prompt:\n{task_prompt[:800]}\n\n"

        text = self.llm.chat(system=system, user=user)

        return parse_action_distribution(text)
