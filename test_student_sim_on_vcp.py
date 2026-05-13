import ast
import io
import json
import subprocess
import tempfile
import tokenize
from datetime import datetime, UTC

from teacher_sim import SimulatedTeacherAgent

from student_sim import SimulatedStudentAgent, StudentProfile, LearningStage
from student_sim.actions import StudentAction
from student_sim.llm_client import LLMClient
from student_sim.policy import ActionPolicy
from student_sim.generator import ResponseGenerator
from student_sim.config import MODEL_NAME, MODEL_NAME2
from student_sim.utils import strip_code_fences, split_thought_and_code
#from student_sim.dataset_samples import samples
from student_sim.samples2 import samples


def strip_python_comments(code: str) -> str:
    """
    Remove comments and docstrings from Python code.
    - If code is syntactically valid: use AST (removes docstrings, comments not represented in AST).
    - If code has SyntaxError: fall back to tokenize to remove # comments safely.
    """
    try:
        tree = ast.parse(code)
        return ast.unparse(tree)
    except Exception:
        pass

    try:
        tokens = tokenize.generate_tokens(io.StringIO(code).readline)
        filtered = []
        for tok in tokens:
            if tok.type == tokenize.COMMENT:
                continue
            filtered.append(tok)
        return tokenize.untokenize(filtered)
    except Exception:
        lines = []
        for line in code.splitlines():
            if "#" in line:
                line = line.split("#", 1)[0]
            lines.append(line.rstrip())
        return "\n".join(lines)


def run_stdin_stdout_python(code: str, test_cases, timeout_sec=12):
    logs = []
    all_pass = True

    with tempfile.TemporaryDirectory() as td:
        prog_path = f"{td}/main.py"
        with open(prog_path, "w", encoding="utf-8") as f:
            f.write(strip_code_fences(code).strip() + "\n")

        for i, tc in enumerate(test_cases):
            tc_in = tc.get("input", "")
            tc_out = tc.get("output", "")

            try:
                p = subprocess.run(
                    ["python", prog_path],
                    input=tc_in,
                    text=True,
                    capture_output=True,
                    timeout=timeout_sec,
                )
            except subprocess.TimeoutExpired:
                all_pass = False
                logs.append({
                    "case": i,
                    "status": "timeout",
                    "returncode": None,
                    "stdout_preview": "",
                    "stderr_preview": "",
                    "expected_preview": tc_out[:800],
                })
                continue

            stdout = p.stdout
            stderr = p.stderr
            rc = p.returncode

            def norm(s):
                return "\n".join([line.rstrip() for line in s.strip("\n").splitlines()])

            ok = (rc == 0) and (norm(stdout) == norm(tc_out))
            if not ok:
                all_pass = False

            logs.append({
                "case": i,
                "status": "pass" if ok else "fail",
                "returncode": rc,
                "stdout_preview": stdout[:800],
                "stderr_preview": stderr[:800],
                "expected_preview": tc_out[:800],
            })

    return {"passed": all_pass, "logs": logs}


def resolve_timeout_sec(verification_info, default=2.0):
    if not isinstance(verification_info, dict):
        return default
    try:
        return float(verification_info.get("timeout_sec", default))
    except (TypeError, ValueError):
        return default


def head_lines(text: str, n: int = 120) -> str:
    lines = (text or "").splitlines()
    return "\n".join(lines[:n])


def compute_feedback_score(teacher_message: str, passed: bool, logs: list[dict]) -> float:
    score = 0.0
    if passed:
        score += 6.0

    total_cases = len(logs or [])
    passed_cases = sum(1 for log in (logs or []) if log.get("status") == "pass")
    if total_cases:
        score += 4.0 * (passed_cases / total_cases)

    text = (teacher_message or "").strip()
    if not text:
        return round(score, 1)

    if "?" in text:
        score += 0.5
    if "try" in text.lower() or "test" in text.lower():
        score += 0.5
    return round(min(score, 10.0), 1)


def summarize_verifier_result(result: dict) -> tuple[float, dict]:
    logs = result.get("logs") or []
    total_cases = len(logs)
    passed_cases = sum(1 for log in logs if log.get("status") == "pass")
    score = round((10.0 * passed_cases / total_cases), 1) if total_cases else 0.0

    representative_log = next((log for log in logs if log.get("status") != "pass"), None)
    if representative_log is None and logs:
        representative_log = logs[0]

    return score, representative_log or {}


def extract_thought_code(step_res):
    """
    Compatible extractor:
    - New StepResult: has .thought and .code
    - Old StepResult: may only have .output (could be code or thought+code)
    """
    thought = getattr(step_res, "thought", None)
    code = getattr(step_res, "code", None)

    if thought is not None and code is not None:
        return thought, code

    raw = None
    for k in ["raw", "output", "text"]:
        if hasattr(step_res, k):
            raw = getattr(step_res, k)
            break

    if isinstance(raw, str) and raw.strip():
        t, c = split_thought_and_code(raw)
        return t, c

    out = getattr(step_res, "output", "")
    return "", out


def action_to_jsonable(action):
    if action is None:
        return None
    if hasattr(action, "value"):
        return action.value
    if hasattr(action, "name"):
        return action.name
    return str(action)


def main():
    # 1) 固定要跑的 action 列表
    forced_actions = [
        StudentAction.SYNTAX_ERROR,
    ]

    # 2) 初始化 student 相关模型
    action_llm = LLMClient(model=MODEL_NAME2)
    gen_llm = LLMClient(model=MODEL_NAME)

    policy = ActionPolicy(llm=action_llm)
    generator = ResponseGenerator(llm=gen_llm)

    profile = StudentProfile(
        persona="undergraduate student, weak algorithm background, anxious",
        motivation="finish the homework quickly",
        personality="anxious",
        beliefs=None,
        receptivity=2,
    )

    # 3) teacher models
    teacher_models = [
        "qwen3-32b",
        "deepseek-v3.2",
        "kimi-k2.5",
        "glm-5",
    ]

    log_path = "teacher_student_log_test3.jsonl"

    # 4) 最外层：遍历 action
    for forced_action in forced_actions:
        print("\n" + "=" * 100)
        print("CURRENT FORCED ACTION:", action_to_jsonable(forced_action))
        print("=" * 100)


        # 5) 中层：遍历题目
        for idx, sample in enumerate(samples):
            # 每个 action 重新初始化 student，避免 history 污染
            stu = SimulatedStudentAgent(
            profile=profile,
            stage=LearningStage.PARTIAL,
            seed=0,
            action_policy=policy,
            generator=generator,
            )
            
            print("\n" + "-" * 80)
            print(f"problem_index: {idx}")
            print("problem_id:", sample.get("problem_id"))
            print("task_type:", sample.get("task_type"))
            print("\n===== PROMPT (head) =====")
            print(sample["prompt"][:1200])

            vi = sample["verification_info"]
            if isinstance(vi, str):
                vi = ast.literal_eval(vi)
            test_cases = vi.get("test_cases", [])
            timeout_sec = resolve_timeout_sec(vi)

            print("\nverifier language:", vi.get("language"))
            print("num_test_cases:", len(test_cases))
            print("timeout_sec:", timeout_sec)
            print("forced_action:", action_to_jsonable(forced_action))

            # 6) 生成 student 输出（固定 action）
            step_res = stu.step(
                teacher_msg="Please solve the problem. Provide your brief thought process and then your current Python code attempt.",
                task_prompt=sample["prompt"],
                output_mode="thought_code",
                forced_action=forced_action,
            )

            thought, code = extract_thought_code(step_res)
            code = strip_code_fences(code)

            print("\n===== STUDENT ACTION =====")
            print("action:", action_to_jsonable(getattr(step_res, "action", None)))
            print("stage:", getattr(step_res, "stage", None))
            print("receptivity:", getattr(step_res, "receptivity", None))

            p_prof = getattr(step_res, "p_profile", None)
            p_final = getattr(step_res, "p_final", None)

            if isinstance(p_prof, dict):
                print("\nP_profile (top):", sorted(p_prof.items(), key=lambda x: -x[1])[:6])
            if isinstance(p_final, dict):
                print("P_final (top):", sorted(p_final.items(), key=lambda x: -x[1])[:6])

            print("\n===== STUDENT THOUGHT =====")
            print(thought.strip() if thought else "(empty)")

            print("\n===== STUDENT CODE (head 120 lines) =====")
            print(head_lines(code, 120))

            # 7) verifier
            res = run_stdin_stdout_python(code, test_cases, timeout_sec=timeout_sec)

            print("\n===== RESULT =====")
            print("passed:", res["passed"])
            if res["logs"]:
                print("case0:", res["logs"][0])
                if not res["passed"]:
                    first_fail = next((x for x in res["logs"] if x.get("status") != "pass"), None)
                    if first_fail:
                        print("\n--- first_fail details ---")
                        print(first_fail)

            clean_code = strip_python_comments(code)
            verifier_score, representative_log = summarize_verifier_result(res)

            # 8) 最内层：遍历 teacher models
            teacher_outputs = []
            for teacher_model_name in teacher_models:
                print(f"\n===== TEACHER MODEL: {teacher_model_name} =====")
                teacher_llm = LLMClient(model=teacher_model_name)
                teacher = SimulatedTeacherAgent(llm=teacher_llm)

                teacher_msg = teacher.step(
                    task_prompt=sample["prompt"],
                    student_thought=thought,
                    student_code=clean_code,
                )

                teacher_outputs.append({
                    "teacher_model": teacher_model_name,
                    "teacher_message": teacher_msg,
                })

            # 9) 写入日志
            record = {
                "timestamp": datetime.now(UTC).isoformat(),
                "problem_index": idx,
                "problem_id": sample.get("problem_id"),
                "task_type": sample.get("task_type"),
                "forced_action": action_to_jsonable(forced_action),
                "student_action": action_to_jsonable(getattr(step_res, "action", None)),
                "student_stage": str(getattr(step_res, "stage", None)),
                "student_receptivity": getattr(step_res, "receptivity", None),
                "student_thought": thought,
                "student_code": clean_code,
                "verifier_passed": res["passed"],
                "verifier_score": verifier_score,
                "verifier_log": representative_log,
                "teachers": teacher_outputs,
            }

            with open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

            print(
                f"\nSaved record for action={action_to_jsonable(forced_action)}, "
                f"problem_id={sample.get('problem_id')} -> {log_path}"
            )


if __name__ == "__main__":
    main()
