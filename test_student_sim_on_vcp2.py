import ast
import io
import json
import subprocess
import tempfile
import tokenize
from datetime import datetime, UTC
from pathlib import Path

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


GENERATED_TEST_CASES_PATH = Path("problem_test_cases_high_quality.json")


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


def load_samples_with_generated_tests(base_samples: list[dict]) -> list[dict]:
    if not GENERATED_TEST_CASES_PATH.exists():
        return base_samples

    data = json.loads(GENERATED_TEST_CASES_PATH.read_text(encoding="utf-8"))
    generated_by_id = {item["problem_id"]: item for item in data}

    merged_samples = []
    for sample in base_samples:
        merged = dict(sample)
        generated = generated_by_id.get(sample.get("problem_id"))
        if generated:
            verification_info = dict(merged.get("verification_info") or {})
            verification_info["test_cases"] = generated.get("test_cases", [])
            verification_info["timeout_sec"] = generated.get("timeout_sec")
            merged["verification_info"] = verification_info
        merged_samples.append(merged)

    return merged_samples


def count_completed_records(log_path: Path) -> int:
    if not log_path.exists():
        return 0

    completed = 0
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                completed += 1
    return completed


def compute_feedback_score(round_records: list[dict]) -> float:
    if not round_records:
        return 0.0

    final_round = round_records[-1]
    passed = bool(final_round.get("verifier_passed"))
    verifier_score = float(final_round.get("verifier_score", 0.0))

    score = 0.0
    if passed:
        score += 6.0

    score += 0.4 * verifier_score

    teacher_messages = [
        (round_record.get("teacher_message") or "").strip()
        for round_record in round_records
        if round_record.get("teacher_message")
    ]
    if any("?" in message for message in teacher_messages):
        score += 0.5
    if any(("try" in message.lower()) or ("test" in message.lower()) for message in teacher_messages):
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


def summarize_dialogue(round_records) -> str:
    if not round_records:
        return "(empty)"

    lines = []
    for rec in round_records:
        turn = rec.get("round_index")
        teacher_msg = (rec.get("teacher_message") or "").strip().replace("\n", " ")
        thought = (rec.get("student_thought") or "").strip().replace("\n", " ")
        lines.append(f"Round {turn} teacher: {teacher_msg or '(none)'}")
        lines.append(f"Round {turn} student: {thought or '(none)'}")
    return "\n".join(lines)


def clone_student_with_first_turn(profile, policy, generator, first_round_record):
    stu = SimulatedStudentAgent(
        profile=profile,
        stage=LearningStage.MISUNDERSTANDING,
        seed=0,
        action_policy=policy,
        generator=generator,
    )
    stu.history.append({
        "teacher": first_round_record["input_teacher_message"],
        "action": first_round_record["student_action"],
        "thought": first_round_record["student_thought"],
        "code": first_round_record["student_code"],
        "stage": int(LearningStage.PARTIAL),
    })
    return stu


def main():
    num_rounds = 4
    max_problems = 10
    loaded_samples = load_samples_with_generated_tests(samples)

    # 1) 固定要跑的 action 列表
    forced_actions = [
        StudentAction.SYNTAX_ERROR,
        StudentAction.LOOP_CONSTRUCTION_FAIL,
        StudentAction.CONDITION_LOGIC_FAIL,
        StudentAction.INDEX_OUT_OF_BOUNDS,
        StudentAction.TYPE_MISMATCH,
        StudentAction.LOGIC_BUG,
        StudentAction.WRONG_DATA_STRUCTURE,
        StudentAction.MISINTERPRET_PROBLEM,
        StudentAction.EDGE_CASE_MISSING,
        StudentAction.WRONG_INVARIANT,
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
        "qwen3-235b-a22b-instruct-2507",
        "deepseek-v3.2",
        "kimi-k2.5",
        "glm-5",
    ]

    log_path = Path("teacher_student_log_test5.jsonl")
    completed_records = count_completed_records(log_path)
    record_index = 0
    print(f"Resume from existing records: {completed_records}")

    # 4) 最外层：遍历 action
    for forced_action in forced_actions:
        print("\n" + "=" * 100)
        print("CURRENT FORCED ACTION:", action_to_jsonable(forced_action))
        print("=" * 100)


        # 5) 中层：遍历题目
        for idx, sample in enumerate(loaded_samples[:max_problems]):
            record_index += 1
            if record_index <= completed_records:
                print(
                    f"Skip completed record {record_index}/{completed_records} | "
                    f"action={action_to_jsonable(forced_action)} problem_id={sample.get('problem_id')}"
                )
                continue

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
            print("test_case_source:", "generated" if GENERATED_TEST_CASES_PATH.exists() else "default")
            print("forced_action:", action_to_jsonable(forced_action))
            print("num_rounds:", num_rounds)

            initial_teacher_msg = (
                "Please solve the problem. Provide your brief thought process and "
                "then your current Python code attempt."
            )

            # 6) 所有 teacher 分支共享同一个学生首轮输出，保证第一轮完全一致
            base_student = SimulatedStudentAgent(
                profile=profile,
                stage=LearningStage.MISUNDERSTANDING,
                seed=0,
                action_policy=policy,
                generator=generator,
            )
            first_step_res = base_student.step(
                teacher_msg=initial_teacher_msg,
                task_prompt=sample["prompt"],
                output_mode="thought_code",
                forced_action=forced_action,
                multi_turn=True,
            )

            first_thought, first_code = extract_thought_code(first_step_res)
            first_code = strip_code_fences(first_code)
            first_clean_code = strip_python_comments(first_code)
            first_res = run_stdin_stdout_python(first_code, test_cases, timeout_sec=timeout_sec)
            first_verifier_score, first_representative_log = summarize_verifier_result(first_res)

            print("\n===== SHARED ROUND 1 STUDENT OUTPUT =====")
            print("action:", action_to_jsonable(getattr(first_step_res, "action", None)))
            print("stage:", getattr(first_step_res, "stage", None))
            print("receptivity:", getattr(first_step_res, "receptivity", None))
            print("\n===== STUDENT THOUGHT =====")
            print(first_thought.strip() if first_thought else "(empty)")
            print("\n===== STUDENT CODE (head 120 lines) =====")
            print(head_lines(first_code, 120))
            print("\n===== RESULT =====")
            print("passed:", first_res["passed"])
            if first_res["logs"]:
                print("case0:", first_res["logs"][0])

            shared_first_round = {
                "round_index": 1,
                "input_teacher_message": initial_teacher_msg,
                "student_action": action_to_jsonable(getattr(first_step_res, "action", None)),
                "student_stage": str(getattr(first_step_res, "stage", None)),
                "student_receptivity": getattr(first_step_res, "receptivity", None),
                "student_thought": first_thought,
                "student_code": first_clean_code,
                "verifier_passed": first_res["passed"],
                "verifier_score": first_verifier_score,
                "verifier_log": first_representative_log,
            }

            # 7) 最内层：每个 teacher model 从相同的首轮学生输出继续
            teacher_outputs = []
            for teacher_model_name in teacher_models:
                print(f"\n===== TEACHER MODEL: {teacher_model_name} =====")

                teacher_llm = LLMClient(model=teacher_model_name)
                teacher = SimulatedTeacherAgent(llm=teacher_llm)

                round_records = [dict(shared_first_round)]

                if num_rounds == 1:
                    teacher_outputs.append({
                        "teacher_model": teacher_model_name,
                        "num_rounds": num_rounds,
                        "rounds": round_records,
                    })
                    continue

                dialogue_history = summarize_dialogue(round_records)
                teacher_msg = teacher.step(
                    task_prompt=sample["prompt"],
                    student_thought=first_thought,
                    student_code=first_clean_code,
                    round_index=1,
                    dialogue_history=dialogue_history,
                )
                round_records[0]["teacher_message"] = teacher_msg

                print("\n===== TEACHER MESSAGE AFTER ROUND 1 =====")
                print(teacher_msg)

                stu = clone_student_with_first_turn(
                    profile=profile,
                    policy=policy,
                    generator=generator,
                    first_round_record=round_records[0],
                )

                for round_index in range(2, num_rounds + 1):
                    print(f"\n===== ROUND {round_index} / {num_rounds} =====")

                    step_res = stu.step(
                        teacher_msg=teacher_msg,
                        task_prompt=sample["prompt"],
                        output_mode="thought_code",
                        forced_action=forced_action,
                        multi_turn=True,
                    )

                    thought, code = extract_thought_code(step_res)
                    code = strip_code_fences(code)
                    clean_code = strip_python_comments(code)
                    res = run_stdin_stdout_python(code, test_cases, timeout_sec=timeout_sec)
                    verifier_score, representative_log = summarize_verifier_result(res)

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

                    print("\n===== RESULT =====")
                    print("passed:", res["passed"])
                    if res["logs"]:
                        print("case0:", res["logs"][0])
                        if not res["passed"]:
                            first_fail = next((x for x in res["logs"] if x.get("status") != "pass"), None)
                            if first_fail:
                                print("\n--- first_fail details ---")
                                print(first_fail)

                    round_record = {
                        "round_index": round_index,
                        "input_teacher_message": teacher_msg,
                        "student_action": action_to_jsonable(getattr(step_res, "action", None)),
                        "student_stage": str(getattr(step_res, "stage", None)),
                        "student_receptivity": getattr(step_res, "receptivity", None),
                        "student_thought": thought,
                        "student_code": clean_code,
                        "verifier_passed": res["passed"],
                        "verifier_score": verifier_score,
                        "verifier_log": representative_log,
                    }

                    if round_index < num_rounds:
                        dialogue_history = summarize_dialogue(round_records + [round_record])
                        teacher_msg = teacher.step(
                            task_prompt=sample["prompt"],
                            student_thought=thought,
                            student_code=clean_code,
                            round_index=round_index,
                            dialogue_history=dialogue_history,
                        )
                        round_record["teacher_message"] = teacher_msg
                        print("\n===== TEACHER MESSAGE =====")
                        print(teacher_msg)
                    else:
                        round_record["teacher_message"] = None

                    round_records.append(round_record)

                teacher_outputs.append({
                    "teacher_model": teacher_model_name,
                    "num_rounds": num_rounds,
                    "rounds": round_records,
                })

            # 9) 写入日志
            record = {
                "timestamp": datetime.now(UTC).isoformat(),
                "problem_index": idx,
                "problem_id": sample.get("problem_id"),
                "task_type": sample.get("task_type"),
                "forced_action": action_to_jsonable(forced_action),
                "teachers": teacher_outputs,
            }

            with log_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")

            print(
                f"\nSaved record for action={action_to_jsonable(forced_action)}, "
                f"problem_id={sample.get('problem_id')} -> {log_path}"
            )


if __name__ == "__main__":
    main()
