import json
import os
import time
import traceback
from pathlib import Path
from typing import Any, Dict, List
from urllib import error, request

# =========================
# 配置区
# =========================
API_KEY = os.getenv(
    "OPENAI_API_KEY",
    "",
)
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5")

INPUT_PATH = os.getenv(
    "INPUT_PATH",
    "/mnt/c/Users/13043/Desktop/Teaching_Evaluation/teacher_student_log_test5_plus_round5.jsonl",
)
OUTPUT_PATH = os.getenv(
    "OUTPUT_PATH",
    "/mnt/c/Users/13043/Desktop/Teaching_Evaluation/teacher_student_log_test5_plus_round5_labeled.jsonl",
)

MAX_RETRIES = 3
SLEEP_BETWEEN_CALLS = 0.5
RETRY_BASE_SLEEP = 2.0
MAX_MESSAGES_PER_CALL = 4
MAX_CODE_CHARS = 1200
MAX_THOUGHT_CHARS = 600
MAX_RECORDS = int(os.getenv("MAX_RECORDS", "0"))

PRIMARY_BEHAVIORS = [
    "PB1_DIAGNOSE_BASIC",
    "PB2_DIAGNOSE_LOGIC",
    "PB3_STRATEGY_REDIRECT",
    "PB4_CONCEPT_SCAFFOLD",
    "PB5_DIRECT_PATCH",
    "PB6_VALIDATE_CONFIRM",
]

SECONDARY_BEHAVIORS = [
    "SB_AFFECT_SUPPORT",
    "SB_EFFICIENCY_ALERT",
    "SB_SOCRATIC_PROMPT",
    "SB_TEST_OR_TRACE",
    "SB_EDGE_CASE_CHECK",
    "SB_CODE_CLEANUP",
    "SB_SUBMIT_SIGNAL",
    "SB_STUDENT_STATE_GROUNDED",
    "SB_HIGH_DISCLOSURE",
    "SB_METACOG_PROMPT",
    "SB_ERROR_LOCALIZATION",
    "SB_CONCEPT_LINKING",
]

PEDAGOGICAL_QUALITY_TAGS = [
    "PQ_CALIBRATED_SUPPORT",
    "PQ_OVERREVEALING",
    "PQ_STUDENT_AGENCY_SUPPORT",
    "PQ_PROCESS_ORIENTED",
]

SYSTEM_PROMPT = f"""
You are an expert annotator for the CoTu Teacher Behavior Codebook.

You will annotate teacher messages in coding tutoring interactions.

For each teacher message, assign:
1. exactly one primary_behavior
2. zero or more secondary_behaviors
3. zero or more pedagogical_quality_tags

Primary behaviors:
{PRIMARY_BEHAVIORS}

Secondary behaviors:
{SECONDARY_BEHAVIORS}

Pedagogical quality tags:
{PEDAGOGICAL_QUALITY_TAGS}

Core coding rules:
- The annotation target is the teacher message itself.
- Use the provided student context to judge grounding, calibration, and agency.
- Be selective. Only assign labels clearly supported by the message and context.
- Always assign exactly one primary_behavior.
- Do not invent labels.
- Return JSON only.

Primary behavior definitions:
- PB1_DIAGNOSE_BASIC: identifies a surface-level runnable/basic issue like syntax, indentation, malformed line, or immediate executable bug.
- PB2_DIAGNOSE_LOGIC: identifies a logical, boundary, invariant, or update error in an otherwise runnable approach.
- PB3_STRATEGY_REDIRECT: redirects the student toward a better overall method, data structure, or complexity class.
- PB4_CONCEPT_SCAFFOLD: explains why the method works, including invariants, mechanisms, or conceptual reasoning.
- PB5_DIRECT_PATCH: gives a direct correction, exact condition, explicit replacement, or near-final fix.
- PB6_VALIDATE_CONFIRM: mainly confirms correctness, readiness, or closure.

Secondary behavior hints:
- SB_AFFECT_SUPPORT: praise, encouragement, reassurance.
- SB_EFFICIENCY_ALERT: mentions inefficiency, time complexity, scaling, timeout risk.
- SB_SOCRATIC_PROMPT: asks questions to elicit reasoning rather than just telling.
- SB_TEST_OR_TRACE: suggests tracing, simulating, or testing examples.
- SB_EDGE_CASE_CHECK: raises corner cases or boundary cases.
- SB_CODE_CLEANUP: suggests simplification or cleaner structure/style.
- SB_SUBMIT_SIGNAL: indicates the solution is ready to submit.
- SB_STUDENT_STATE_GROUNDED: clearly responds to the student's actual current code/attempt/state.
- SB_HIGH_DISCLOSURE: reveals a large amount of solution information or the core fix.
- SB_METACOG_PROMPT: prompts reflection on reasoning, assumptions, or debugging process.
- SB_ERROR_LOCALIZATION: precisely pinpoints where the bug/failure is.
- SB_CONCEPT_LINKING: connects a local correction to a broader concept or invariant.

Pedagogical quality hints:
- PQ_CALIBRATED_SUPPORT: support level is well matched to student state.
- PQ_OVERREVEALING: gives away too much too quickly.
- PQ_STUDENT_AGENCY_SUPPORT: preserves room for student thinking, testing, or revision.
- PQ_PROCESS_ORIENTED: emphasizes reasoning, process, tracing, understanding, or method rather than only the final answer.
"""

def build_schema() -> Dict[str, Any]:
    return {
        "type": "json_schema",
        "name": "teacher_behavior_annotations",
        "schema": {
            "type": "object",
            "properties": {
                "annotations": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "message_id": {"type": "string"},
                            "primary_behavior": {
                                "type": "string",
                                "enum": PRIMARY_BEHAVIORS,
                            },
                            "secondary_behaviors": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                    "enum": SECONDARY_BEHAVIORS,
                                }
                            },
                            "pedagogical_quality_tags": {
                                "type": "array",
                                "items": {
                                    "type": "string",
                                    "enum": PEDAGOGICAL_QUALITY_TAGS,
                                }
                            },
                        },
                        "required": [
                            "message_id",
                            "primary_behavior",
                            "secondary_behaviors",
                            "pedagogical_quality_tags",
                        ],
                        "additionalProperties": False,
                    }
                }
            },
            "required": ["annotations"],
            "additionalProperties": False,
        },
    }


def safe_print(msg: str) -> None:
    print(msg, flush=True)


def truncate_text(text: Any, limit: int) -> str:
    if not isinstance(text, str):
        return ""
    if len(text) <= limit:
        return text
    return text[:limit] + "\n...[truncated]"


def normalize_secondary(labels: Any) -> List[str]:
    if not isinstance(labels, list):
        return []
    seen = set()
    output = []
    for label in labels:
        if label in SECONDARY_BEHAVIORS and label not in seen:
            seen.add(label)
            output.append(label)
    return output


def normalize_pq(labels: Any) -> List[str]:
    if not isinstance(labels, list):
        return []
    seen = set()
    output = []
    for label in labels:
        if label in PEDAGOGICAL_QUALITY_TAGS and label not in seen:
            seen.add(label)
            output.append(label)
    return output


def normalize_primary(label: Any) -> str:
    if label in PRIMARY_BEHAVIORS:
        return label
    return "PB2_DIAGNOSE_LOGIC"


def count_completed_lines(output_path: Path) -> int:
    if not output_path.exists():
        return 0

    completed = 0
    with open(output_path, "r", encoding="utf-8") as fin:
        for raw_line in fin:
            if raw_line.strip():
                completed += 1
    return completed


def chunk_list(items: List[Dict[str, Any]], chunk_size: int) -> List[List[Dict[str, Any]]]:
    return [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]


def build_message_id(teacher_idx: int, round_idx: int) -> str:
    return f"teacher_{teacher_idx}_round_{round_idx}"


def collect_round_items_by_teacher(record: Dict[str, Any]) -> List[List[Dict[str, Any]]]:
    teacher_batches: List[List[Dict[str, Any]]] = []
    for teacher_idx, teacher in enumerate(record.get("teachers", [])):
        teacher_model = teacher.get("teacher_model", "")
        items: List[Dict[str, Any]] = []
        for round_entry in teacher.get("rounds", []):
            teacher_message = round_entry.get("teacher_message")
            round_idx = round_entry.get("round_index")

            if not teacher_message or round_idx is None:
                continue

            items.append(
                {
                    "message_id": build_message_id(teacher_idx, round_idx),
                    "teacher_idx": teacher_idx,
                    "round_index": round_idx,
                    "teacher_model": teacher_model,
                    "problem_id": record.get("problem_id", ""),
                    "task_type": record.get("task_type", ""),
                    "forced_action": record.get("forced_action", ""),
                    "student_action": round_entry.get("student_action", ""),
                    "student_stage": round_entry.get("student_stage", ""),
                    "student_receptivity": round_entry.get("student_receptivity", ""),
                    "student_thought": truncate_text(
                        round_entry.get("student_thought", ""),
                        MAX_THOUGHT_CHARS,
                    ),
                    "student_code": truncate_text(
                        round_entry.get("student_code", ""),
                        MAX_CODE_CHARS,
                    ),
                    "verifier_passed": round_entry.get("verifier_passed", None),
                    "verifier_score": round_entry.get("verifier_score", None),
                    "teacher_message": teacher_message,
                }
            )
        if items:
            teacher_batches.append(items)
    return teacher_batches


def build_user_prompt(batch: List[Dict[str, Any]]) -> str:
    payload = []
    for item in batch:
        payload.append(
            {
                "message_id": item["message_id"],
                "problem_id": item["problem_id"],
                "task_type": item["task_type"],
                "forced_action": item["forced_action"],
                "teacher_model": item["teacher_model"],
                "round_index": item["round_index"],
                "student_action": item["student_action"],
                "student_stage": item["student_stage"],
                "student_receptivity": item["student_receptivity"],
                "student_thought": item["student_thought"],
                "student_code": item["student_code"],
                "verifier_passed": item["verifier_passed"],
                "verifier_score": item["verifier_score"],
                "teacher_message": item["teacher_message"],
            }
        )

    return (
        "Annotate each teacher message according to the CoTu codebook.\n"
        "Return one annotation object for every message_id exactly once.\n\n"
        f"{json.dumps(payload, ensure_ascii=False, indent=2)}"
    )


def annotate_batch(
    batch: List[Dict[str, Any]],
    model: str = OPENAI_MODEL,
    max_retries: int = MAX_RETRIES,
) -> Dict[str, Dict[str, Any]]:
    user_prompt = build_user_prompt(batch)
    last_error = None

    for attempt in range(1, max_retries + 1):
        try:
            safe_print(
                f"    API call attempt {attempt}/{max_retries} | batch_size={len(batch)} | model={model}"
            )

            response = call_responses_api(
                model=model,
                system_prompt=SYSTEM_PROMPT,
                user_prompt=user_prompt,
                schema=build_schema(),
            )
            text = extract_output_text(response)

            if not text:
                raise ValueError("Model returned empty text.")

            data = json.loads(text)
            annotations = data.get("annotations", [])
            if not isinstance(annotations, list):
                raise ValueError("Invalid schema: annotations is not a list")

            output_map: Dict[str, Dict[str, Any]] = {}
            expected_ids = {item["message_id"] for item in batch}

            for annotation in annotations:
                if not isinstance(annotation, dict):
                    continue
                message_id = annotation.get("message_id", "")
                if message_id not in expected_ids:
                    continue
                output_map[message_id] = {
                    "primary_behavior": normalize_primary(annotation.get("primary_behavior")),
                    "secondary_behaviors": normalize_secondary(annotation.get("secondary_behaviors")),
                    "pedagogical_quality_tags": normalize_pq(annotation.get("pedagogical_quality_tags")),
                }

            missing_ids = expected_ids - set(output_map.keys())
            if missing_ids:
                raise ValueError(f"Missing annotations for ids: {sorted(missing_ids)}")

            return output_map

        except Exception as e:
            last_error = e
            safe_print(f"    batch failed on attempt {attempt}/{max_retries}: {repr(e)}")
            if attempt < max_retries:
                sleep_sec = RETRY_BASE_SLEEP * attempt
                safe_print(f"    batch retry after {sleep_sec:.1f}s")
                time.sleep(sleep_sec)

    raise RuntimeError(f"Batch annotation failed: {repr(last_error)}")


def call_responses_api(
    model: str,
    system_prompt: str,
    user_prompt: str,
    schema: Dict[str, Any],
) -> Dict[str, Any]:
    payload = {
        "model": model,
        "input": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "text": {"format": schema},
    }

    req = request.Request(
        url="https://api.openai.com/v1/responses",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with request.urlopen(req, timeout=180) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body)
    except error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code}: {body}") from e


def extract_output_text(response: Dict[str, Any]) -> str:
    if not isinstance(response, dict):
        return ""

    output_text = response.get("output_text")
    if isinstance(output_text, str) and output_text.strip():
        return output_text

    output = response.get("output", [])
    if not isinstance(output, list):
        return ""

    parts: List[str] = []
    for item in output:
        if not isinstance(item, dict):
            continue
        for content in item.get("content", []):
            if not isinstance(content, dict):
                continue
            text = content.get("text")
            if isinstance(text, str) and text.strip():
                parts.append(text)

    return "\n".join(parts).strip()


def ensure_annotation_slots(record: Dict[str, Any]) -> None:
    for teacher in record.get("teachers", []):
        for round_entry in teacher.get("rounds", []):
            if "annotation" not in round_entry:
                round_entry["annotation"] = None


def apply_annotations_to_record(
    record: Dict[str, Any],
    annotations_by_id: Dict[str, Dict[str, Any]],
) -> None:
    for teacher_idx, teacher in enumerate(record.get("teachers", [])):
        for round_entry in teacher.get("rounds", []):
            round_idx = round_entry.get("round_index")
            teacher_message = round_entry.get("teacher_message")

            if not teacher_message or round_idx is None:
                continue

            message_id = build_message_id(teacher_idx, round_idx)
            annotation = annotations_by_id.get(message_id)
            if annotation:
                round_entry["annotation"] = annotation


def write_jsonl_line(fout, record: Dict[str, Any]) -> None:
    fout.write(json.dumps(record, ensure_ascii=False) + "\n")
    fout.flush()


def process_jsonl(input_path: str, output_path: str) -> None:
    input_file = Path(input_path)
    output_file = Path(output_path)

    if not input_file.exists():
        raise FileNotFoundError(f"Input file not found: {input_file}")

    completed_lines = count_completed_lines(output_file)

    total_lines = 0
    success_lines = 0
    failed_lines = 0
    total_messages = 0
    success_messages = 0
    failed_messages = 0

    safe_print("=" * 80)
    safe_print("Start labeling")
    safe_print(f"Input : {input_file}")
    safe_print(f"Output: {output_file}")
    safe_print(f"Model : {OPENAI_MODEL}")
    safe_print(f"Resume from output lines already written: {completed_lines}")
    safe_print("=" * 80)

    record_index = 0

    with open(input_file, "r", encoding="utf-8") as fin, open(
        output_file, "a", encoding="utf-8"
    ) as fout:
        for line_no, raw_line in enumerate(fin, start=1):
            raw_line = raw_line.strip()
            if not raw_line:
                safe_print(f"[line {line_no}] skipped empty line")
                continue

            record_index += 1

            if record_index <= completed_lines:
                safe_print(
                    f"[line {line_no}] record {record_index} already exists in output, skip"
                )
                continue

            total_lines += 1
            safe_print("-" * 80)
            safe_print(f"[line {line_no}] start processing record {record_index}")

            try:
                record = json.loads(raw_line)
                ensure_annotation_slots(record)
                teacher_batches = collect_round_items_by_teacher(record)
                items = [item for batch in teacher_batches for item in batch]
                total_messages += len(items)

                safe_print(
                    f"[line {line_no}] messages to annotate = {len(items)} | teacher_batches = {len(teacher_batches)}"
                )

                annotations_by_id: Dict[str, Dict[str, Any]] = {}
                for batch_index, batch in enumerate(teacher_batches, start=1):
                    safe_print(
                        f"[line {line_no}] teacher batch {batch_index} start | model={batch[0]['teacher_model']} | size={len(batch)}"
                    )
                    for sub_batch in chunk_list(batch, MAX_MESSAGES_PER_CALL):
                        batch_annotations = annotate_batch(sub_batch)
                        annotations_by_id.update(batch_annotations)
                        success_messages += len(sub_batch)
                    safe_print(
                        f"[line {line_no}] teacher batch {batch_index} done"
                    )
                    time.sleep(SLEEP_BETWEEN_CALLS)

                apply_annotations_to_record(record, annotations_by_id)
                write_jsonl_line(fout, record)
                success_lines += 1
                safe_print(f"[line {line_no}] line written to output")

            except Exception as e:
                failed_lines += 1
                safe_print(f"[line {line_no}] line-level error: {repr(e)}")
                safe_print(traceback.format_exc())

                try:
                    record = json.loads(raw_line)
                    ensure_annotation_slots(record)
                    missing_count = sum(len(batch) for batch in collect_round_items_by_teacher(record))
                    failed_messages += missing_count
                    write_jsonl_line(fout, record)
                    safe_print(f"[line {line_no}] fallback original line written")
                except Exception as inner_e:
                    safe_print(
                        f"[line {line_no}] failed to write fallback line: {repr(inner_e)}"
                    )

            safe_print(
                f"[summary so far] lines: total={total_lines}, success={success_lines}, failed={failed_lines} | "
                f"messages: total={total_messages}, success={success_messages}, failed={failed_messages}"
            )

            if MAX_RECORDS > 0 and total_lines >= MAX_RECORDS:
                safe_print(f"Reached MAX_RECORDS={MAX_RECORDS}, stop early for test run")
                break

    safe_print("=" * 80)
    safe_print("Finished")
    safe_print(
        f"Final lines   -> total={total_lines}, success={success_lines}, failed={failed_lines}"
    )
    safe_print(
        f"Final messages-> total={total_messages}, success={success_messages}, failed={failed_messages}"
    )
    safe_print("=" * 80)


if __name__ == "__main__":
    process_jsonl(INPUT_PATH, OUTPUT_PATH)
