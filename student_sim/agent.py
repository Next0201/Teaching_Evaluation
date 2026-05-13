from __future__ import annotations
from typing import Optional, Dict, Any, List
import random

from .profile import StudentProfile
from .state import LearningStage
from .actions import StudentAction
from .types import StepResult
from .priors import profile_prior
from .policy import ActionPolicy
from .generator import ResponseGenerator
from .utils import merge_average, sample_from
from student_sim.utils import split_thought_and_code

class SimulatedStudentAgent:
    def __init__(
        self,
        profile: StudentProfile,
        stage: LearningStage = LearningStage.MISUNDERSTANDING,
        seed: int = 0,
        action_policy: Optional[ActionPolicy] = None,
        generator: Optional[ResponseGenerator] = None,
    ):
        self.profile = profile
        self.stage = stage
        self.rng = seed
        self.action_policy = action_policy or ActionPolicy(llm=None)
        self.generator = generator or ResponseGenerator(llm=None)
        self.history: List[Dict[str, Any]] = []


    def step(
        self,
        teacher_msg: str,
        task_prompt: str,
        output_mode: str = "thought_code",
        forced_action=None,
        multi_turn: bool = False,
    ):
        # 1. action distributions
        p_prof = profile_prior(self.stage, self.profile.receptivity)
        #p_ctx = self.action_policy.contextual_prior(
        #    teacher_msg,
        #   task_prompt,
        #    self.stage,
        #    self.profile.receptivity,
        #)
        # p_final = merge_average(p_ctx, p_prof) if p_ctx else p_prof
        p_final = p_prof
        if forced_action is not None:
            action = forced_action

        # 2. LLM generation (raw text)
        thought, code, raw = self.generator.generate(
            profile=self.profile,
            stage=self.stage,
            action=action,
            teacher_msg=teacher_msg,
            task_prompt=task_prompt,
            history=self.history,
            multi_turn=multi_turn,
        )

        # 4. Update history
        self.history.append({
            "teacher": teacher_msg,
            "action": action.value,
            "thought": thought,
            "code": code,
            "stage": int(self.stage),
        })

        # 5. (可选) stage transition —— 现在先不自动跳
        # self.stage = self.stage

        # 6. Return structured result
        return StepResult(
            action=action,
            stage=self.stage,
            receptivity=self.profile.receptivity,
            thought=thought,
            code=code,
            p_profile=p_prof,
            #p_ctx=p_ctx,
            p_final=p_final,
        )

    def update_stage(
        self,
        stage_updater,
        teacher_msg: str,
        task_prompt: str,
        student_thought: str,
        student_code: str,
        verifier_result: Optional[Dict[str, Any]] = None,
    ):
        dec = stage_updater.decide(
            current_stage=self.stage,
            task_prompt=task_prompt or "",
            teacher_msg=teacher_msg or "",
            student_thought=student_thought or "",
            student_code=student_code or "",
            verifier_result=verifier_result,
            history=self.history,
        )
        self.stage = dec.new_stage
        return dec
