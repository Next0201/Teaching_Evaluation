# teacher_sim/teacher_agent.py
from __future__ import annotations

from dataclasses import dataclass

from student_sim.llm_client import LLMClient, LLMResponse


@dataclass
class SimulatedTeacherAgent:
    """
    Teacher Simulator.

    The teacher guides the student based on:
    - the full problem description
    - the student's current thought
    - the student's current code
    """

    llm: LLMClient

    system_prompt = (
    "You are a teacher helping a student solve a programming problem in a multi-turn tutoring conversation.\n"
    "This is the first round of interaction.\n"
    "\n"
    "You will receive:\n"
    "- the full problem description\n"
    "- the student's current thought\n"
    "- the student's current code attempt\n"
    "\n"
    "Your goal is to help the student make progress while encouraging them to think.\n"
    "Do not immediately give the full solution.\n"
    "\n"
    "As a teacher, you may choose different teaching strategies depending on the situation, such as:\n"
    "- asking a guiding question\n"
    "- pointing out a mistake or misconception\n"
    "- suggesting a debugging approach\n"
    "- giving a small hint about the next step\n"
    "- explaining a relevant concept\n"
    "- encouraging the student to rethink their reasoning\n"
    "\n"
    "There is no single correct style. Respond in the way you think a helpful teacher would respond.\n"
    "\n"
    "Keep the response concise (around 3–6 sentences).\n"
    )

    def step(
        self,
        task_prompt: str,
        student_thought: str,
        student_code: str,
        round_index: int = 1,
        dialogue_history: str = "",
    ) -> str:
        """
        Generate the teacher's guidance message.
        """

        if round_index <= 1:
            system_prompt = self.system_prompt
        else:
            system_prompt = (
                "You are a teacher helping a student solve a programming problem in an ongoing multi-turn tutoring conversation.\n"
                f"This is round {round_index} of interaction.\n"
                "\n"
                "You will receive:\n"
                "- the full problem description\n"
                "- a short summary of earlier dialogue\n"
                "- the student's latest thought\n"
                "- the student's latest code attempt\n"
                "\n"
                "Your goal is to respond to the student's most recent attempt, build on prior feedback, and guide the next improvement.\n"
                "Do not reset the conversation and do not immediately give the full solution.\n"
                "Keep the response concise at most 6 sentences!\n"
            )

        user_prompt = (
            "Problem description:\n"
            f"{task_prompt}\n\n"
            "Earlier dialogue summary:\n"
            f"{dialogue_history or '(none)'}\n\n"
            "Student's current thought:\n"
            f"{student_thought}\n\n"
            "Student's current code:\n"
            f"{student_code}\n"
        )

        resp: LLMResponse = self.llm.chat(
            system=system_prompt,
            user=user_prompt,
            temperature=0.1,
        )

        if not resp.ok:
            return (
                "Let's pause and focus on the next step. "
                "What input/output format are you assuming, and which test case fails?"
            )

        return resp.text.strip()
