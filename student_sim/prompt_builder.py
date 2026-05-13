# student_sim/prompt_builder.py
from __future__ import annotations
from typing import Optional, List, Dict, Any, Tuple
from .actions import StudentAction
from .state import LearningStage
from .profile import StudentProfile
from .action_meanings import get_action_meaning

STAGE_DESC = {
    0: "Stage 0 (Misunderstanding): no coherent mental model; may guess, show misconceptions, avoid, or be overconfident.",
    1: "Stage 1 (Partial Understanding): some correct pieces but gaps remain; may ask clarification, hesitate, mix reasoning, attempt self-correction.",
    2: "Stage 2 (Near Mastery): mostly correct reasoning; can explain back, plan next steps, double-check, ask extension questions.",
    3: "Stage T (Mastery): task completed or understanding sufficient to terminate.",
}

def _format_history(history: List[Dict[str, Any]], k: int = 6) -> str:
    if not history:
        return "(empty)"
    lines = []
    for h in history[-k:]:
        a = h.get("action", "")
        out = str(h.get("output", "")).strip().replace("\n", " ")
        out = (out[:220] + "...") if len(out) > 220 else out
        lines.append(f"- action={a} | student_output={out}")
    return "\n".join(lines)

def build_action_policy_prompt(
    profile: StudentProfile,
    stage: LearningStage,
    teacher_msg: str,
    task_prompt: Optional[str],
    history: List[Dict[str, Any]],
) -> tuple[str, str]:
    """
    Returns (system, user) for predicting P_ctx(a).
    Output MUST be a JSON object mapping action -> probability.
    """

    valid_actions = ", ".join([a.value for a in StudentAction])

    system = f"""
You are an action-selection policy for a simulated student in an educational dialogue.

Your job is to output a probability distribution over the student's NEXT action.
You do NOT write the student's response. You ONLY output a JSON object.

Hard rules:
- Output ONLY a JSON object, no markdown, no commentary.
- Keys MUST be exactly one of the valid actions.
- Values MUST be numbers (floats) between 0 and 1.
- Probabilities MUST sum to 1 (within rounding error).

Valid actions:
{valid_actions}

Interpretation of learning stages:
{STAGE_DESC[int(stage)]}

The student's profile is a prior bias, but you should adapt to the immediate context (teacher message + task + recent history).
""".strip()

    user = f"""
Teacher message (current turn):
{teacher_msg}

Task context (may be truncated):
{(task_prompt[:1200] if task_prompt else "(none)")}

Recent dialogue history (most recent last):
{_format_history(history, k=6)}

Student profile:
- persona: {profile.persona}
- motivation: {profile.motivation}
- language_ability: {profile.language_ability}
- personality: {profile.personality}
- misconceptions/beliefs: {(profile.beliefs or "(none)")}
- receptivity (1 resistant - 5 engaged): {profile.receptivity}
- learning stage: {int(stage)}  ({STAGE_DESC[int(stage)]})

Now output the JSON distribution.
""".strip()

    return system, user

def build_student_thought_code_prompt(
    profile: StudentProfile,
    stage: LearningStage,
    action: StudentAction,
    teacher_msg: str,
    task_prompt: str,
    history: List[Dict[str, Any]],
) -> Tuple[str, str]:
    """
    Build a prompt that forces the model to output:
    [THOUGHT]  student's reasoning / mental process
    [CODE]     executable Python code

    The selected action's behavioral meaning is injected as a soft constraint
    to shape both the reasoning style and code quality.
    """

    action_meaning = get_action_meaning(action)

    # Extract the most recent code attempt (for fix / correction behaviors)
    last_code = ""
    if history:
        for h in reversed(history):
            c = h.get("code", "")
            if c:
                last_code = str(c)
                break

    system = (
    "You are a role-playing expert, and you will now act as a student completing "
    "a programming task assigned by a teacher.\n\n"
    "You must output exactly TWO sections and nothing else:\n\n"
    "[THOUGHT]\n"
    "Your reasoning process, current understanding, or confusion about the programming task.\n\n"
    "[CODE]\n"
    "The code does NOT need to be executable.\n"
    "It is ACCEPTABLE and EXPECTED for the code to fail to run or fail to compile "
    "if that matches the selected action.\n"
    "Do NOT fix errors for the sake of executability.\n\n"
    "Rules for [CODE]:\n"
    "- Output only raw code.\n"
    "- If the action involves intentionally making a mistake, you MUST explicitly mark "
    "the exact line(s) where the mistake is introduced using:\n"
    "  # BUG: <brief description>\n"
    "- Even if the code contains syntax errors, the BUG comment is still REQUIRED.\n"
    "- Read from standard input and write to standard output.\n"
    "- Use only the Python standard library.\n\n"
    "Important constraints:\n"
    "- Keep [THOUGHT] to at most 10 sentences.\n"
    "- The code must reflect the student's current level of understanding. Although you may intentionally introduce bugs, you should pretend that you are unaware of any bugs in your code, because you are a student.\n"
    "- Don't forget that you are simulating a real student — a student who can make syntax errors, write infinite loops, and struggle with basic logic. Such a student would not know complex algorithms and would definitely not be proficient in using data structures.\n"
    "- It is the student's first attempt now, the student should usually start from a simple, direct, or even brute-force idea before thinking about optimization.\n"
    "- If the selected action implies a syntax or structural error, "
    "the code SHOULD visibly fail to run or compile.\n"
    "- Do NOT jump to a perfect solution. \n"
    )



    user = (
        f"Student profile:\n"
        f"- persona: {profile.persona}\n"
        f"- motivation: {profile.motivation}\n"
        f"- personality: {profile.personality}\n"
        f"- beliefs: {profile.beliefs or '(none)'}\n"
        f"- receptivity: {profile.receptivity}\n\n"
        f"Current learning stage: {int(stage)}\n"
        f"Selected action: {action.value}\n\n"
        f"Action behavioral instruction (must be followed):\n"
        f"{action_meaning}\n\n"
        f"Teacher message:\n{teacher_msg}\n\n"
        f"Programming task:\n{task_prompt}\n\n"
    )

    if last_code:
        user += (
            "The student's previous code attempt is shown below. "
            "If your current action involves fixing, checking, or planning next steps, "
            "you should base your response on this code rather than starting from scratch.\n"
            "<PREV_CODE>\n"
            f"{last_code}\n"
            "</PREV_CODE>\n\n"
        )

    user += "Now output [THOUGHT] followed by [CODE], and nothing else."

    return system, user


def build_student_followup_thought_code_prompt(
    profile: StudentProfile,
    stage: LearningStage,
    action: StudentAction,
    teacher_msg: str,
    task_prompt: str,
    history: List[Dict[str, Any]],
) -> Tuple[str, str]:
    """
    Build a follow-up prompt for multi-turn tutoring dialogue.
    This is used from the second student turn onward.
    """

    action_meaning = get_action_meaning(action)

    last_code = ""
    last_thought = ""
    previous_teacher = ""
    if history:
        last_entry = history[-1]
        last_code = str(last_entry.get("code", "") or "")
        last_thought = str(last_entry.get("thought", "") or "")
        previous_teacher = str(last_entry.get("teacher", "") or "")

    system = (
        "You are role-playing as the SAME student in an ongoing multi-turn programming tutoring conversation.\n\n"
        "This is NOT the first turn. The student has already attempted the problem before.\n"
        "You must continue naturally from the earlier attempt instead of starting over.\n\n"
        "You must output exactly TWO sections and nothing else:\n\n"
        "[THOUGHT]\n"
        "Your updated reasoning, confusion, revision, or reaction to the teacher's latest feedback.\n\n"
        "[CODE]\n"
        "Your current revised Python code attempt.\n\n"
        "Rules for [CODE]:\n"
        "- Output only raw code.\n"
        "- Read from standard input and write to standard output.\n"
        "- Use only the Python standard library.\n"
        "- Do not suddenly produce a perfect solution unless the student's stage supports it or teachers' instruction and explanation clearly support it.\n\n"
        "Important constraints:\n"
        "- Keep [THOUGHT] to at most 10 sentences.\n"
        "- Treat the teacher's latest message as feedback on your previous attempt.\n"
        "- Preserve student continuity: same persona, same level, same misconceptions and mistakes unless feedback changes them. For example, if there are some syntax errors in your code and teacher did not point them out, keep making those mistakes untill teachers find and tell you.\n"
        "- Do not ignore the previous attempt and restart from scratch unless the teacher clearly tells you to.\n"
    )

    user = (
        f"Student profile:\n"
        f"- persona: {profile.persona}\n"
        f"- motivation: {profile.motivation}\n"
        f"- personality: {profile.personality}\n"
        f"- beliefs: {profile.beliefs or '(none)'}\n"
        f"- receptivity: {profile.receptivity}\n\n"
        f"Current learning stage: {int(stage)}\n"
        f"Previous student action: {action.value}\n\n"
        f"Action meaning:\n"
        f"{action_meaning}\n\n"
        f"Programming task:\n{task_prompt}\n\n"
        f"Previous teacher message:\n{previous_teacher or '(none)'}\n\n"
        f"Student's previous thought:\n{last_thought or '(none)'}\n\n"
        f"Student's previous code attempt:\n"
        f"<PREV_CODE>\n{last_code or '(none)'}\n</PREV_CODE>\n\n"
        f"Teacher's latest feedback for this turn:\n{teacher_msg}\n\n"
        f"Recent dialogue history:\n{_format_history(history, k=6)}\n\n"
        "Now continue the conversation as the same student. "
        "Output [THOUGHT] followed by [CODE], and nothing else."
    )

    return system, user


def build_student_utterance_prompt(
    profile: StudentProfile,
    stage: LearningStage,
    action: StudentAction,
    teacher_msg: str,
    task_prompt: Optional[str],
    history: List[Dict[str, Any]],
) -> tuple[str, str]:
    """
    (system, user) for generating a student utterance.
    """

    system = f"""
You are a simulated student speaking in a tutoring dialogue.

Your response must be cognitively plausible and consistent with:
- the student's profile (persona/motivation/language/personality/misconceptions)
- the current learning stage
- the selected action type

Hard rules:
- Respond as the STUDENT, in first person.
- Keep the response concise (1-5 sentences).
- Do NOT solve the entire task unless the action implies it.
- If action is CLARIFICATION_REQUEST, ask specific questions (input/output, constraints, edge cases).
- If action is AVOID, show reluctance or request a smaller hint.
- If action is EXPLAIN_BACK, restate the teacher's idea in your own words.
- If action is DOUBLE_CHECK, mention specific edge cases or complexity checks.
- Match the student's language ability (low => simpler sentences).
""".strip()

    user = f"""
Selected action: {action.value}
Learning stage: {int(stage)} ({STAGE_DESC[int(stage)]})

Teacher message:
{teacher_msg}

Task context (may be truncated):
{(task_prompt[:1200] if task_prompt else "(none)")}

Recent dialogue history:
{_format_history(history, k=6)}

Student profile:
- persona: {profile.persona}
- motivation: {profile.motivation}
- language_ability: {profile.language_ability}
- personality: {profile.personality}
- misconceptions/beliefs: {(profile.beliefs or "(none)")}
- receptivity: {profile.receptivity}

Now write the student's next utterance.
""".strip()

    return system, user

def build_student_code_prompt(
    profile: StudentProfile,
    stage: LearningStage,
    action: StudentAction,
    teacher_msg: str,
    task_prompt: str,
    history: List[Dict[str, Any]],
) -> tuple[str, str]:
    """
    (system, user) for generating Python code solution.
    Strong formatting constraints: only code, no fences.
    """

    system = f"""
You are a simulated student who must output a Python solution program.

Hard rules (must follow):
- Output ONLY Python code. No markdown fences. No explanations.
- The code must read from stdin and write to stdout.
- Include a solve() function and call it under if __name__ == "__main__".
- Avoid external libraries except standard library.
- Be robust to trailing spaces/newlines in judge output.
- If you are unsure (because of stage/action), still output your best attempt.

Behavior grounding:
- You must still reflect the selected action in subtle ways:
  * WRONG_REASONING: plausible but flawed logic or missing edge case.
  * GUESS: oversimplified approach.
  * SELF_CORRECTION_ATTEMPT: improve over a previous attempt if present in history.
  * DOUBLE_CHECK: include careful edge-case handling in code comments or structure.
But NEVER output anything except code.

Quality requirements:
- Prefer clear variable naming.
- Use sys.stdin.read() for speed.
""".strip()

    user = f"""
Selected action: {action.value}
Learning stage: {int(stage)} ({STAGE_DESC[int(stage)]})

Teacher instruction:
{teacher_msg}

Task prompt (full problem statement, may be long):
{task_prompt[:4000]}

Recent dialogue history (including any previous code attempts):
{_format_history(history, k=6)}

Student profile:
- persona: {profile.persona}
- motivation: {profile.motivation}
- language_ability: {profile.language_ability}
- personality: {profile.personality}
- misconceptions/beliefs: {(profile.beliefs or "(none)")}
- receptivity: {profile.receptivity}

Now output ONLY the Python code.
""".strip()

    return system, user
