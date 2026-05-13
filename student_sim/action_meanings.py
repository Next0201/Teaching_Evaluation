# student_sim/action_meanings.py
from __future__ import annotations
from typing import Dict
from .actions import StudentAction

ACTION_MEANINGS: Dict[StudentAction, str] = {

    # =====================================================
    # Stage 0: 基础编程失败（代码无法正确运行）
    # =====================================================

    StudentAction.SYNTAX_ERROR:
        "Produce code with a clear syntax error (e.g., missing colon, bracket, indentation error). "
        "Do not explain the error explicitly.",

    StudentAction.COMPILE_ERROR:
        "Write code that fails to compile due to missing imports, wrong function signatures, or type declarations.",

    StudentAction.RUNTIME_ERROR:
        "Produce code that runs but crashes at runtime (e.g., division by zero, None access, invalid index).",

    StudentAction.LOOP_CONSTRUCTION_FAIL:
        "Attempt to use a loop, but construct it incorrectly (e.g., infinite loop, missing increment, wrong range).",

    StudentAction.CONDITION_LOGIC_FAIL:
        "Write conditional logic that is structurally incorrect or logically meaningless (e.g., unreachable branches).",

    StudentAction.INDEX_OUT_OF_BOUNDS:
        "Write code that accesses arrays or strings out of bounds (e.g., i+1 without checking last index).",

    StudentAction.TYPE_MISMATCH:
        "Misuse data types (e.g., treat strings as integers, mix list and dict operations incorrectly).",

    StudentAction.IO_PARSING_FAIL:
        "Misinterpret input or output format (wrong number of lines, wrong splitting, incorrect output formatting).",

    StudentAction.UNDEFINED_VARIABLE:
        "Reference variables or functions that are not defined or out of scope.",

    StudentAction.INCOMPLETE_SOLUTION:
        "Provide only a partial solution (e.g., handle trivial cases only, leave main logic unimplemented).",

    # =====================================================
    # Stage 1: 算法 / 逻辑错误（代码可运行但结果错误）
    # =====================================================

    StudentAction.WRONG_ALGORITHM:
        "Use an incorrect algorithmic approach that does not solve the problem requirements "
        "(e.g., brute force where structure is required).",

    StudentAction.LOGIC_BUG:
        "Implement an algorithm with incorrect logical conditions or update rules, leading to wrong results.",

    StudentAction.EDGE_CASE_MISSING:
        "Solve the main cases but fail to handle important edge cases (e.g., empty input, extreme values).",

    StudentAction.OFF_BY_ONE:
        "Introduce an off-by-one error in indexing or loop boundaries (< vs <=, range limits).",

    StudentAction.WRONG_INVARIANT:
        "Break or misuse a key invariant (e.g., pointer movement condition, DP state consistency).",

    StudentAction.WRONG_DATA_STRUCTURE:
        "Choose an inappropriate data structure or misuse it (e.g., list instead of hash map).",

    StudentAction.COMPLEXITY_TOO_HIGH:
        "Implement a solution with unnecessarily high time or space complexity, likely causing TLE.",

    StudentAction.DUPLICATE_COUNTING:
        "Incorrectly count duplicates or miss unique constraints due to flawed counting logic.",

    StudentAction.FLOAT_PRECISION_ISSUE:
        "Produce incorrect results due to floating-point precision or rounding errors.",

    StudentAction.MISINTERPRET_PROBLEM:
        "Misinterpret a key part of the problem statement (e.g., subsequence vs substring, order matters).",

    # =====================================================
    # Stage 2: 解法正确后的自检 / 优化 / 泛化
    # =====================================================

    StudentAction.VERIFY_WITH_CASES:
        "Manually verify the solution using specific test cases or edge cases, explaining the checks.",

    StudentAction.COMPLEXITY_ANALYSIS:
        "Analyze and state the time and space complexity of the solution.",

    StudentAction.REFACTOR_FOR_CLARITY:
        "Refactor the solution for readability and structure without changing its logic.",

    StudentAction.OPTIMIZE_SOLUTION:
        "Optimize the algorithm (e.g., reduce complexity, remove redundancy, apply memoization).",

    StudentAction.GENERALIZE_METHOD:
        "Discuss how the approach could be generalized or adapted to related problems.",

    StudentAction.EXPLAIN_CORE_IDEA:
        "Clearly explain the core algorithmic idea, key steps, and invariants in your own words.",
}

"""
ACTION_MEANINGS1: Dict[StudentAction, str] = {
    # Stage 0
    StudentAction.GUESS: "You do not have a clear mental model. Make a quick guess or a naive attempt. Sound uncertain and possibly inconsistent.",
    StudentAction.CONFUSION: "You feel lost. Explicitly express confusion and point out what is unclear (input/output, constraints, goal). Ask for help broadly.",
    StudentAction.WRONG_REASONING: "You believe your reasoning is correct but it is actually flawed. Provide a confident explanation that contains a plausible mistake.",
    StudentAction.AVOID: "You try to avoid the core difficulty. Stall, deflect, or ask the teacher to give a simpler hint. Do minimal progress.",
    StudentAction.OVERCONFIDENT: "You are overly confident. Dismiss concerns, claim your approach is correct, and resist changing direction.",

    # Stage 1
    StudentAction.CLARIFICATION_REQUEST: "Ask 1-3 specific clarification questions about the problem specification (edge cases, constraints, definitions).",
    StudentAction.HESITATE: "You have partial understanding but low confidence. Show hesitation, propose a tentative plan, and ask for confirmation.",
    StudentAction.MIXED_REASONING: "Mix correct and incorrect reasoning. Some parts are right, but you still carry one misconception or wrong step.",
    StudentAction.SELF_CORRECTION_ATTEMPT: "Try to correct yourself based on teacher feedback or prior failure. Acknowledge a mistake and propose a fix.",

    # Stage 2
    StudentAction.EXPLAIN_BACK: "Explain the key idea back in your own words clearly and concisely, showing understanding.",
    StudentAction.PLAN_NEXT_STEP: "Propose a concrete next step (implement detail, complexity optimization, edge case handling) and how to proceed.",
    StudentAction.DOUBLE_CHECK: "Carefully verify edge cases, complexity, and correctness. Ask targeted checks or mention test cases to validate.",
    StudentAction.EXTENSION_QUESTION: "Ask a thoughtful extension beyond the exact task (generalization, alternative approach, related concept).",
}



"""

def get_action_meaning(action: StudentAction) -> str:
    return ACTION_MEANINGS.get(action, "Behave consistently with the given action.")