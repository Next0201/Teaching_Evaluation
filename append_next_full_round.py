import json
from datetime import datetime, UTC
from pathlib import Path

from teacher_sim import SimulatedTeacherAgent

from student_sim import SimulatedStudentAgent, StudentProfile, LearningStage
from student_sim.actions import StudentAction
from student_sim.llm_client import LLMClient
from student_sim.policy import ActionPolicy
from student_sim.generator import ResponseGenerator
from student_sim.config import MODEL_NAME, MODEL_NAME2
from student_sim.samples2 import samples

from test_student_sim_on_vcp2 import (
    extract_thought_code,
    load_samples_with_generated_tests,
    resolve_timeout_sec,
    run_stdin_stdout_python,
    strip_code_fences,
    strip_python_comments,
    summarize_dialogue,
    summarize_verifier_result,
)


INPUT_PATH = Path("teacher_student_log_test5.jsonl")
OUTPUT_PATH = Path("teacher_student_log_test5_plus_round5.jsonl")


def count_completed_records(path: Path) -> int:
    if not path.exists():
        return 0
    completed = 0
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                completed += 1
    return completed


def build_sample_map() -> dict[str, dict]:
    loaded_samples = load_samples_with_generated_tests(samples)
    return {
        sample.get("problem_id"): sample
        for sample in loaded_samples
        if sample.get("problem_id")
    }


def build_student_runtime():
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
    return profile, policy, generator


def reconstruct_student_agent(profile, policy, generator, rounds):
    stu = SimulatedStudentAgent(
        profile=profile,
        stage=LearningStage.MISUNDERSTANDING,
        seed=0,
        action_policy=policy,
        generator=generator,
    )

    for idx, round_record in enumerate(rounds):
        action_value = round_record.get("student_action")
        if not action_value:
            continue
        stage_value = int(LearningStage.PARTIAL) if idx == 0 else int(LearningStage.MISUNDERSTANDING)
        stu.history.append({
            "teacher": round_record.get("input_teacher_message"),
            "action": action_value,
            "thought": round_record.get("student_thought"),
            "code": round_record.get("student_code"),
            "stage": stage_value,
        })

    return stu


def append_full_next_round(record: dict, sample_map: dict[str, dict], profile, policy, generator) -> dict:
    new_record = json.loads(json.dumps(record, ensure_ascii=False))
    problem_id = new_record.get("problem_id")
    sample = sample_map.get(problem_id)
    if not sample:
        raise ValueError(f"Sample not found for problem_id={problem_id}")

    task_prompt = sample["prompt"]
    vi = sample["verification_info"]
    if isinstance(vi, str):
        raise ValueError(f"Unexpected string verification_info for problem_id={problem_id}")
    test_cases = vi.get("test_cases", [])
    timeout_sec = resolve_timeout_sec(vi)

    forced_action_value = new_record.get("forced_action")
    forced_action = StudentAction(forced_action_value)

    for teacher in new_record.get("teachers", []):
        teacher_model = teacher.get("teacher_model", "")
        rounds = teacher.get("rounds", [])
        if not rounds:
            continue

        last_round = rounds[-1]
        last_round_index = last_round.get("round_index") or len(rounds)

        if last_round.get("teacher_message"):
            raise ValueError(
                f"Last round already has teacher_message for model={teacher_model}, problem_id={problem_id}"
            )

        teacher_llm = LLMClient(model=teacher_model)
        teacher_agent = SimulatedTeacherAgent(llm=teacher_llm)

        dialogue_history = summarize_dialogue(rounds)
        teacher_msg = teacher_agent.step(
            task_prompt=task_prompt,
            student_thought=last_round.get("student_thought") or "",
            student_code=last_round.get("student_code") or "",
            round_index=last_round_index,
            dialogue_history=dialogue_history,
        )
        last_round["teacher_message"] = teacher_msg

        stu = reconstruct_student_agent(profile, policy, generator, rounds)
        step_res = stu.step(
            teacher_msg=teacher_msg,
            task_prompt=task_prompt,
            output_mode="thought_code",
            forced_action=forced_action,
            multi_turn=True,
        )

        thought, code = extract_thought_code(step_res)
        code = strip_code_fences(code)
        clean_code = strip_python_comments(code)
        res = run_stdin_stdout_python(code, test_cases, timeout_sec=timeout_sec)
        verifier_score, representative_log = summarize_verifier_result(res)

        rounds.append({
            "round_index": last_round_index + 1,
            "input_teacher_message": teacher_msg,
            "student_action": getattr(step_res, "action", None).value if getattr(step_res, "action", None) else None,
            "student_stage": str(getattr(step_res, "stage", None)),
            "student_receptivity": getattr(step_res, "receptivity", None),
            "student_thought": thought,
            "student_code": clean_code,
            "verifier_passed": res["passed"],
            "verifier_score": verifier_score,
            "verifier_log": representative_log,
            "teacher_message": None,
        })
        teacher["num_rounds"] = len(rounds)

    new_record["timestamp"] = datetime.now(UTC).isoformat()
    return new_record


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_PATH}")

    sample_map = build_sample_map()
    profile, policy, generator = build_student_runtime()
    completed = count_completed_records(OUTPUT_PATH)
    record_index = 0

    print(f"Input : {INPUT_PATH}")
    print(f"Output: {OUTPUT_PATH}")
    print(f"Resume from completed records: {completed}")

    with INPUT_PATH.open("r", encoding="utf-8") as fin, OUTPUT_PATH.open("a", encoding="utf-8") as fout:
        for line_no, raw_line in enumerate(fin, start=1):
            raw_line = raw_line.strip()
            if not raw_line:
                continue

            record_index += 1
            if record_index <= completed:
                print(f"[line {line_no}] skip completed record {record_index}")
                continue

            record = json.loads(raw_line)
            print(
                f"[line {line_no}] processing record {record_index} | "
                f"problem_id={record.get('problem_id')} | forced_action={record.get('forced_action')}"
            )

            new_record = append_full_next_round(record, sample_map, profile, policy, generator)
            fout.write(json.dumps(new_record, ensure_ascii=False) + "\n")
            fout.flush()

            print(f"[line {line_no}] written")


if __name__ == "__main__":
    main()
