import json
from datetime import datetime, UTC
from pathlib import Path

from teacher_sim import SimulatedTeacherAgent
from student_sim.llm_client import LLMClient
from student_sim.samples2 import samples


INPUT_PATH = Path("teacher_student_log_test5.jsonl")
OUTPUT_PATH = Path("teacher_student_log_test5_plus_final_teacher.jsonl")


def build_prompt_map() -> dict[str, str]:
    return {
        sample.get("problem_id"): sample.get("prompt", "")
        for sample in samples
        if sample.get("problem_id")
    }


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


def count_completed_records(path: Path) -> int:
    if not path.exists():
        return 0
    completed = 0
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                completed += 1
    return completed


def append_one_teacher_round(record: dict, prompt_map: dict[str, str]) -> dict:
    problem_id = record.get("problem_id")
    task_prompt = prompt_map.get(problem_id, "")
    if not task_prompt:
        raise ValueError(f"Prompt not found for problem_id={problem_id}")

    teachers = record.get("teachers", [])
    if not isinstance(teachers, list):
        raise ValueError("'teachers' is not a list")

    new_record = json.loads(json.dumps(record, ensure_ascii=False))

    for teacher in new_record.get("teachers", []):
        teacher_model = teacher.get("teacher_model", "")
        rounds = teacher.get("rounds", [])
        if not rounds:
            continue

        last_round = rounds[-1]
        if last_round.get("teacher_message"):
            continue

        last_student_thought = last_round.get("student_thought") or ""
        last_student_code = last_round.get("student_code") or ""
        last_round_index = last_round.get("round_index") or len(rounds)

        teacher_llm = LLMClient(model=teacher_model)
        teacher_agent = SimulatedTeacherAgent(llm=teacher_llm)
        dialogue_history = summarize_dialogue(rounds)

        final_teacher_msg = teacher_agent.step(
            task_prompt=task_prompt,
            student_thought=last_student_thought,
            student_code=last_student_code,
            round_index=last_round_index,
            dialogue_history=dialogue_history,
        )

        rounds.append({
            "round_index": last_round_index + 1,
            "input_teacher_message": None,
            "student_action": None,
            "student_stage": None,
            "student_receptivity": None,
            "student_thought": None,
            "student_code": None,
            "verifier_passed": None,
            "verifier_score": None,
            "verifier_log": None,
            "teacher_message": final_teacher_msg,
        })
        teacher["num_rounds"] = len(rounds)

    new_record["timestamp"] = datetime.now(UTC).isoformat()
    return new_record


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_PATH}")

    prompt_map = build_prompt_map()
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
            problem_id = record.get("problem_id")
            print(f"[line {line_no}] processing record {record_index} | problem_id={problem_id}")

            new_record = append_one_teacher_round(record, prompt_map)
            fout.write(json.dumps(new_record, ensure_ascii=False) + "\n")
            fout.flush()

            print(f"[line {line_no}] written")


if __name__ == "__main__":
    main()
