import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean


INPUT_PATH = Path("/mnt/c/Users/13043/Desktop/Teaching_Evaluation/teacher_student_log_test5_plus_round5_labeled.jsonl")
OUTPUT_DIR = Path("/mnt/c/Users/13043/Desktop/Teaching_Evaluation/analysis_outputs/teacher_behavior_analysis")


PRIMARY_ORDER = [
    "PB1_DIAGNOSE_BASIC",
    "PB2_DIAGNOSE_LOGIC",
    "PB3_STRATEGY_REDIRECT",
    "PB4_CONCEPT_SCAFFOLD",
    "PB5_DIRECT_PATCH",
    "PB6_VALIDATE_CONFIRM",
]

SECONDARY_ORDER = [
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

PQ_ORDER = [
    "PQ_CALIBRATED_SUPPORT",
    "PQ_OVERREVEALING",
    "PQ_STUDENT_AGENCY_SUPPORT",
    "PQ_PROCESS_ORIENTED",
]


def safe_rate(numerator: int | float, denominator: int | float) -> float:
    if not denominator:
        return 0.0
    return numerator / denominator


def round3(value: float) -> float:
    return round(value, 3)


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_records(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as f:
        for raw_line in f:
            raw_line = raw_line.strip()
            if raw_line:
                records.append(json.loads(raw_line))
    return records


def build_analysis(records: list[dict]) -> dict:
    problems = set()
    forced_actions = set()
    teacher_models = set()
    annotated_messages = 0
    annotated_by_round = Counter()

    primary_overall = Counter()
    secondary_overall = Counter()
    pq_overall = Counter()

    primary_by_model = defaultdict(Counter)
    secondary_by_model = defaultdict(Counter)
    pq_by_model = defaultdict(Counter)

    primary_by_round = defaultdict(Counter)
    primary_by_model_round = defaultdict(Counter)
    primary_by_forced_action = defaultdict(Counter)
    primary_by_forced_action_round = defaultdict(Counter)
    secondary_by_model_round = defaultdict(Counter)
    secondary_by_forced_action_round = defaultdict(Counter)
    pq_by_forced_action = defaultdict(Counter)

    next_turn_all = defaultdict(lambda: {"n": 0, "delta_sum": 0.0, "improve": 0, "next_pass": 0})
    next_turn_non_ceiling = defaultdict(lambda: {"n": 0, "delta_sum": 0.0, "improve": 0, "next_pass": 0})
    next_turn_non_ceiling_by_model = defaultdict(lambda: {"n": 0, "delta_sum": 0.0, "improve": 0, "next_pass": 0})

    trajectory_overall = Counter()
    trajectory_by_model = defaultdict(Counter)
    trajectory_by_forced_action = defaultdict(Counter)
    trajectory_by_forced_action_model = defaultdict(Counter)
    trajectory3_overall = Counter()
    trajectory3_by_model = defaultdict(Counter)
    trajectory3_by_forced_action = defaultdict(Counter)
    trajectory3_by_forced_action_model = defaultdict(Counter)
    transition_overall = Counter()
    transition_by_model = defaultdict(Counter)
    transition_by_forced_action = defaultdict(Counter)

    student_pass_rate_by_model_round = defaultdict(lambda: {"n": 0, "pass": 0, "score_sum": 0.0})
    final_outcome_by_model = defaultdict(lambda: {"n": 0, "pass": 0, "score_sum": 0.0, "first_pass_rounds": []})

    for record in records:
        problems.add(record.get("problem_id"))
        forced_actions.add(record.get("forced_action"))

        for teacher in record.get("teachers", []):
            model = teacher.get("teacher_model", "")
            teacher_models.add(model)
            rounds = teacher.get("rounds", [])
            primary_sequence = []

            first_pass_round = None
            for r in rounds:
                round_index = r.get("round_index")
                verifier_passed = bool(r.get("verifier_passed"))
                verifier_score = float(r.get("verifier_score") or 0.0)
                student_pass_rate_by_model_round[(model, round_index)]["n"] += 1
                student_pass_rate_by_model_round[(model, round_index)]["score_sum"] += verifier_score
                if verifier_passed:
                    student_pass_rate_by_model_round[(model, round_index)]["pass"] += 1
                    if first_pass_round is None:
                        first_pass_round = round_index

                ann = r.get("annotation")
                if not isinstance(ann, dict):
                    continue

                annotated_messages += 1
                annotated_by_round[round_index] += 1
                pb = ann.get("primary_behavior")
                primary_sequence.append(pb)
                primary_overall[pb] += 1
                primary_by_model[model][pb] += 1
                primary_by_round[round_index][pb] += 1
                primary_by_model_round[(model, round_index)][pb] += 1
                primary_by_forced_action[record.get("forced_action")][pb] += 1
                primary_by_forced_action_round[(record.get("forced_action"), round_index)][pb] += 1

                for sb in ann.get("secondary_behaviors", []):
                    secondary_overall[sb] += 1
                    secondary_by_model[model][sb] += 1
                    secondary_by_model_round[(model, round_index)][sb] += 1
                    secondary_by_forced_action_round[(record.get("forced_action"), round_index)][sb] += 1

                for pq in ann.get("pedagogical_quality_tags", []):
                    pq_overall[pq] += 1
                    pq_by_model[model][pq] += 1
                    pq_by_forced_action[record.get("forced_action")][pq] += 1

            if primary_sequence:
                sequence_key = " -> ".join(primary_sequence)
                trajectory_overall[sequence_key] += 1
                trajectory_by_model[model][sequence_key] += 1
                trajectory_by_forced_action[record.get("forced_action")][sequence_key] += 1
                trajectory_by_forced_action_model[(record.get("forced_action"), model)][sequence_key] += 1

                sequence3 = primary_sequence[:3]
                if sequence3:
                    sequence3_key = " -> ".join(sequence3)
                    trajectory3_overall[sequence3_key] += 1
                    trajectory3_by_model[model][sequence3_key] += 1
                    trajectory3_by_forced_action[record.get("forced_action")][sequence3_key] += 1
                    trajectory3_by_forced_action_model[(record.get("forced_action"), model)][sequence3_key] += 1

                for i in range(len(primary_sequence) - 1):
                    pair = f"{primary_sequence[i]} -> {primary_sequence[i + 1]}"
                    transition_overall[pair] += 1
                    transition_by_model[model][pair] += 1
                    transition_by_forced_action[record.get("forced_action")][pair] += 1

            for i, r in enumerate(rounds[:-1]):
                ann = r.get("annotation")
                if not isinstance(ann, dict):
                    continue

                nxt = rounds[i + 1]
                pb = ann.get("primary_behavior")
                curr_score = float(r.get("verifier_score") or 0.0)
                next_score = float(nxt.get("verifier_score") or 0.0)
                delta = next_score - curr_score

                bucket = next_turn_all[pb]
                bucket["n"] += 1
                bucket["delta_sum"] += delta
                if next_score > curr_score:
                    bucket["improve"] += 1
                if bool(nxt.get("verifier_passed")):
                    bucket["next_pass"] += 1

                if curr_score < 10.0:
                    bucket2 = next_turn_non_ceiling[pb]
                    bucket2["n"] += 1
                    bucket2["delta_sum"] += delta
                    if next_score > curr_score:
                        bucket2["improve"] += 1
                    if bool(nxt.get("verifier_passed")):
                        bucket2["next_pass"] += 1

                    bucket3 = next_turn_non_ceiling_by_model[(model, pb)]
                    bucket3["n"] += 1
                    bucket3["delta_sum"] += delta
                    if next_score > curr_score:
                        bucket3["improve"] += 1
                    if bool(nxt.get("verifier_passed")):
                        bucket3["next_pass"] += 1

            final_round = rounds[-1]
            final_outcome_by_model[model]["n"] += 1
            final_outcome_by_model[model]["score_sum"] += float(final_round.get("verifier_score") or 0.0)
            if bool(final_round.get("verifier_passed")):
                final_outcome_by_model[model]["pass"] += 1
            if first_pass_round is not None:
                final_outcome_by_model[model]["first_pass_rounds"].append(first_pass_round)

    return {
        "problems": sorted(problems),
        "forced_actions": sorted(forced_actions),
        "teacher_models": sorted(teacher_models),
        "annotated_messages": annotated_messages,
        "annotated_by_round": annotated_by_round,
        "primary_overall": primary_overall,
        "secondary_overall": secondary_overall,
        "pq_overall": pq_overall,
        "primary_by_model": primary_by_model,
        "secondary_by_model": secondary_by_model,
        "pq_by_model": pq_by_model,
        "primary_by_round": primary_by_round,
        "primary_by_model_round": primary_by_model_round,
        "primary_by_forced_action": primary_by_forced_action,
        "primary_by_forced_action_round": primary_by_forced_action_round,
        "secondary_by_model_round": secondary_by_model_round,
        "secondary_by_forced_action_round": secondary_by_forced_action_round,
        "pq_by_forced_action": pq_by_forced_action,
        "next_turn_all": next_turn_all,
        "next_turn_non_ceiling": next_turn_non_ceiling,
        "next_turn_non_ceiling_by_model": next_turn_non_ceiling_by_model,
        "trajectory_overall": trajectory_overall,
        "trajectory_by_model": trajectory_by_model,
        "trajectory_by_forced_action": trajectory_by_forced_action,
        "trajectory_by_forced_action_model": trajectory_by_forced_action_model,
        "trajectory3_overall": trajectory3_overall,
        "trajectory3_by_model": trajectory3_by_model,
        "trajectory3_by_forced_action": trajectory3_by_forced_action,
        "trajectory3_by_forced_action_model": trajectory3_by_forced_action_model,
        "transition_overall": transition_overall,
        "transition_by_model": transition_by_model,
        "transition_by_forced_action": transition_by_forced_action,
        "student_pass_rate_by_model_round": student_pass_rate_by_model_round,
        "final_outcome_by_model": final_outcome_by_model,
        "record_count": len(records),
    }


def export_analysis(analysis: dict) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    overview = {
        "record_count": analysis["record_count"],
        "problem_count": len(analysis["problems"]),
        "problems": analysis["problems"],
        "forced_action_count": len(analysis["forced_actions"]),
        "forced_actions": analysis["forced_actions"],
        "teacher_model_count": len(analysis["teacher_models"]),
        "teacher_models": analysis["teacher_models"],
        "annotated_messages": analysis["annotated_messages"],
        "annotated_messages_per_round": {str(k): v for k, v in sorted(analysis["annotated_by_round"].items())},
    }
    write_json(OUTPUT_DIR / "overview.json", overview)

    primary_rows = []
    for pb in PRIMARY_ORDER:
        count = analysis["primary_overall"][pb]
        primary_rows.append({
            "primary_behavior": pb,
            "count": count,
            "rate": round3(safe_rate(count, analysis["annotated_messages"])),
        })
    write_csv(OUTPUT_DIR / "primary_overall.csv", primary_rows, ["primary_behavior", "count", "rate"])

    secondary_rows = []
    for sb in SECONDARY_ORDER:
        count = analysis["secondary_overall"][sb]
        secondary_rows.append({
            "secondary_behavior": sb,
            "count": count,
            "rate_per_message": round3(safe_rate(count, analysis["annotated_messages"])),
        })
    write_csv(OUTPUT_DIR / "secondary_overall.csv", secondary_rows, ["secondary_behavior", "count", "rate_per_message"])

    pq_rows = []
    for pq in PQ_ORDER:
        count = analysis["pq_overall"][pq]
        pq_rows.append({
            "pq_tag": pq,
            "count": count,
            "rate_per_message": round3(safe_rate(count, analysis["annotated_messages"])),
        })
    write_csv(OUTPUT_DIR / "pq_overall.csv", pq_rows, ["pq_tag", "count", "rate_per_message"])

    primary_by_model_rows = []
    for model in analysis["teacher_models"]:
        model_total = sum(analysis["primary_by_model"][model].values())
        for pb in PRIMARY_ORDER:
            count = analysis["primary_by_model"][model][pb]
            primary_by_model_rows.append({
                "teacher_model": model,
                "primary_behavior": pb,
                "count": count,
                "rate_within_model": round3(safe_rate(count, model_total)),
            })
    write_csv(
        OUTPUT_DIR / "primary_by_model.csv",
        primary_by_model_rows,
        ["teacher_model", "primary_behavior", "count", "rate_within_model"],
    )

    secondary_by_model_rows = []
    for model in analysis["teacher_models"]:
        model_total = sum(analysis["primary_by_model"][model].values())
        for sb in SECONDARY_ORDER:
            count = analysis["secondary_by_model"][model][sb]
            secondary_by_model_rows.append({
                "teacher_model": model,
                "secondary_behavior": sb,
                "count": count,
                "rate_per_message": round3(safe_rate(count, model_total)),
            })
    write_csv(
        OUTPUT_DIR / "secondary_by_model.csv",
        secondary_by_model_rows,
        ["teacher_model", "secondary_behavior", "count", "rate_per_message"],
    )

    secondary_by_model_round_rows = []
    for model in analysis["teacher_models"]:
        for round_index in sorted({k[1] for k in analysis["primary_by_model_round"].keys()}):
            total_messages = sum(analysis["primary_by_model_round"][(model, round_index)].values())
            for sb in SECONDARY_ORDER:
                count = analysis["secondary_by_model_round"][(model, round_index)][sb]
                secondary_by_model_round_rows.append({
                    "teacher_model": model,
                    "round_index": round_index,
                    "secondary_behavior": sb,
                    "count": count,
                    "rate_per_message": round3(safe_rate(count, total_messages)),
                })
    write_csv(
        OUTPUT_DIR / "secondary_by_model_round.csv",
        secondary_by_model_round_rows,
        ["teacher_model", "round_index", "secondary_behavior", "count", "rate_per_message"],
    )

    pq_by_model_rows = []
    for model in analysis["teacher_models"]:
        model_total = sum(analysis["primary_by_model"][model].values())
        for pq in PQ_ORDER:
            count = analysis["pq_by_model"][model][pq]
            pq_by_model_rows.append({
                "teacher_model": model,
                "pq_tag": pq,
                "count": count,
                "rate_per_message": round3(safe_rate(count, model_total)),
            })
    write_csv(
        OUTPUT_DIR / "pq_by_model.csv",
        pq_by_model_rows,
        ["teacher_model", "pq_tag", "count", "rate_per_message"],
    )

    primary_by_round_rows = []
    for round_index in sorted(analysis["primary_by_round"].keys()):
        total = sum(analysis["primary_by_round"][round_index].values())
        for pb in PRIMARY_ORDER:
            count = analysis["primary_by_round"][round_index][pb]
            primary_by_round_rows.append({
                "round_index": round_index,
                "primary_behavior": pb,
                "count": count,
                "rate_within_round": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "primary_by_round.csv",
        primary_by_round_rows,
        ["round_index", "primary_behavior", "count", "rate_within_round"],
    )

    primary_by_model_round_rows = []
    for model in analysis["teacher_models"]:
        for round_index in sorted({k[1] for k in analysis["primary_by_model_round"].keys()}):
            total = sum(analysis["primary_by_model_round"][(model, round_index)].values())
            for pb in PRIMARY_ORDER:
                count = analysis["primary_by_model_round"][(model, round_index)][pb]
                primary_by_model_round_rows.append({
                    "teacher_model": model,
                    "round_index": round_index,
                    "primary_behavior": pb,
                    "count": count,
                    "rate_within_model_round": round3(safe_rate(count, total)),
                })
    write_csv(
        OUTPUT_DIR / "primary_by_model_round.csv",
        primary_by_model_round_rows,
        ["teacher_model", "round_index", "primary_behavior", "count", "rate_within_model_round"],
    )

    primary_by_action_rows = []
    for action in analysis["forced_actions"]:
        total = sum(analysis["primary_by_forced_action"][action].values())
        for pb in PRIMARY_ORDER:
            count = analysis["primary_by_forced_action"][action][pb]
            primary_by_action_rows.append({
                "forced_action": action,
                "primary_behavior": pb,
                "count": count,
                "rate_within_action": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "primary_by_forced_action.csv",
        primary_by_action_rows,
        ["forced_action", "primary_behavior", "count", "rate_within_action"],
    )

    pq_by_action_rows = []
    messages_per_action = {}
    for action in analysis["forced_actions"]:
        messages_per_action[action] = sum(analysis["primary_by_forced_action"][action].values())
        for pq in PQ_ORDER:
            count = analysis["pq_by_forced_action"][action][pq]
            pq_by_action_rows.append({
                "forced_action": action,
                "pq_tag": pq,
                "count": count,
                "rate_per_message": round3(safe_rate(count, messages_per_action[action])),
            })
    write_csv(
        OUTPUT_DIR / "pq_by_forced_action.csv",
        pq_by_action_rows,
        ["forced_action", "pq_tag", "count", "rate_per_message"],
    )

    secondary_by_action_round_rows = []
    for action in analysis["forced_actions"]:
        for round_index in sorted(analysis["annotated_by_round"].keys()):
            total_messages = sum(analysis["primary_by_forced_action_round"][(action, round_index)].values())
            for sb in SECONDARY_ORDER:
                count = analysis["secondary_by_forced_action_round"][(action, round_index)][sb]
                secondary_by_action_round_rows.append({
                    "forced_action": action,
                    "round_index": round_index,
                    "secondary_behavior": sb,
                    "count": count,
                    "rate_per_message": round3(safe_rate(count, total_messages)),
                })
    write_csv(
        OUTPUT_DIR / "secondary_by_forced_action_round.csv",
        secondary_by_action_round_rows,
        ["forced_action", "round_index", "secondary_behavior", "count", "rate_per_message"],
    )

    next_turn_all_rows = []
    for pb in PRIMARY_ORDER:
        stats = analysis["next_turn_all"][pb]
        next_turn_all_rows.append({
            "primary_behavior": pb,
            "n": stats["n"],
            "avg_score_delta": round3(safe_rate(stats["delta_sum"], stats["n"])),
            "improve_rate": round3(safe_rate(stats["improve"], stats["n"])),
            "next_pass_rate": round3(safe_rate(stats["next_pass"], stats["n"])),
        })
    write_csv(
        OUTPUT_DIR / "next_turn_effect_by_primary_all.csv",
        next_turn_all_rows,
        ["primary_behavior", "n", "avg_score_delta", "improve_rate", "next_pass_rate"],
    )

    next_turn_non_ceiling_rows = []
    for pb in PRIMARY_ORDER:
        stats = analysis["next_turn_non_ceiling"][pb]
        next_turn_non_ceiling_rows.append({
            "primary_behavior": pb,
            "n": stats["n"],
            "avg_score_delta": round3(safe_rate(stats["delta_sum"], stats["n"])),
            "improve_rate": round3(safe_rate(stats["improve"], stats["n"])),
            "next_pass_rate": round3(safe_rate(stats["next_pass"], stats["n"])),
        })
    write_csv(
        OUTPUT_DIR / "next_turn_effect_by_primary_non_ceiling.csv",
        next_turn_non_ceiling_rows,
        ["primary_behavior", "n", "avg_score_delta", "improve_rate", "next_pass_rate"],
    )

    next_turn_non_ceiling_model_rows = []
    for model in analysis["teacher_models"]:
        for pb in PRIMARY_ORDER:
            stats = analysis["next_turn_non_ceiling_by_model"][(model, pb)]
            next_turn_non_ceiling_model_rows.append({
                "teacher_model": model,
                "primary_behavior": pb,
                "n": stats["n"],
                "avg_score_delta": round3(safe_rate(stats["delta_sum"], stats["n"])),
                "improve_rate": round3(safe_rate(stats["improve"], stats["n"])),
                "next_pass_rate": round3(safe_rate(stats["next_pass"], stats["n"])),
            })
    write_csv(
        OUTPUT_DIR / "next_turn_effect_by_primary_non_ceiling_by_model.csv",
        next_turn_non_ceiling_model_rows,
        ["teacher_model", "primary_behavior", "n", "avg_score_delta", "improve_rate", "next_pass_rate"],
    )

    trajectory_overall_rows = []
    total_traj = sum(analysis["trajectory_overall"].values())
    for seq, count in analysis["trajectory_overall"].most_common():
        trajectory_overall_rows.append({
            "trajectory": seq,
            "count": count,
            "rate": round3(safe_rate(count, total_traj)),
        })
    write_csv(OUTPUT_DIR / "trajectory_primary_overall.csv", trajectory_overall_rows, ["trajectory", "count", "rate"])

    trajectory_by_model_rows = []
    for model in analysis["teacher_models"]:
        total = sum(analysis["trajectory_by_model"][model].values())
        for seq, count in analysis["trajectory_by_model"][model].most_common():
            trajectory_by_model_rows.append({
                "teacher_model": model,
                "trajectory": seq,
                "count": count,
                "rate_within_model": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_by_model.csv",
        trajectory_by_model_rows,
        ["teacher_model", "trajectory", "count", "rate_within_model"],
    )

    trajectory_by_action_rows = []
    for action in analysis["forced_actions"]:
        total = sum(analysis["trajectory_by_forced_action"][action].values())
        for seq, count in analysis["trajectory_by_forced_action"][action].most_common():
            trajectory_by_action_rows.append({
                "forced_action": action,
                "trajectory": seq,
                "count": count,
                "rate_within_action": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_by_forced_action.csv",
        trajectory_by_action_rows,
        ["forced_action", "trajectory", "count", "rate_within_action"],
    )

    trajectory_by_action_top_rows = []
    for action in analysis["forced_actions"]:
        total = sum(analysis["trajectory_by_forced_action"][action].values())
        for rank, (seq, count) in enumerate(analysis["trajectory_by_forced_action"][action].most_common(10), start=1):
            trajectory_by_action_top_rows.append({
                "forced_action": action,
                "rank": rank,
                "trajectory": seq,
                "count": count,
                "rate_within_action": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_by_forced_action_top.csv",
        trajectory_by_action_top_rows,
        ["forced_action", "rank", "trajectory", "count", "rate_within_action"],
    )

    trajectory_by_action_model_rows = []
    for action in analysis["forced_actions"]:
        for model in analysis["teacher_models"]:
            total = sum(analysis["trajectory_by_forced_action_model"][(action, model)].values())
            for seq, count in analysis["trajectory_by_forced_action_model"][(action, model)].most_common():
                trajectory_by_action_model_rows.append({
                    "forced_action": action,
                    "teacher_model": model,
                    "trajectory": seq,
                    "count": count,
                    "rate_within_action_model": round3(safe_rate(count, total)),
                })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_by_forced_action_model.csv",
        trajectory_by_action_model_rows,
        ["forced_action", "teacher_model", "trajectory", "count", "rate_within_action_model"],
    )

    trajectory3_overall_rows = []
    total_traj3 = sum(analysis["trajectory3_overall"].values())
    for seq, count in analysis["trajectory3_overall"].most_common():
        trajectory3_overall_rows.append({
            "trajectory_first3": seq,
            "count": count,
            "rate": round3(safe_rate(count, total_traj3)),
        })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_first3_overall.csv",
        trajectory3_overall_rows,
        ["trajectory_first3", "count", "rate"],
    )

    trajectory3_by_action_rows = []
    for action in analysis["forced_actions"]:
        total = sum(analysis["trajectory3_by_forced_action"][action].values())
        for seq, count in analysis["trajectory3_by_forced_action"][action].most_common():
            trajectory3_by_action_rows.append({
                "forced_action": action,
                "trajectory_first3": seq,
                "count": count,
                "rate_within_action": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_first3_by_forced_action.csv",
        trajectory3_by_action_rows,
        ["forced_action", "trajectory_first3", "count", "rate_within_action"],
    )

    trajectory3_by_action_top_rows = []
    for action in analysis["forced_actions"]:
        total = sum(analysis["trajectory3_by_forced_action"][action].values())
        for rank, (seq, count) in enumerate(analysis["trajectory3_by_forced_action"][action].most_common(10), start=1):
            trajectory3_by_action_top_rows.append({
                "forced_action": action,
                "rank": rank,
                "trajectory_first3": seq,
                "count": count,
                "rate_within_action": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_first3_by_forced_action_top.csv",
        trajectory3_by_action_top_rows,
        ["forced_action", "rank", "trajectory_first3", "count", "rate_within_action"],
    )

    trajectory3_by_action_model_rows = []
    for action in analysis["forced_actions"]:
        for model in analysis["teacher_models"]:
            total = sum(analysis["trajectory3_by_forced_action_model"][(action, model)].values())
            for seq, count in analysis["trajectory3_by_forced_action_model"][(action, model)].most_common():
                trajectory3_by_action_model_rows.append({
                    "forced_action": action,
                    "teacher_model": model,
                    "trajectory_first3": seq,
                    "count": count,
                    "rate_within_action_model": round3(safe_rate(count, total)),
                })
    write_csv(
        OUTPUT_DIR / "trajectory_primary_first3_by_forced_action_model.csv",
        trajectory3_by_action_model_rows,
        ["forced_action", "teacher_model", "trajectory_first3", "count", "rate_within_action_model"],
    )

    transition_overall_rows = []
    total_transitions = sum(analysis["transition_overall"].values())
    for pair, count in analysis["transition_overall"].most_common():
        transition_overall_rows.append({
            "transition": pair,
            "count": count,
            "rate": round3(safe_rate(count, total_transitions)),
        })
    write_csv(OUTPUT_DIR / "primary_transitions_overall.csv", transition_overall_rows, ["transition", "count", "rate"])

    transition_by_model_rows = []
    for model in analysis["teacher_models"]:
        total = sum(analysis["transition_by_model"][model].values())
        for pair, count in analysis["transition_by_model"][model].most_common():
            transition_by_model_rows.append({
                "teacher_model": model,
                "transition": pair,
                "count": count,
                "rate_within_model": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "primary_transitions_by_model.csv",
        transition_by_model_rows,
        ["teacher_model", "transition", "count", "rate_within_model"],
    )

    transition_by_action_rows = []
    for action in analysis["forced_actions"]:
        total = sum(analysis["transition_by_forced_action"][action].values())
        for pair, count in analysis["transition_by_forced_action"][action].most_common():
            transition_by_action_rows.append({
                "forced_action": action,
                "transition": pair,
                "count": count,
                "rate_within_action": round3(safe_rate(count, total)),
            })
    write_csv(
        OUTPUT_DIR / "primary_transitions_by_forced_action.csv",
        transition_by_action_rows,
        ["forced_action", "transition", "count", "rate_within_action"],
    )

    student_pass_rows = []
    for model in analysis["teacher_models"]:
        for round_index in sorted({k[1] for k in analysis["student_pass_rate_by_model_round"].keys()}):
            stats = analysis["student_pass_rate_by_model_round"][(model, round_index)]
            student_pass_rows.append({
                "teacher_model": model,
                "round_index": round_index,
                "n": stats["n"],
                "pass_rate": round3(safe_rate(stats["pass"], stats["n"])),
                "avg_verifier_score": round3(safe_rate(stats["score_sum"], stats["n"])),
            })
    write_csv(
        OUTPUT_DIR / "student_outcomes_by_model_round.csv",
        student_pass_rows,
        ["teacher_model", "round_index", "n", "pass_rate", "avg_verifier_score"],
    )

    final_outcome_rows = []
    for model in analysis["teacher_models"]:
        stats = analysis["final_outcome_by_model"][model]
        first_pass_rounds = stats["first_pass_rounds"]
        final_outcome_rows.append({
            "teacher_model": model,
            "n": stats["n"],
            "final_pass_rate": round3(safe_rate(stats["pass"], stats["n"])),
            "final_avg_verifier_score": round3(safe_rate(stats["score_sum"], stats["n"])),
            "mean_first_pass_round": round3(mean(first_pass_rounds)) if first_pass_rounds else 0.0,
            "first_pass_coverage": round3(safe_rate(len(first_pass_rounds), stats["n"])),
        })
    write_csv(
        OUTPUT_DIR / "final_student_outcomes_by_model.csv",
        final_outcome_rows,
        ["teacher_model", "n", "final_pass_rate", "final_avg_verifier_score", "mean_first_pass_round", "first_pass_coverage"],
    )

    model_profile_rows = []
    for model in analysis["teacher_models"]:
        total = sum(analysis["primary_by_model"][model].values())
        row = {
            "teacher_model": model,
            "messages": total,
        }
        for key in PRIMARY_ORDER + ["SB_HIGH_DISCLOSURE", "SB_SOCRATIC_PROMPT", "SB_TEST_OR_TRACE"] + PQ_ORDER:
            if key in PRIMARY_ORDER:
                value = analysis["primary_by_model"][model][key]
            elif key in PQ_ORDER:
                value = analysis["pq_by_model"][model][key]
            else:
                value = analysis["secondary_by_model"][model][key]
            row[f"{key}_rate"] = round3(safe_rate(value, total))
        model_profile_rows.append(row)
    write_csv(
        OUTPUT_DIR / "model_behavior_profile.csv",
        model_profile_rows,
        ["teacher_model", "messages"]
        + [f"{key}_rate" for key in PRIMARY_ORDER + ["SB_HIGH_DISCLOSURE", "SB_SOCRATIC_PROMPT", "SB_TEST_OR_TRACE"] + PQ_ORDER],
    )

    summary_lines = []
    summary_lines.append("# Teacher Behavior Analysis Summary")
    summary_lines.append("")
    summary_lines.append(f"- Records: {overview['record_count']}")
    summary_lines.append(f"- Problems: {overview['problem_count']}")
    summary_lines.append(f"- Teacher models: {overview['teacher_model_count']}")
    summary_lines.append(f"- Annotated teacher messages: {overview['annotated_messages']}")
    summary_lines.append("")
    summary_lines.append("## Top Primary Behaviors")
    for row in primary_rows:
        summary_lines.append(f"- {row['primary_behavior']}: {row['count']} ({row['rate']:.3f})")
    summary_lines.append("")
    summary_lines.append("## Next-Turn Effect (Non-Ceiling)")
    for row in next_turn_non_ceiling_rows:
        summary_lines.append(
            f"- {row['primary_behavior']}: n={row['n']}, avg_delta={row['avg_score_delta']:.3f}, "
            f"improve_rate={row['improve_rate']:.3f}, next_pass_rate={row['next_pass_rate']:.3f}"
        )
    summary_lines.append("")
    summary_lines.append("## Final Student Outcomes by Model")
    for row in final_outcome_rows:
        summary_lines.append(
            f"- {row['teacher_model']}: final_pass_rate={row['final_pass_rate']:.3f}, "
            f"final_avg_score={row['final_avg_verifier_score']:.3f}, "
            f"mean_first_pass_round={row['mean_first_pass_round']:.3f}"
        )
    (OUTPUT_DIR / "summary.md").write_text("\n".join(summary_lines), encoding="utf-8")


def main() -> None:
    records = load_records(INPUT_PATH)
    analysis = build_analysis(records)
    export_analysis(analysis)
    print(f"Analysis complete. Outputs written to: {OUTPUT_DIR}")
    print(f"Records: {analysis['record_count']} | Annotated messages: {analysis['annotated_messages']}")


if __name__ == "__main__":
    main()
