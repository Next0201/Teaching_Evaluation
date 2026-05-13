from __future__ import annotations
from typing import Dict
from .actions import StudentAction
from .state import LearningStage
from .utils import normalize

def profile_prior1(stage: LearningStage, receptivity: int) -> Dict[StudentAction, float]:
    r = max(1, min(5, int(receptivity)))

    if stage == LearningStage.MISUNDERSTANDING:
        base = {
            StudentAction.AVOID: 0.25,
            StudentAction.GUESS: 0.25,
            StudentAction.WRONG_REASONING: 0.25,
            StudentAction.CONFUSION: 0.15,
            StudentAction.OVERCONFIDENT: 0.10,
        }
        if r <= 2:
            base[StudentAction.AVOID] += 0.10
            base[StudentAction.CONFUSION] += 0.05
        if r >= 4:
            base[StudentAction.CLARIFICATION_REQUEST] = 0.15
        return normalize(base)

    if stage == LearningStage.PARTIAL:
        base = {
            StudentAction.CLARIFICATION_REQUEST: 0.25,
            StudentAction.HESITATE: 0.20,
            StudentAction.MIXED_REASONING: 0.25,
            StudentAction.SELF_CORRECTION_ATTEMPT: 0.20,
            StudentAction.WRONG_REASONING: 0.10,
        }
        if r <= 2:
            base[StudentAction.HESITATE] += 0.10
            base[StudentAction.WRONG_REASONING] += 0.05
        if r >= 4:
            base[StudentAction.SELF_CORRECTION_ATTEMPT] += 0.10
        return normalize(base)

    if stage == LearningStage.NEAR_MASTERY:
        base = {
            StudentAction.EXPLAIN_BACK: 0.30,
            StudentAction.PLAN_NEXT_STEP: 0.25,
            StudentAction.DOUBLE_CHECK: 0.25,
            StudentAction.EXTENSION_QUESTION: 0.15,
            StudentAction.SELF_CORRECTION_ATTEMPT: 0.05,
        }
        if r <= 2:
            base[StudentAction.DOUBLE_CHECK] += 0.05
        if r >= 4:
            base[StudentAction.EXTENSION_QUESTION] += 0.05
        return normalize(base)

    # mastery: normally terminal
    return normalize({StudentAction.EXPLAIN_BACK: 0.5, StudentAction.DOUBLE_CHECK: 0.5})

def profile_prior(stage: LearningStage, receptivity: int) -> Dict[StudentAction, float]:
    r = max(1, min(5, int(receptivity)))

    # Stage 0: 写不出来 / 跑不起来（语言与程序结构层面）
    if stage == LearningStage.MISUNDERSTANDING:
        base: Dict[StudentAction, float] = {
            StudentAction.SYNTAX_ERROR: 0.22,
            StudentAction.IO_PARSING_FAIL: 0.18,
            StudentAction.LOOP_CONSTRUCTION_FAIL: 0.18,
            StudentAction.INDEX_OUT_OF_BOUNDS: 0.16,
            StudentAction.INCOMPLETE_SOLUTION: 0.16,
            StudentAction.UNDEFINED_VARIABLE: 0.10,
        }

        # receptivity 低：更容易“写不完/乱写/卡在基础结构”
        if r <= 2:
            base[StudentAction.INCOMPLETE_SOLUTION] += 0.08
            base[StudentAction.LOOP_CONSTRUCTION_FAIL] += 0.05
            base[StudentAction.SYNTAX_ERROR] += 0.05

        # receptivity 高：更愿意把程序跑起来（减少“写不完”，更偏 IO/越界这种可修正错误）
        if r >= 4:
            base[StudentAction.INCOMPLETE_SOLUTION] = max(0.05, base[StudentAction.INCOMPLETE_SOLUTION] - 0.06)
            base[StudentAction.IO_PARSING_FAIL] += 0.04
            base[StudentAction.INDEX_OUT_OF_BOUNDS] += 0.02

        return normalize(base)

    # Stage 1: 能运行但错误（算法/逻辑层面）
    if stage == LearningStage.PARTIAL:
        base = {
            StudentAction.WRONG_ALGORITHM: 0.22,
            StudentAction.LOGIC_BUG: 0.22,
            StudentAction.EDGE_CASE_MISSING: 0.16,
            StudentAction.OFF_BY_ONE: 0.12,
            StudentAction.COMPLEXITY_TOO_HIGH: 0.12,
            StudentAction.WRONG_DATA_STRUCTURE: 0.10,
            StudentAction.MISINTERPRET_PROBLEM: 0.06,
        }

        # receptivity 低：更容易停在“算法选错/题意误解/逻辑大错”
        if r <= 2:
            base[StudentAction.WRONG_ALGORITHM] += 0.06
            base[StudentAction.MISINTERPRET_PROBLEM] += 0.04
            base[StudentAction.LOGIC_BUG] += 0.03

        # receptivity 高：更可能朝“可修补的细错”收敛（边界/偏一/复杂度优化意识）
        if r >= 4:
            base[StudentAction.EDGE_CASE_MISSING] += 0.05
            base[StudentAction.OFF_BY_ONE] += 0.03
            base[StudentAction.COMPLEXITY_TOO_HIGH] += 0.02
            base[StudentAction.MISINTERPRET_PROBLEM] = max(0.02, base[StudentAction.MISINTERPRET_PROBLEM] - 0.03)

        return normalize(base)

    # Stage 2: 基本正确（自检/解释/优化/泛化）
    if stage == LearningStage.NEAR_MASTERY:
        base = {
            StudentAction.VERIFY_WITH_CASES: 0.26,
            StudentAction.EXPLAIN_CORE_IDEA: 0.24,
            StudentAction.COMPLEXITY_ANALYSIS: 0.18,
            StudentAction.OPTIMIZE_SOLUTION: 0.14,
            StudentAction.GENERALIZE_METHOD: 0.10,
            StudentAction.REFACTOR_FOR_CLARITY: 0.08,
        }

        # receptivity 低：更偏“自己检查”，少问扩展
        if r <= 2:
            base[StudentAction.VERIFY_WITH_CASES] += 0.04
            base[StudentAction.GENERALIZE_METHOD] = max(0.05, base[StudentAction.GENERALIZE_METHOD] - 0.02)

        # receptivity 高：更愿意讨论扩展/泛化与优化
        if r >= 4:
            base[StudentAction.GENERALIZE_METHOD] += 0.04
            base[StudentAction.OPTIMIZE_SOLUTION] += 0.03
            base[StudentAction.REFACTOR_FOR_CLARITY] += 0.02

        return normalize(base)

    # mastery: normally terminal
    return normalize(
        {
            StudentAction.EXPLAIN_CORE_IDEA: 0.45,
            StudentAction.VERIFY_WITH_CASES: 0.35,
            StudentAction.GENERALIZE_METHOD: 0.20,
        }
    )