import csv
from pathlib import Path


BASE = Path("analysis_outputs/teacher_behavior_analysis")
OUT_PATH = BASE / "results_figures_tables.tex"
CURATED_OUT_PATH = BASE / "results_main_figures_tables.tex"
OVERALL_OUT_PATH = BASE / "results_overall_figures_tables.tex"
MODEL_OUT_PATH = BASE / "results_model_profile_figures_tables.tex"
ROUND_OUT_PATH = BASE / "results_round_evolution_figures_tables.tex"
ERROR_OUT_PATH = BASE / "results_error_condition_figures_tables.tex"
TRAJECTORY_OUT_PATH = BASE / "results_trajectory_figures_tables.tex"
IMPROVEMENT_OUT_PATH = BASE / "results_improvement_figures_tables.tex"
LABELED_PATH = Path("teacher_student_log_test5_plus_round5_labeled.jsonl")


MODEL_LABELS = {
    "deepseek-v3.2": "DeepSeek",
    "glm-5": "GLM",
    "kimi-k2.5": "Kimi",
    "qwen3-235b-a22b-instruct-2507": "Qwen",
}

PRIMARY_SHORT = {
    "PB1_DIAGNOSE_BASIC": "PB1",
    "PB2_DIAGNOSE_LOGIC": "PB2",
    "PB3_STRATEGY_REDIRECT": "PB3",
    "PB4_CONCEPT_SCAFFOLD": "PB4",
    "PB5_DIRECT_PATCH": "PB5",
    "PB6_VALIDATE_CONFIRM": "PB6",
}

PRIMARY_LONG = {
    "PB1_DIAGNOSE_BASIC": "PB1 Basic Diagnosis",
    "PB2_DIAGNOSE_LOGIC": "PB2 Logic Diagnosis",
    "PB3_STRATEGY_REDIRECT": "PB3 Strategy Redirect",
    "PB4_CONCEPT_SCAFFOLD": "PB4 Concept Scaffold",
    "PB5_DIRECT_PATCH": "PB5 Direct Patch",
    "PB6_VALIDATE_CONFIRM": "PB6 Validate/Confirm",
}

PQ_LABELS = {
    "PQ_CALIBRATED_SUPPORT": "Calibrated",
    "PQ_STUDENT_AGENCY_SUPPORT": "Agency",
    "PQ_PROCESS_ORIENTED": "Process",
    "PQ_OVERREVEALING": "Overreveal",
}

FORCED_ACTION_LABELS = {
    "condition_logic_fail": "Condition logic fail",
    "edge_case_missing": "Edge-case missing",
    "index_out_of_bounds": "Index out of bounds",
    "logic_bug": "Logic bug",
    "loop_construction_fail": "Loop construction fail",
    "misinterpret_problem": "Misinterpret problem",
    "syntax_error": "Syntax error",
    "type_mismatch": "Type mismatch",
    "wrong_data_structure": "Wrong data structure",
    "wrong_invariant": "Wrong invariant",
}

SECONDARY_SHORT = {
    "SB_SOCRATIC_PROMPT": "Socratic",
    "SB_TEST_OR_TRACE": "Test/Trace",
    "SB_SUBMIT_SIGNAL": "Submit",
    "SB_AFFECT_SUPPORT": "Affect",
}

SECONDARY_OVERALL_LABELS = {
    "SB_STUDENT_STATE_GROUNDED": "Student-State Grounded",
    "SB_AFFECT_SUPPORT": "Affective Support",
    "SB_EFFICIENCY_ALERT": "Efficiency Alert",
    "SB_SUBMIT_SIGNAL": "Submit Signal",
    "SB_TEST_OR_TRACE": "Test-or-Trace Prompt",
    "SB_SOCRATIC_PROMPT": "Socratic Prompt",
    "SB_CONCEPT_LINKING": "Concept Linking",
    "SB_ERROR_LOCALIZATION": "Error Localization",
    "SB_EDGE_CASE_CHECK": "Edge-Case Check",
    "SB_CODE_CLEANUP": "Code Cleanup",
    "SB_HIGH_DISCLOSURE": "High Disclosure",
    "SB_METACOG_PROMPT": "Metacognitive Prompt",
}


def read_csv(path):
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def fmt_pct(x):
    return f"{100 * float(x):.1f}"


def fmt_float(x, digits=2):
    return f"{float(x):.{digits}f}"


def trajectory_short(text):
    out = text
    for full, short in PRIMARY_SHORT.items():
        out = out.replace(full, short)
    return out


def trajectory_latex(text):
    parts = [PRIMARY_SHORT.get(p.strip(), p.strip()) for p in text.split("->")]
    return r" $\to$ ".join(parts)


def latex_escape(text):
    return (
        text.replace("\\", "\\textbackslash{}")
        .replace("_", "\\_")
        .replace("%", "\\%")
        .replace("&", "\\&")
        .replace("#", "\\#")
    )


def build_primary_overall(rows):
    lines = []
    for row in rows:
        label = PRIMARY_LONG[row["primary_behavior"]]
        rate = row.get("rate", row.get("rate_per_message"))
        lines.append(f"{latex_escape(label)} & {fmt_pct(rate)}\\% \\\\")
    return "\n".join(lines)


def build_pq_overall(rows):
    order = [
        "PQ_CALIBRATED_SUPPORT",
        "PQ_STUDENT_AGENCY_SUPPORT",
        "PQ_PROCESS_ORIENTED",
        "PQ_OVERREVEALING",
    ]
    by_tag = {r["pq_tag"]: r for r in rows}
    lines = []
    for tag in order:
        row = by_tag[tag]
        lines.append(f"{latex_escape(PQ_LABELS[tag])} & {fmt_pct(row['rate_per_message'])}\\% \\\\")
    return "\n".join(lines)


def build_secondary_overall_table(rows):
    order = [
        "SB_STUDENT_STATE_GROUNDED",
        "SB_AFFECT_SUPPORT",
        "SB_EFFICIENCY_ALERT",
        "SB_SUBMIT_SIGNAL",
        "SB_TEST_OR_TRACE",
        "SB_SOCRATIC_PROMPT",
        "SB_CONCEPT_LINKING",
        "SB_ERROR_LOCALIZATION",
        "SB_EDGE_CASE_CHECK",
        "SB_CODE_CLEANUP",
        "SB_HIGH_DISCLOSURE",
        "SB_METACOG_PROMPT",
    ]
    by_tag = {r["secondary_behavior"]: r for r in rows}
    lines = []
    for tag in order:
        r = by_tag[tag]
        lines.append(f"{latex_escape(SECONDARY_OVERALL_LABELS[tag])} & {fmt_pct(r['rate_per_message'])}\\% \\\\")
    return "\n".join(lines)


def build_secondary_overall_plot(rows):
    order = [
        "SB_STUDENT_STATE_GROUNDED",
        "SB_AFFECT_SUPPORT",
        "SB_EFFICIENCY_ALERT",
        "SB_SUBMIT_SIGNAL",
        "SB_TEST_OR_TRACE",
        "SB_SOCRATIC_PROMPT",
        "SB_CONCEPT_LINKING",
        "SB_ERROR_LOCALIZATION",
        "SB_EDGE_CASE_CHECK",
        "SB_CODE_CLEANUP",
        "SB_HIGH_DISCLOSURE",
        "SB_METACOG_PROMPT",
    ]
    by_tag = {r["secondary_behavior"]: r for r in rows}
    coords = " ".join(
        f"({SECONDARY_OVERALL_LABELS[tag]},{100*float(by_tag[tag]['rate_per_message']):.1f})"
        for tag in order
    )
    return f"\\addplot coordinates {{{coords}}};"


def aggregate_first3_overall():
    import json
    from collections import Counter

    primary = Counter()
    secondary = Counter()
    pq = Counter()
    total = 0
    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            for teacher in obj["teachers"]:
                for r in teacher["rounds"]:
                    if r.get("round_index", 0) <= 3 and r.get("annotation"):
                        total += 1
                        ann = r["annotation"]
                        primary[ann["primary_behavior"]] += 1
                        for sb in ann["secondary_behaviors"]:
                            secondary[sb] += 1
                        for tag in ann["pedagogical_quality_tags"]:
                            pq[tag] += 1

    primary_rows = [
        {"primary_behavior": pb, "rate": primary[pb] / total}
        for pb in PRIMARY_SHORT.keys()
    ]
    secondary_rows = [
        {"secondary_behavior": sb, "rate_per_message": secondary[sb] / total}
        for sb in SECONDARY_OVERALL_LABELS.keys()
    ]
    pq_rows = [
        {"pq_tag": tag, "rate_per_message": pq[tag] / total}
        for tag in [
            "PQ_CALIBRATED_SUPPORT",
            "PQ_STUDENT_AGENCY_SUPPORT",
            "PQ_PROCESS_ORIENTED",
            "PQ_OVERREVEALING",
        ]
    ]
    return total, primary_rows, secondary_rows, pq_rows


def aggregate_first3_by_model():
    import json
    from collections import Counter, defaultdict

    model_order = [
        "deepseek-v3.2",
        "glm-5",
        "kimi-k2.5",
        "qwen3-235b-a22b-instruct-2507",
    ]
    primary = defaultdict(Counter)
    secondary = defaultdict(Counter)
    pq = defaultdict(Counter)
    totals = Counter()

    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            for teacher in obj["teachers"]:
                model = teacher["teacher_model"]
                for r in teacher["rounds"]:
                    if r.get("round_index", 0) <= 3 and r.get("annotation"):
                        totals[model] += 1
                        ann = r["annotation"]
                        primary[model][ann["primary_behavior"]] += 1
                        for sb in ann["secondary_behaviors"]:
                            secondary[model][sb] += 1
                        for tag in ann["pedagogical_quality_tags"]:
                            pq[model][tag] += 1

    primary_rows = []
    pq_rows = []
    secondary_rows = []
    selected_secondary = [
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

    for model in model_order:
        total = totals[model]
        for pb in PRIMARY_SHORT.keys():
            primary_rows.append(
                {
                    "teacher_model": model,
                    "primary_behavior": pb,
                    "rate_within_model": primary[model][pb] / total,
                }
            )
        for tag in [
            "PQ_CALIBRATED_SUPPORT",
            "PQ_STUDENT_AGENCY_SUPPORT",
            "PQ_PROCESS_ORIENTED",
            "PQ_OVERREVEALING",
        ]:
            pq_rows.append(
                {
                    "teacher_model": model,
                    "pq_tag": tag,
                    "rate_per_message": pq[model][tag] / total,
                }
            )
        for sb in selected_secondary:
            secondary_rows.append(
                {
                    "teacher_model": model,
                    "secondary_behavior": sb,
                    "rate_per_message": secondary[model][sb] / total,
                }
            )

    return totals, primary_rows, pq_rows, secondary_rows


def aggregate_first3_by_round():
    import json
    from collections import Counter, defaultdict

    primary = defaultdict(Counter)
    secondary = defaultdict(Counter)
    student_outcomes = defaultdict(lambda: {"n": 0, "pass": 0, "score_sum": 0.0})

    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            for teacher in obj["teachers"]:
                model = teacher["teacher_model"]
                for r in teacher["rounds"]:
                    round_idx = r.get("round_index", 0)
                    if round_idx <= 3 and r.get("annotation"):
                        ann = r["annotation"]
                        primary[round_idx][ann["primary_behavior"]] += 1
                        for sb in ann["secondary_behaviors"]:
                            secondary[round_idx][sb] += 1
                        student_outcomes[(model, round_idx)]["n"] += 1
                        student_outcomes[(model, round_idx)]["pass"] += 1 if r.get("verifier_passed") else 0
                        student_outcomes[(model, round_idx)]["score_sum"] += float(r.get("verifier_score") or 0.0)

    primary_rows = []
    secondary_rows = []
    selected_secondary = [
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
    for round_idx in [1, 2, 3]:
        total = sum(primary[round_idx].values())
        for pb in PRIMARY_SHORT.keys():
            primary_rows.append(
                {
                    "round_index": round_idx,
                    "primary_behavior": pb,
                    "rate_within_round": primary[round_idx][pb] / total,
                }
            )
        for sb in selected_secondary:
            secondary_rows.append(
                {
                    "round_index": round_idx,
                    "secondary_behavior": sb,
                    "rate_per_message": secondary[round_idx][sb] / total,
                }
            )

    student_rows = []
    for model in ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]:
        for round_idx in [1, 2, 3]:
            entry = student_outcomes[(model, round_idx)]
            n = entry["n"]
            student_rows.append(
                {
                    "teacher_model": model,
                    "round_index": round_idx,
                    "pass_rate": entry["pass"] / n,
                    "avg_verifier_score": entry["score_sum"] / n,
                }
            )
    return primary_rows, secondary_rows, student_rows


def aggregate_first3_by_error():
    import json
    from collections import Counter, defaultdict

    primary = defaultdict(Counter)
    pq = defaultdict(Counter)
    totals = Counter()

    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            action = obj["forced_action"]
            for teacher in obj["teachers"]:
                for r in teacher["rounds"]:
                    if r.get("round_index", 0) <= 3 and r.get("annotation"):
                        totals[action] += 1
                        ann = r["annotation"]
                        primary[action][ann["primary_behavior"]] += 1
                        for tag in ann["pedagogical_quality_tags"]:
                            pq[action][tag] += 1

    actions = list(FORCED_ACTION_LABELS.keys())
    primary_rows = []
    pq_rows = []
    for action in actions:
        total = totals[action]
        for pb in PRIMARY_SHORT.keys():
            primary_rows.append(
                {
                    "forced_action": action,
                    "primary_behavior": pb,
                    "rate_within_action": primary[action][pb] / total,
                }
            )
        for tag in [
            "PQ_CALIBRATED_SUPPORT",
            "PQ_STUDENT_AGENCY_SUPPORT",
            "PQ_PROCESS_ORIENTED",
            "PQ_OVERREVEALING",
        ]:
            pq_rows.append(
                {
                    "forced_action": action,
                    "pq_tag": tag,
                    "rate_per_message": pq[action][tag] / total,
                }
            )
    return primary_rows, pq_rows


def aggregate_first3_trajectories_by_error_and_model():
    import json
    from collections import Counter, defaultdict

    counter = defaultdict(Counter)
    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            action = obj["forced_action"]
            for teacher in obj["teachers"]:
                model = teacher["teacher_model"]
                seq = []
                for r in teacher["rounds"]:
                    if r.get("round_index", 0) <= 3 and r.get("annotation"):
                        seq.append(r["annotation"]["primary_behavior"])
                if len(seq) == 3:
                    counter[(action, model)][" -> ".join(seq)] += 1

    rows = []
    actions = ["syntax_error", "wrong_data_structure", "wrong_invariant", "logic_bug"]
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    for action in actions:
        for model in models:
            counts = counter[(action, model)]
            if not counts:
                continue
            total = sum(counts.values())
            traj, count = counts.most_common(1)[0]
            rows.append(
                {
                    "forced_action": action,
                    "teacher_model": model,
                    "trajectory_first3": traj,
                    "count": count,
                    "rate_within_action_model": count / total,
                }
            )
    return rows


def aggregate_first3_trajectories_by_model():
    import json
    from collections import Counter, defaultdict

    counter = defaultdict(Counter)
    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            for teacher in obj["teachers"]:
                model = teacher["teacher_model"]
                seq = []
                for r in teacher["rounds"]:
                    if r.get("round_index", 0) <= 3 and r.get("annotation"):
                        seq.append(r["annotation"]["primary_behavior"])
                if len(seq) == 3:
                    counter[model][" -> ".join(seq)] += 1

    rows = []
    for model in MODEL_LABELS.keys():
        counts = counter[model]
        total = sum(counts.values())
        for trajectory, count in counts.most_common():
            rows.append(
                {
                    "teacher_model": model,
                    "trajectory_first3": trajectory,
                    "count": count,
                    "rate_within_model": count / total,
                }
            )
    return rows


def aggregate_first3_transitions_by_model():
    import json
    from collections import Counter, defaultdict

    counter = defaultdict(Counter)
    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            for teacher in obj["teachers"]:
                model = teacher["teacher_model"]
                seq = []
                for r in teacher["rounds"]:
                    if r.get("round_index", 0) <= 3 and r.get("annotation"):
                        seq.append(r["annotation"]["primary_behavior"])
                for a, b in zip(seq, seq[1:]):
                    counter[model][f"{a} -> {b}"] += 1

    rows = []
    for model in MODEL_LABELS.keys():
        counts = counter[model]
        total = sum(counts.values())
        for transition, count in counts.most_common():
            rows.append(
                {
                    "teacher_model": model,
                    "transition": transition,
                    "count": count,
                    "rate_within_model": count / total,
                }
            )
    return rows


def aggregate_first3_by_error_and_model():
    import json
    from collections import Counter, defaultdict

    primary = defaultdict(Counter)
    secondary = defaultdict(Counter)
    pq = defaultdict(Counter)
    totals = Counter()

    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            action = obj["forced_action"]
            for teacher in obj["teachers"]:
                model = teacher["teacher_model"]
                key = (action, model)
                for r in teacher["rounds"]:
                    if r.get("round_index", 0) <= 3 and r.get("annotation"):
                        totals[key] += 1
                        ann = r["annotation"]
                        primary[key][ann["primary_behavior"]] += 1
                        for sb in ann["secondary_behaviors"]:
                            secondary[key][sb] += 1
                        for tag in ann["pedagogical_quality_tags"]:
                            pq[key][tag] += 1

    primary_rows, secondary_rows, pq_rows = [], [], []
    for action in FORCED_ACTION_LABELS.keys():
        for model in MODEL_LABELS.keys():
            total = totals[(action, model)]
            if not total:
                continue
            for pb in PRIMARY_SHORT.keys():
                primary_rows.append(
                    {
                        "forced_action": action,
                        "teacher_model": model,
                        "primary_behavior": pb,
                        "rate_per_message": primary[(action, model)][pb] / total,
                    }
                )
            for sb in SECONDARY_OVERALL_LABELS.keys():
                secondary_rows.append(
                    {
                        "forced_action": action,
                        "teacher_model": model,
                        "secondary_behavior": sb,
                        "rate_per_message": secondary[(action, model)][sb] / total,
                    }
                )
            for tag in [
                "PQ_CALIBRATED_SUPPORT",
                "PQ_STUDENT_AGENCY_SUPPORT",
                "PQ_PROCESS_ORIENTED",
                "PQ_OVERREVEALING",
            ]:
                pq_rows.append(
                    {
                        "forced_action": action,
                        "teacher_model": model,
                        "pq_tag": tag,
                        "rate_per_message": pq[(action, model)][tag] / total,
                    }
                )
    return primary_rows, secondary_rows, pq_rows


def aggregate_first3_by_error_model_round():
    import json
    from collections import Counter, defaultdict

    secondary = defaultdict(Counter)
    pq = defaultdict(Counter)
    totals = Counter()

    with LABELED_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            obj = json.loads(line)
            action = obj["forced_action"]
            for teacher in obj["teachers"]:
                model = teacher["teacher_model"]
                for r in teacher["rounds"]:
                    round_idx = r.get("round_index", 0)
                    if round_idx <= 3 and r.get("annotation"):
                        key = (action, model, round_idx)
                        totals[key] += 1
                        ann = r["annotation"]
                        for sb in ann["secondary_behaviors"]:
                            secondary[key][sb] += 1
                        for tag in ann["pedagogical_quality_tags"]:
                            pq[key][tag] += 1

    secondary_rows, pq_rows = [], []
    for action in FORCED_ACTION_LABELS.keys():
        for model in MODEL_LABELS.keys():
            for round_idx in [1, 2, 3]:
                total = totals[(action, model, round_idx)]
                if not total:
                    continue
                for sb in SECONDARY_OVERALL_LABELS.keys():
                    secondary_rows.append(
                        {
                            "forced_action": action,
                            "teacher_model": model,
                            "round_index": round_idx,
                            "secondary_behavior": sb,
                            "rate_per_message": secondary[(action, model, round_idx)][sb] / total,
                        }
                    )
                for tag in [
                    "PQ_CALIBRATED_SUPPORT",
                    "PQ_STUDENT_AGENCY_SUPPORT",
                    "PQ_PROCESS_ORIENTED",
                    "PQ_OVERREVEALING",
                ]:
                    pq_rows.append(
                        {
                            "forced_action": action,
                            "teacher_model": model,
                            "round_index": round_idx,
                            "pq_tag": tag,
                            "rate_per_message": pq[(action, model, round_idx)][tag] / total,
                        }
                    )
    return secondary_rows, pq_rows


def build_primary_model_plot(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    labels = list(PRIMARY_SHORT.keys())
    data = {(r["teacher_model"], r["primary_behavior"]): float(r["rate_within_model"]) for r in rows}
    series = []
    for pb in labels:
        coords = " ".join(
            f"({MODEL_LABELS[m]},{100*data[(m,pb)]:.1f})" for m in models
        )
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_pq_model_plot(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    tags = [
        "PQ_CALIBRATED_SUPPORT",
        "PQ_STUDENT_AGENCY_SUPPORT",
        "PQ_PROCESS_ORIENTED",
        "PQ_OVERREVEALING",
    ]
    data = {(r["teacher_model"], r["pq_tag"]): float(r["rate_per_message"]) for r in rows}
    series = []
    for tag in tags:
        coords = " ".join(
            f"({MODEL_LABELS[m]},{100*data[(m,tag)]:.1f})" for m in models
        )
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_final_outcomes_table(rows):
    model_order = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    by_model = {r["teacher_model"]: r for r in rows}
    lines = []
    for model in model_order:
        r = by_model[model]
        lines.append(
            f"{MODEL_LABELS[model]} & {fmt_pct(r['final_pass_rate'])}\\% & "
            f"{fmt_float(r['final_avg_verifier_score'])} & "
            f"{fmt_float(r['mean_first_pass_round'],3)} & "
            f"{fmt_pct(r['first_pass_coverage'])}\\% \\\\"
        )
    return "\n".join(lines)


def build_round_pass_plot(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {(r["teacher_model"], int(r["round_index"])): float(r["pass_rate"]) for r in rows}
    series = []
    for model in models:
        coords = " ".join(f"({rnd},{100*data[(model,rnd)]:.1f})" for rnd in [1, 2, 3, 4, 5])
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_next_turn_delta_plot(rows):
    order = list(PRIMARY_SHORT.keys())
    by_pb = {r["primary_behavior"]: r for r in rows}
    coords = " ".join(
        f"({PRIMARY_SHORT[pb]},{float(by_pb[pb]['avg_score_delta']):.3f})" for pb in order
    )
    return f"\\addplot coordinates {{{coords}}};"


def build_next_turn_pass_table(rows):
    order = list(PRIMARY_SHORT.keys())
    by_pb = {r["primary_behavior"]: r for r in rows}
    lines = []
    for pb in order:
        r = by_pb[pb]
        lines.append(
            f"{PRIMARY_LONG[pb]} & {r['n']} & {fmt_float(r['avg_score_delta'],3)} & "
            f"{fmt_pct(r['improve_rate'])}\\% & {fmt_pct(r['next_pass_rate'])}\\% \\\\"
        )
    return "\n".join(lines)


def build_next_turn_by_model_table(rows):
    model_order = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    pb_order = list(PRIMARY_SHORT.keys())
    data = {(r["teacher_model"], r["primary_behavior"]): r for r in rows}
    lines = []
    for model in model_order:
        for i, pb in enumerate(pb_order):
            prefix = MODEL_LABELS[model] if i == 0 else ""
            r = data[(model, pb)]
            lines.append(
                f"{prefix} & {PRIMARY_LONG[pb]} & {r['n']} & "
                f"{fmt_float(r['avg_score_delta'],3)} & "
                f"{fmt_pct(r['improve_rate'])}\\% & "
                f"{fmt_pct(r['next_pass_rate'])}\\% \\\\"
            )
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_top_trajectories_table(rows, top_n=8):
    lines = []
    for row in rows[:top_n]:
        lines.append(
            f"{trajectory_latex(row['trajectory_first3'])} & "
            f"{row['count']} & {fmt_pct(row['rate'])}\\% \\\\"
        )
    return "\n".join(lines)


def build_top_trajectory_by_error(rows):
    filtered = [r for r in rows if r["rank"] == "1"]
    order = list(FORCED_ACTION_LABELS.keys())
    by_action = {r["forced_action"]: r for r in filtered}
    lines = []
    for action in order:
        r = by_action[action]
        lines.append(
            f"{latex_escape(FORCED_ACTION_LABELS[action])} & "
            f"{trajectory_latex(r['trajectory_first3'])} & "
            f"{r['count']} & {fmt_pct(r['rate_within_action'])}\\% \\\\"
        )
    return "\n".join(lines)


def build_primary_key_plot(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    selected = [
        "PB3_STRATEGY_REDIRECT",
        "PB5_DIRECT_PATCH",
        "PB6_VALIDATE_CONFIRM",
    ]
    data = {(r["teacher_model"], r["primary_behavior"]): float(r["rate_within_model"]) for r in rows}
    series = []
    for pb in selected:
        coords = " ".join(f"({MODEL_LABELS[m]},{100*data[(m,pb)]:.1f})" for m in models)
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_pq_key_plot(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    selected = [
        "PQ_CALIBRATED_SUPPORT",
        "PQ_STUDENT_AGENCY_SUPPORT",
        "PQ_PROCESS_ORIENTED",
    ]
    data = {(r["teacher_model"], r["pq_tag"]): float(r["rate_per_message"]) for r in rows}
    series = []
    for tag in selected:
        coords = " ".join(f"({MODEL_LABELS[m]},{100*data[(m,tag)]:.1f})" for m in models)
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_primary_full_by_model_plot(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    selected = list(PRIMARY_SHORT.keys())
    data = {(r["teacher_model"], r["primary_behavior"]): float(r["rate_within_model"]) for r in rows}
    series = []
    for pb in selected:
        coords = " ".join(f"({MODEL_LABELS[m]},{100*data[(m,pb)]:.1f})" for m in models)
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_model_matrix_table(rows, key_field, value_field, order, label_map):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {(r["teacher_model"], r[key_field]): float(r[value_field]) for r in rows}
    lines = []
    for item in order:
        vals = [100 * data[(model, item)] for model in models]
        max_val = max(vals)
        formatted = []
        for v in vals:
            cell = f"{v:.1f}\\%"
            if abs(v - max_val) < 1e-9:
                cell = f"\\textbf{{{cell}}}"
            formatted.append(cell)
        lines.append(
            f"{label_map[item]} & " + " & ".join(formatted) + r" \\"
        )
    return "\n".join(lines)


def build_model_matrix_table_column_topk(rows, key_field, value_field, order, label_map, topk=3):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {(r["teacher_model"], r[key_field]): float(r[value_field]) for r in rows}

    thresholds = {}
    for model in models:
        vals = sorted((100 * data[(model, item)] for item in order), reverse=True)
        k = min(topk, len(vals))
        thresholds[model] = vals[k - 1] if k else None

    lines = []
    for item in order:
        formatted = []
        for model in models:
            v = 100 * data[(model, item)]
            cell = f"{v:.1f}\\%"
            if thresholds[model] is not None and v >= thresholds[model] - 1e-9:
                cell = f"\\textbf{{{cell}}}"
            formatted.append(cell)
        lines.append(
            f"{label_map[item]} & " + " & ".join(formatted) + r" \\"
        )
    return "\n".join(lines)


def build_primary_by_round_plot(rows):
    rounds = [1, 2, 3]
    data = {(int(r["round_index"]), r["primary_behavior"]): float(r["rate_within_round"]) for r in rows}
    series = []
    for pb in PRIMARY_SHORT.keys():
        coords = " ".join(f"({rnd},{100*data[(rnd,pb)]:.1f})" for rnd in rounds)
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_primary_round_table(rows):
    rounds = [1, 2, 3]
    data = {(int(r["round_index"]), r["primary_behavior"]): float(r["rate_within_round"]) for r in rows}
    thresholds = {}
    for rnd in rounds:
        vals = sorted((100 * data[(rnd, pb)] for pb in PRIMARY_SHORT.keys()), reverse=True)
        thresholds[rnd] = vals[0]
    lines = []
    for pb in PRIMARY_SHORT.keys():
        vals = [100 * data[(rnd, pb)] for rnd in rounds]
        formatted = []
        for rnd, v in zip(rounds, vals):
            cell = f"{v:.1f}\\%"
            if abs(v - thresholds[rnd]) < 1e-9:
                cell = f"\\textbf{{{cell}}}"
            formatted.append(cell)
        lines.append(f"{PRIMARY_LONG[pb]} & " + " & ".join(formatted) + r" \\")
    return "\n".join(lines)


def build_secondary_by_round_plot(rows):
    rounds = [1, 2, 3]
    label_map = SECONDARY_OVERALL_LABELS
    data = {(int(r["round_index"]), r["secondary_behavior"]): float(r["rate_per_message"]) for r in rows}
    series = []
    for sb in label_map.keys():
        coords = " ".join(f"({rnd},{100*data[(rnd,sb)]:.1f})" for rnd in rounds)
        series.append((label_map[sb], f"\\addplot coordinates {{{coords}}};"))
    return series


def build_secondary_round_table(rows):
    rounds = [1, 2, 3]
    order = list(SECONDARY_OVERALL_LABELS.keys())
    label_map = SECONDARY_OVERALL_LABELS
    data = {(int(r["round_index"]), r["secondary_behavior"]): float(r["rate_per_message"]) for r in rows}
    thresholds = {}
    for rnd in rounds:
        vals = sorted((100 * data[(rnd, sb)] for sb in order), reverse=True)
        thresholds[rnd] = vals[min(2, len(vals)-1)]
    lines = []
    for sb in order:
        vals = [100 * data[(rnd, sb)] for rnd in rounds]
        formatted = []
        for rnd, v in zip(rounds, vals):
            cell = f"{v:.1f}\\%"
            if v >= thresholds[rnd] - 1e-9:
                cell = f"\\textbf{{{cell}}}"
            formatted.append(cell)
        lines.append(f"{label_map[sb]} & " + " & ".join(formatted) + r" \\")
    return "\n".join(lines)


def build_student_pass_round_plot(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {(r["teacher_model"], int(r["round_index"])): float(r["pass_rate"]) for r in rows}
    series = []
    for model in models:
        coords = " ".join(f"({rnd},{100*data[(model,rnd)]:.1f})" for rnd in [1, 2, 3])
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_error_primary_plot(rows):
    selected_errors = ["syntax_error", "wrong_data_structure", "wrong_invariant", "logic_bug"]
    selected_pbs = list(PRIMARY_SHORT.keys())
    data = {(r["forced_action"], r["primary_behavior"]): float(r["rate_within_action"]) for r in rows}
    series = []
    for pb in selected_pbs:
        coords = " ".join(f"({FORCED_ACTION_LABELS[e]},{100*data[(e,pb)]:.1f})" for e in selected_errors)
        series.append(f"\\addplot coordinates {{{coords}}};")
    return "\n".join(series)


def build_error_primary_table(rows):
    actions = list(FORCED_ACTION_LABELS.keys())
    data = {(r["forced_action"], r["primary_behavior"]): float(r["rate_within_action"]) for r in rows}
    lines = []
    for action in actions:
        pb_order = [
            "PB1_DIAGNOSE_BASIC",
            "PB2_DIAGNOSE_LOGIC",
            "PB3_STRATEGY_REDIRECT",
            "PB5_DIRECT_PATCH",
            "PB6_VALIDATE_CONFIRM",
        ]
        vals = {pb: 100 * data[(action, pb)] for pb in pb_order}
        threshold = sorted(vals.values(), reverse=True)[2]
        formatted = []
        for pb in pb_order:
            cell = f"{vals[pb]:.1f}\\%"
            if vals[pb] >= threshold - 1e-9:
                cell = f"\\textbf{{{cell}}}"
            formatted.append(cell)
        lines.append(f"{FORCED_ACTION_LABELS[action]} & " + " & ".join(formatted) + r" \\")
    return "\n".join(lines)


def build_error_pq_table(rows):
    actions = list(FORCED_ACTION_LABELS.keys())
    data = {(r["forced_action"], r["pq_tag"]): float(r["rate_per_message"]) for r in rows}
    lines = []
    for action in actions:
        lines.append(
            f"{FORCED_ACTION_LABELS[action]} & "
            f"{100*data[(action,'PQ_CALIBRATED_SUPPORT')]:.1f}\\% & "
            f"{100*data[(action,'PQ_STUDENT_AGENCY_SUPPORT')]:.1f}\\% & "
            f"{100*data[(action,'PQ_PROCESS_ORIENTED')]:.1f}\\% & "
            f"{100*data[(action,'PQ_OVERREVEALING')]:.1f}\\% \\\\"
        )
    return "\n".join(lines)


def build_error_model_trajectory_table(rows):
    actions = ["syntax_error", "wrong_data_structure", "wrong_invariant", "logic_bug"]
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {(r["forced_action"], r["teacher_model"]): r for r in rows}
    lines = []
    for action in actions:
        for i, model in enumerate(models):
            prefix = FORCED_ACTION_LABELS[action] if i == 0 else ""
            r = data[(action, model)]
            lines.append(
                f"{latex_escape(prefix)} & {MODEL_LABELS[model]} & {trajectory_latex(r['trajectory_first3'])} & "
                f"{r['count']} & {fmt_pct(r['rate_within_action_model'])}\\% \\\\"
            )
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_error_model_matrix_table(rows, key_field, value_field, order, label_map, topk, selected_errors):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {(r["forced_action"], r["teacher_model"], r[key_field]): float(r[value_field]) for r in rows}
    lines = []
    for action in selected_errors:
        for i, model in enumerate(models):
            vals = [100 * data[(action, model, item)] for item in order]
            threshold = sorted(vals, reverse=True)[min(topk - 1, len(vals) - 1)]
            formatted = []
            for v in vals:
                cell = f"{v:.1f}\\%"
                if v >= threshold - 1e-9:
                    cell = f"\\textbf{{{cell}}}"
                formatted.append(cell)
            prefix = FORCED_ACTION_LABELS[action] if i == 0 else ""
            lines.append(f"{latex_escape(prefix)} & {MODEL_LABELS[model]} & " + " & ".join(formatted) + r" \\")
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_error_model_round_secondary_table(rows):
    selected_errors = ["syntax_error", "wrong_data_structure", "wrong_invariant", "logic_bug"]
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {
        (r["forced_action"], r["teacher_model"], int(r["round_index"]), r["secondary_behavior"]): float(r["rate_per_message"])
        for r in rows
    }
    lines = []
    for action in selected_errors:
        for i, model in enumerate(models):
            cells = []
            for round_idx in [1, 2, 3]:
                vals = [(sb, 100 * data[(action, model, round_idx, sb)]) for sb in SECONDARY_OVERALL_LABELS.keys()]
                sb, rate = max(vals, key=lambda x: x[1])
                cells.append(f"{SECONDARY_OVERALL_LABELS[sb]} ({rate:.1f}\\%)")
            prefix = FORCED_ACTION_LABELS[action] if i == 0 else ""
            lines.append(f"{latex_escape(prefix)} & {MODEL_LABELS[model]} & " + " & ".join(cells) + r" \\")
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_error_model_round_pq_table(rows):
    selected_errors = ["syntax_error", "wrong_data_structure", "wrong_invariant", "logic_bug"]
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {
        (r["forced_action"], r["teacher_model"], int(r["round_index"]), r["pq_tag"]): float(r["rate_per_message"])
        for r in rows
    }
    lines = []
    for action in selected_errors:
        for i, model in enumerate(models):
            vals = []
            for round_idx in [1, 2, 3]:
                vals.append(f"{100*data[(action, model, round_idx, 'PQ_STUDENT_AGENCY_SUPPORT')]:.1f}\\%")
                vals.append(f"{100*data[(action, model, round_idx, 'PQ_PROCESS_ORIENTED')]:.1f}\\%")
            prefix = FORCED_ACTION_LABELS[action] if i == 0 else ""
            lines.append(f"{latex_escape(prefix)} & {MODEL_LABELS[model]} & " + " & ".join(vals) + r" \\")
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_error_model_round_secondary_matrix_table(rows, round_idx, selected_errors):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    order = list(SECONDARY_OVERALL_LABELS.keys())
    data = {
        (r["forced_action"], r["teacher_model"], int(r["round_index"]), r["secondary_behavior"]): float(r["rate_per_message"])
        for r in rows
    }
    lines = []
    for action in selected_errors:
        for i, model in enumerate(models):
            vals = [100 * data[(action, model, round_idx, sb)] for sb in order]
            threshold = sorted(vals, reverse=True)[2]
            formatted = []
            for v in vals:
                cell = f"{v:.1f}\\%"
                if v >= threshold - 1e-9:
                    cell = f"\\textbf{{{cell}}}"
                formatted.append(cell)
            prefix = FORCED_ACTION_LABELS[action] if i == 0 else ""
            lines.append(f"{latex_escape(prefix)} & {MODEL_LABELS[model]} & " + " & ".join(formatted) + r" \\")
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_top_trajectory_by_model_table(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    grouped = {model: [] for model in models}
    for row in rows:
        grouped[row["teacher_model"]].append(row)

    lines = []
    for model in models:
        top = grouped[model][:3]
        for i, row in enumerate(top):
            prefix = MODEL_LABELS[model] if i == 0 else ""
            lines.append(
                f"{latex_escape(prefix)} & {trajectory_latex(row['trajectory_first3'])} & "
                f"{row['count']} & {fmt_pct(row['rate_within_model'])}\\% \\\\"
            )
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_top_transition_by_model_table(rows):
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    grouped = {model: [] for model in models}
    for row in rows:
        grouped[row["teacher_model"]].append(row)

    lines = []
    for model in models:
        top = grouped[model][:4]
        for i, row in enumerate(top):
            parts = [PRIMARY_SHORT.get(p.strip(), p.strip()) for p in row["transition"].split("->")]
            transition = r" $\to$ ".join(parts)
            prefix = MODEL_LABELS[model] if i == 0 else ""
            lines.append(
                f"{latex_escape(prefix)} & {transition} & {row['count']} & {fmt_pct(row['rate_within_model'])}\\% \\\\"
            )
        lines.append("\\midrule")
    if lines:
        lines.pop()
    return "\n".join(lines)


def build_secondary_model_round_table(rows):
    selected_behaviors = [
        "SB_SOCRATIC_PROMPT",
        "SB_TEST_OR_TRACE",
        "SB_SUBMIT_SIGNAL",
        "SB_AFFECT_SUPPORT",
    ]
    models = ["deepseek-v3.2", "glm-5", "kimi-k2.5", "qwen3-235b-a22b-instruct-2507"]
    data = {
        (r["teacher_model"], int(r["round_index"]), r["secondary_behavior"]): float(r["rate_per_message"])
        for r in rows
    }
    lines = []
    for sb in selected_behaviors:
        vals = []
        for model in models:
            vals.append(f"{fmt_pct(data[(model,1,sb)])}\\%")
            vals.append(f"{fmt_pct(data[(model,4,sb)])}\\%")
        lines.append(f"{SECONDARY_SHORT[sb]} & " + " & ".join(vals) + r" \\")
    return "\n".join(lines)


def build_secondary_error_round_table(rows):
    selected_errors = ["syntax_error", "wrong_data_structure", "wrong_invariant"]
    selected_behaviors = ["SB_SOCRATIC_PROMPT", "SB_TEST_OR_TRACE", "SB_SUBMIT_SIGNAL"]
    data = {
        (r["forced_action"], int(r["round_index"]), r["secondary_behavior"]): float(r["rate_per_message"])
        for r in rows
    }
    lines = []
    for action in selected_errors:
        for i, sb in enumerate(selected_behaviors):
            prefix = FORCED_ACTION_LABELS[action] if i == 0 else ""
            vals = [f"{fmt_pct(data[(action, rnd, sb)])}\\%" for rnd in [1, 2, 3, 4]]
            lines.append(f"{latex_escape(prefix)} & {SECONDARY_SHORT[sb]} & " + " & ".join(vals) + r" \\")
    return "\n".join(lines)


def main():
    primary_overall = read_csv(BASE / "primary_overall.csv")
    secondary_overall = read_csv(BASE / "secondary_overall.csv")
    pq_overall = read_csv(BASE / "pq_overall.csv")
    primary_by_model = read_csv(BASE / "primary_by_model.csv")
    pq_by_model = read_csv(BASE / "pq_by_model.csv")
    final_outcomes = read_csv(BASE / "final_student_outcomes_by_model.csv")
    outcomes_by_round = read_csv(BASE / "student_outcomes_by_model_round.csv")
    next_turn = read_csv(BASE / "next_turn_effect_by_primary_non_ceiling.csv")
    next_turn_by_model = read_csv(BASE / "next_turn_effect_by_primary_non_ceiling_by_model.csv")
    traj_overall = read_csv(BASE / "trajectory_primary_first3_overall.csv")
    traj_by_action = read_csv(BASE / "trajectory_primary_first3_by_forced_action_top.csv")
    sec_by_model_round = read_csv(BASE / "secondary_by_model_round.csv")
    sec_by_action_round = read_csv(BASE / "secondary_by_forced_action_round.csv")

    content = f"""% Auto-generated from analysis_outputs/teacher_behavior_analysis
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}
% \\usepackage{{pgfplots}}
% \\usepackage{{tabularx}}
% \\usepackage{{multirow}}
% \\pgfplotsset{{compat=1.18}}

% ---------- Overall Label Distributions ----------
\\begin{{table}}[t]
\\centering
\\small
\\begin{{minipage}}[t]{{0.48\\linewidth}}
\\centering
\\caption{{Overall primary-behavior distribution.}}
\\begin{{tabular}}{{lrr}}
\\toprule
Primary behavior & Count & Rate \\\\
\\midrule
{build_primary_overall(primary_overall)}
\\bottomrule
\\end{{tabular}}
\\end{{minipage}}
\\hfill
\\begin{{minipage}}[t]{{0.48\\linewidth}}
\\centering
\\caption{{Overall pedagogical-quality distribution.}}
\\begin{{tabular}}{{lrr}}
\\toprule
PQ tag & Count & Rate \\\\
\\midrule
{build_pq_overall(pq_overall)}
\\bottomrule
\\end{{tabular}}
\\end{{minipage}}
\\end{{table}}

% ---------- Primary by Model ----------
\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar stacked,
    bar width=14pt,
    width=\\linewidth,
    height=7cm,
    ymin=0, ymax=100,
    ylabel={{Rate within model (\\%)}},
    symbolic x coords={{DeepSeek,GLM,Kimi,Qwen}},
    xtick=data,
    legend style={{at={{(0.5,1.18)}},anchor=south,legend columns=3,font=\\small}},
    nodes near coords,
    every node near coord/.append style={{font=\\scriptsize, rotate=90, anchor=west}},
]
{build_primary_model_plot(primary_by_model)}
\\legend{{PB1,PB2,PB3,PB4,PB5,PB6}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Primary-behavior distribution by teacher model.}}
\\label{{fig:primary-by-model}}
\\end{{figure}}

% ---------- PQ by Model ----------
\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=9pt,
    width=\\linewidth,
    height=7cm,
    ymin=0, ymax=100,
    ylabel={{Prevalence per message (\\%)}},
    symbolic x coords={{DeepSeek,GLM,Kimi,Qwen}},
    xtick=data,
    enlarge x limits=0.18,
    legend style={{at={{(0.5,1.18)}},anchor=south,legend columns=2,font=\\small}},
]
{build_pq_model_plot(pq_by_model)}
\\legend{{Calibrated,Agency,Process,Overreveal}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Pedagogical-quality tags by teacher model.}}
\\label{{fig:pq-by-model}}
\\end{{figure}}

% ---------- Student Outcomes ----------
\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    width=\\linewidth,
    height=7cm,
    ymin=0, ymax=100,
    xlabel={{Dialogue round}},
    ylabel={{Student pass rate (\\%)}},
    xtick={{1,2,3,4,5}},
    legend style={{at={{(0.5,1.18)}},anchor=south,legend columns=4,font=\\small}},
    grid=major,
]
{build_round_pass_plot(outcomes_by_round)}
\\legend{{DeepSeek,GLM,Kimi,Qwen}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Student full-pass rate by round and teacher model.}}
\\label{{fig:pass-rate-by-round}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Final student outcomes by teacher model.}}
\\begin{{tabular}}{{lrrrr}}
\\toprule
Model & Final pass rate & Final avg. score & Mean first-pass round & First-pass coverage \\\\
\\midrule
{build_final_outcomes_table(final_outcomes)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:final-outcomes}}
\\end{{table}}

% ---------- Next-turn Effects ----------
\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=12pt,
    width=\\linewidth,
    height=7cm,
    ylabel={{Average next-turn score delta}},
    symbolic x coords={{PB1,PB2,PB3,PB4,PB5,PB6}},
    xtick=data,
    nodes near coords,
    ymin=-1, ymax=8,
]
{build_next_turn_delta_plot(next_turn)}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Average next-turn verifier-score change by primary behavior, restricted to non-ceiling cases.}}
\\label{{fig:next-turn-delta}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Next-turn student outcomes by primary behavior in non-ceiling cases.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrrrr}}
\\toprule
Primary behavior & $n$ & Avg. score delta & Improve rate & Next-turn pass rate \\\\
\\midrule
{build_next_turn_pass_table(next_turn)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:next-turn-primary}}
\\end{{table}}

% ---------- Trajectories ----------
\\begin{{table}}[t]
\\centering
\\small
\\caption{{Most frequent three-turn primary-behavior trajectories overall.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrr}}
\\toprule
Trajectory & Count & Rate \\\\
\\midrule
{build_top_trajectories_table(traj_overall)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:top-trajectories-overall}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Dominant three-turn primary-behavior trajectory by student error condition.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrr}}
\\toprule
Error condition & Dominant trajectory & Count & Rate \\\\
\\midrule
{build_top_trajectory_by_error(traj_by_action)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:top-trajectory-by-error}}
\\end{{table}}

% ---------- Secondary Behaviors ----------
\\begin{{table}}[p]
\\centering
\\small
\\caption{{Selected secondary-behavior prevalence by model in early (R1) and late (R4) rounds.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrrrrrrrr}}
\\toprule
 & \\multicolumn{{2}}{{c}}{{DeepSeek}} & \\multicolumn{{2}}{{c}}{{GLM}} & \\multicolumn{{2}}{{c}}{{Kimi}} & \\multicolumn{{2}}{{c}}{{Qwen}} \\\\
Secondary behavior & R1 & R4 & R1 & R4 & R1 & R4 & R1 & R4 \\\\
\\midrule
{build_secondary_model_round_table(sec_by_model_round)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:secondary-model-round}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Selected secondary behaviors by round for representative error conditions.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrr}}
\\toprule
Error condition & Secondary behavior & R1 & R2 & R3 & R4 \\\\
\\midrule
{build_secondary_error_round_table(sec_by_action_round)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:secondary-error-round}}
\\end{{table}}
"""

    OUT_PATH.write_text(content, encoding="utf-8")
    curated = f"""% Curated main-results figures/tables
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}
% \\usepackage{{pgfplots}}
% \\pgfplotsset{{compat=1.18}}

% ---------- Model styles ----------
\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=10pt,
    width=\\linewidth,
    height=6.8cm,
    ymin=0, ymax=70,
    ylabel={{Rate within model (\\%)}},
    symbolic x coords={{DeepSeek,GLM,Kimi,Qwen}},
    xtick=data,
    enlarge x limits=0.18,
    legend style={{at={{(0.5,1.15)}},anchor=south,legend columns=3,font=\\small}},
]
{build_primary_key_plot(primary_by_model)}
\\legend{{PB3 Redirect,PB5 Direct Patch,PB6 Validate}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Selected primary behaviors by teacher model. The comparison highlights a process-oriented redirect behavior (PB3), a direct-repair behavior (PB5), and a validation/closure behavior (PB6).}}
\\label{{fig:main-primary-by-model}}
\\end{{figure}}

\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=10pt,
    width=\\linewidth,
    height=6.8cm,
    ymin=0, ymax=100,
    ylabel={{Prevalence per message (\\%)}},
    symbolic x coords={{DeepSeek,GLM,Kimi,Qwen}},
    xtick=data,
    enlarge x limits=0.18,
    legend style={{at={{(0.5,1.15)}},anchor=south,legend columns=3,font=\\small}},
]
{build_pq_key_plot(pq_by_model)}
\\legend{{Calibrated,Agency,Process}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Pedagogical-quality tags by teacher model. DeepSeek shows stronger agency- and process-oriented support, while all four models are predominantly calibrated under the codebook.}}
\\label{{fig:main-pq-by-model}}
\\end{{figure}}

% ---------- Student outcomes ----------
\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    width=\\linewidth,
    height=6.8cm,
    ymin=0, ymax=100,
    xlabel={{Dialogue round}},
    ylabel={{Student full-pass rate (\\%)}},
    xtick={{1,2,3,4,5}},
    legend style={{at={{(0.5,1.15)}},anchor=south,legend columns=4,font=\\small}},
    grid=major,
]
{build_round_pass_plot(outcomes_by_round)}
\\legend{{DeepSeek,GLM,Kimi,Qwen}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Student full-pass rate by round under different teacher models.}}
\\label{{fig:main-pass-rate-by-round}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Final student outcomes by teacher model.}}
\\begin{{tabular}}{{lrrrr}}
\\toprule
Model & Final pass rate & Final avg. score & Mean first-pass round & First-pass coverage \\\\
\\midrule
{build_final_outcomes_table(final_outcomes)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:main-final-outcomes}}
\\end{{table}}

% ---------- Behavior-outcome association ----------
\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=12pt,
    width=\\linewidth,
    height=6.8cm,
    ylabel={{Average next-turn score delta}},
    symbolic x coords={{PB1,PB2,PB3,PB4,PB5,PB6}},
    xtick=data,
    nodes near coords,
    ymin=-1, ymax=8,
]
{build_next_turn_delta_plot(next_turn)}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Average next-turn verifier-score change by primary behavior in non-ceiling cases.}}
\\label{{fig:main-next-turn-delta}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Next-turn student outcomes by primary behavior in non-ceiling cases.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrrrr}}
\\toprule
Primary behavior & $n$ & Avg. score delta & Improve rate & Next-turn pass rate \\\\
\\midrule
{build_next_turn_pass_table(next_turn)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:main-next-turn-primary}}
\\end{{table}}

% ---------- Trajectories ----------
\\begin{{table}}[t]
\\centering
\\small
\\caption{{Most frequent three-turn primary-behavior trajectories overall.}}
\\resizebox{{0.92\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrr}}
\\toprule
Trajectory & Count & Rate \\\\
\\midrule
{build_top_trajectories_table(traj_overall, top_n=6)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:main-top-trajectories-overall}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Dominant three-turn primary-behavior trajectory by student error condition.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrr}}
\\toprule
Error condition & Dominant trajectory & Count & Rate \\\\
\\midrule
{build_top_trajectory_by_error(traj_by_action)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:main-top-trajectory-by-error}}
\\end{{table}}

% ---------- Secondary behaviors ----------
\\begin{{table}}[p]
\\centering
\\small
\\caption{{Selected secondary-behavior prevalence by model in early (R1) and late (R4) rounds.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrrrrrrrr}}
\\toprule
 & \\multicolumn{{2}}{{c}}{{DeepSeek}} & \\multicolumn{{2}}{{c}}{{GLM}} & \\multicolumn{{2}}{{c}}{{Kimi}} & \\multicolumn{{2}}{{c}}{{Qwen}} \\\\
Secondary behavior & R1 & R4 & R1 & R4 & R1 & R4 & R1 & R4 \\\\
\\midrule
{build_secondary_model_round_table(sec_by_model_round)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:main-secondary-model-round}}
\\end{{table}}
"""

    CURATED_OUT_PATH.write_text(curated, encoding="utf-8")
    total_first3, first3_primary, first3_secondary, first3_pq = aggregate_first3_overall()

    overall = f"""% Overall-distribution figures/tables for the first Results subsection
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}
% \\usepackage{{pgfplots}}
% \\pgfplotsset{{compat=1.18}}

% All distributions in this file are computed on the first three annotated teacher turns only
% ($n={total_first3}$ teacher messages).

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Overall primary-behavior distribution.}}
\\begin{{tabular}}{{lr}}
\\toprule
Primary behavior & Rate \\\\
\\midrule
{build_primary_overall(first3_primary)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:overall-primary}}
\\end{{table}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Overall pedagogical-quality distribution.}}
\\begin{{tabular}}{{lr}}
\\toprule
PQ tag & Rate \\\\
\\midrule
{build_pq_overall(first3_pq)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:overall-pq}}
\\end{{table}}

\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=11pt,
    width=\\linewidth,
    height=7cm,
    ymin=0, ymax=110,
    ylabel={{Prevalence per message (\\%)}},
    symbolic x coords={{Student-State Grounded,Affective Support,Efficiency Alert,Submit Signal,Test-or-Trace Prompt,Socratic Prompt,Concept Linking,Error Localization,Edge-Case Check,Code Cleanup,High Disclosure,Metacognitive Prompt}},
    xtick=data,
    xticklabel style={{rotate=25,anchor=east}},
    nodes near coords,
    every node near coord/.append style={{font=\\scriptsize}},
]
{build_secondary_overall_plot(first3_secondary)}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Overall prevalence of all secondary behaviors. Student-state grounding, affective support, and efficiency alerts are the most common secondary features.}}
\\label{{fig:overall-secondary}}
\\end{{figure}}
"""
    OVERALL_OUT_PATH.write_text(overall, encoding="utf-8")
    totals_by_model_first3, first3_primary_by_model, first3_pq_by_model, first3_secondary_by_model = aggregate_first3_by_model()
    pq_label_map = {
        "PQ_CALIBRATED_SUPPORT": "Calibrated Support",
        "PQ_STUDENT_AGENCY_SUPPORT": "Student Agency Support",
        "PQ_PROCESS_ORIENTED": "Process Orientation",
        "PQ_OVERREVEALING": "Overreveal",
    }
    secondary_label_map = {
        "SB_AFFECT_SUPPORT": "Affective Support",
        "SB_EFFICIENCY_ALERT": "Efficiency Alert",
        "SB_SOCRATIC_PROMPT": "Socratic Prompt",
        "SB_TEST_OR_TRACE": "Test-or-Trace Prompt",
        "SB_EDGE_CASE_CHECK": "Edge-Case Check",
        "SB_CODE_CLEANUP": "Code Cleanup",
        "SB_SUBMIT_SIGNAL": "Submit Signal",
        "SB_STUDENT_STATE_GROUNDED": "Student-State Grounded",
        "SB_HIGH_DISCLOSURE": "High Disclosure",
        "SB_METACOG_PROMPT": "Metacognitive Prompt",
        "SB_ERROR_LOCALIZATION": "Error Localization",
        "SB_CONCEPT_LINKING": "Concept Linking",
    }
    model_profile = f"""% Cross-model pedagogical profile figures/tables
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}
% \\usepackage{{pgfplots}}
% \\pgfplotsset{{compat=1.18}}

% All distributions in this file are computed on the first three annotated teacher turns only.

\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=7pt,
    width=\\linewidth,
    height=7cm,
    ymin=0, ymax=60,
    ylabel={{Rate within model (\\%)}},
    symbolic x coords={{DeepSeek,GLM,Kimi,Qwen}},
    xtick=data,
    enlarge x limits=0.18,
    legend style={{at={{(0.5,1.18)}},anchor=south,legend columns=3,font=\\small}},
]
{build_primary_full_by_model_plot(first3_primary_by_model)}
\\legend{{PB1 Basic Diagnosis,PB2 Logic Diagnosis,PB3 Strategy Redirect,PB4 Concept Scaffold,PB5 Direct Patch,PB6 Validate/Confirm}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Primary-behavior distribution by teacher model.}}
\\label{{fig:model-primary}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Primary-behavior rates by teacher model. Within each model column, the top three rates are shown in bold.}}
\\begin{{tabular}}{{lrrrr}}
\\toprule
Primary behavior & DeepSeek & GLM & Kimi & Qwen \\\\
\\midrule
{build_model_matrix_table_column_topk(first3_primary_by_model, 'primary_behavior', 'rate_within_model', list(PRIMARY_SHORT.keys()), PRIMARY_LONG, topk=3)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:model-primary}}
\\end{{table}}

\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=9pt,
    width=\\linewidth,
    height=6.8cm,
    ymin=0, ymax=100,
    ylabel={{Prevalence per message (\\%)}},
    symbolic x coords={{DeepSeek,GLM,Kimi,Qwen}},
    xtick=data,
    enlarge x limits=0.18,
    legend style={{at={{(0.5,1.15)}},anchor=south,legend columns=3,font=\\small}},
]
{build_pq_model_plot(first3_pq_by_model)}
\\legend{{Calibrated Support,Student Agency Support,Process Orientation,Overreveal}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Pedagogical-quality tags by teacher model.}}
\\label{{fig:model-pq}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Pedagogical-quality rates by teacher model. Within each model column, the highest rate is shown in bold.}}
\\begin{{tabular}}{{lrrrr}}
\\toprule
Pedagogical-quality tag & DeepSeek & GLM & Kimi & Qwen \\\\
\\midrule
{build_model_matrix_table_column_topk(first3_pq_by_model, 'pq_tag', 'rate_per_message', ['PQ_CALIBRATED_SUPPORT','PQ_STUDENT_AGENCY_SUPPORT','PQ_PROCESS_ORIENTED','PQ_OVERREVEALING'], pq_label_map, topk=1)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:model-pq}}
\\end{{table}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Secondary-behavior rates by teacher model. Within each model column, the top three rates are shown in bold.}}
\\begin{{tabular}}{{lrrrr}}
\\toprule
Secondary behavior & DeepSeek & GLM & Kimi & Qwen \\\\
\\midrule
{build_model_matrix_table_column_topk(first3_secondary_by_model, 'secondary_behavior', 'rate_per_message', [
    'SB_AFFECT_SUPPORT',
    'SB_EFFICIENCY_ALERT',
    'SB_SOCRATIC_PROMPT',
    'SB_TEST_OR_TRACE',
    'SB_EDGE_CASE_CHECK',
    'SB_CODE_CLEANUP',
    'SB_SUBMIT_SIGNAL',
    'SB_STUDENT_STATE_GROUNDED',
    'SB_HIGH_DISCLOSURE',
    'SB_METACOG_PROMPT',
    'SB_ERROR_LOCALIZATION',
    'SB_CONCEPT_LINKING'
], secondary_label_map)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:model-secondary}}
\\end{{table}}
"""
    MODEL_OUT_PATH.write_text(model_profile, encoding="utf-8")
    round_primary, round_secondary, round_student = aggregate_first3_by_round()
    secondary_round_series = build_secondary_by_round_plot(round_secondary)
    round_evolution = f"""% Round-level evolution figures/tables
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}
% \\usepackage{{pgfplots}}
% \\pgfplotsset{{compat=1.18}}

% All distributions in this file are computed on the first three annotated teacher turns only.

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Primary-behavior rates by teacher round. Within each round column, the highest rate is shown in bold.}}
\\begin{{tabular}}{{lrrr}}
\\toprule
Primary behavior & Round 1 & Round 2 & Round 3 \\\\
\\midrule
{build_primary_round_table(round_primary)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:round-primary}}
\\end{{table}}

\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    width=\\linewidth,
    height=7cm,
    ymin=0, ymax=100,
    xlabel={{Teacher round}},
    ylabel={{Prevalence per message (\\%)}},
    xtick={{1,2,3}},
    legend style={{at={{(0.5,1.24)}},anchor=south,legend columns=2,font=\\small}},
    grid=major,
]
{chr(10).join(plot for _, plot in secondary_round_series)}
\\legend{{Student-State Grounded,Affective Support,Efficiency Alert,Socratic Prompt,Test-or-Trace Prompt,Submit Signal,Edge-Case Check,Code Cleanup,High Disclosure,Metacognitive Prompt,Error Localization,Concept Linking}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Round-level evolution of secondary behaviors.}}
\\label{{fig:round-secondary}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Secondary-behavior rates by teacher round. Within each round column, the top three rates are shown in bold.}}
\\begin{{tabular}}{{lrrr}}
\\toprule
Secondary behavior & Round 1 & Round 2 & Round 3 \\\\
\\midrule
{build_secondary_round_table(round_secondary)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:round-secondary}}
\\end{{table}}

\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    width=\\linewidth,
    height=6.8cm,
    ymin=0, ymax=100,
    xlabel={{Teacher round}},
    ylabel={{Student full-pass rate (\\%)}},
    xtick={{1,2,3}},
    legend style={{at={{(0.5,1.15)}},anchor=south,legend columns=4,font=\\small}},
    grid=major,
]
{build_student_pass_round_plot(round_student)}
\\legend{{DeepSeek,GLM,Kimi,Qwen}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Student full-pass rate across the first three teacher rounds.}}
\\label{{fig:round-student-pass}}
\\end{{figure}}
"""
    ROUND_OUT_PATH.write_text(round_evolution, encoding="utf-8")
    error_primary, error_pq = aggregate_first3_by_error()
    error_model_primary, error_model_secondary, error_model_pq = aggregate_first3_by_error_and_model()
    error_model_round_secondary, error_model_round_pq = aggregate_first3_by_error_model_round()
    error_traj = aggregate_first3_trajectories_by_error_and_model()
    selected_errors = ["syntax_error", "wrong_data_structure", "wrong_invariant", "logic_bug"]
    secondary_label_map = SECONDARY_OVERALL_LABELS
    error_condition = f"""% Error-conditioned behavior figures/tables
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}
% \\usepackage{{pgfplots}}
% \\usepackage{{multirow}}
% \\pgfplotsset{{compat=1.18}}

% All distributions in this file are computed on the first three annotated teacher turns only.

\\begin{{figure}}[t]
\\centering
\\begin{{tikzpicture}}
\\begin{{axis}}[
    ybar,
    bar width=8pt,
    width=\\linewidth,
    height=7cm,
    ymin=0, ymax=80,
    ylabel={{Rate within error condition (\\%)}},
    symbolic x coords={{Syntax error,Wrong data structure,Wrong invariant,Logic bug}},
    xtick=data,
    enlarge x limits=0.15,
    legend style={{at={{(0.5,1.18)}},anchor=south,legend columns=3,font=\\small}},
]
{build_error_primary_plot(error_primary)}
\\legend{{PB1 Basic Diagnosis,PB2 Logic Diagnosis,PB3 Strategy Redirect,PB4 Concept Scaffold,PB5 Direct Patch,PB6 Validate/Confirm}}
\\end{{axis}}
\\end{{tikzpicture}}
\\caption{{Primary-behavior variation across representative student error conditions.}}
\\label{{fig:error-primary}}
\\end{{figure}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Primary-behavior rates by student error condition. Within each error-condition row, the top three rates are shown in bold.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{l r r r r r}}
\\toprule
Error condition & PB1 & PB2 & PB3 & PB5 & PB6 \\\\
\\midrule
{build_error_primary_table(error_primary)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-primary}}
\\end{{table}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Pedagogical-quality rates by student error condition.}}
\\begin{{tabular}}{{lrrrr}}
\\toprule
Error condition & Calibrated Support & Student Agency Support & Process Orientation & Overreveal \\\\
\\midrule
{build_error_pq_table(error_pq)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:error-pq}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Primary-behavior rates by teacher model within representative student error conditions. Within each error-model row, the top three rates are shown in bold.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrrrr}}
\\toprule
Error condition & Teacher model & PB1 & PB2 & PB3 & PB4 & PB5 & PB6 \\\\
\\midrule
{build_error_model_matrix_table(error_model_primary, 'primary_behavior', 'rate_per_message', list(PRIMARY_SHORT.keys()), PRIMARY_LONG, 3, selected_errors)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-primary}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Pedagogical-quality rates by teacher model within representative student error conditions. Within each error-model row, the highest rate is shown in bold.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrr}}
\\toprule
Error condition & Teacher model & Calibrated Support & Student Agency Support & Process Orientation & Overreveal \\\\
\\midrule
{build_error_model_matrix_table(error_model_pq, 'pq_tag', 'rate_per_message', [
    'PQ_CALIBRATED_SUPPORT',
    'PQ_STUDENT_AGENCY_SUPPORT',
    'PQ_PROCESS_ORIENTED',
    'PQ_OVERREVEALING'
], {
    'PQ_CALIBRATED_SUPPORT': 'Calibrated Support',
    'PQ_STUDENT_AGENCY_SUPPORT': 'Student Agency Support',
    'PQ_PROCESS_ORIENTED': 'Process Orientation',
    'PQ_OVERREVEALING': 'Overreveal'
}, 1, selected_errors)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-pq}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Secondary-behavior rates by teacher model within representative student error conditions. Within each error-model row, the top three rates are shown in bold.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrrrrrrrrrr}}
\\toprule
Error condition & Teacher model & Student-State Grounded & Affective Support & Efficiency Alert & Submit Signal & Test-or-Trace Prompt & Socratic Prompt & Concept Linking & Error Localization & Edge-Case Check & Code Cleanup & High Disclosure & Metacognitive Prompt \\\\
\\midrule
{build_error_model_matrix_table(error_model_secondary, 'secondary_behavior', 'rate_per_message', list(SECONDARY_OVERALL_LABELS.keys()), secondary_label_map, 3, selected_errors)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-secondary}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Round 1 secondary-behavior rates by teacher model within representative student error conditions. Within each error-model row, the top three rates are shown in bold.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrrrrrrrrrr}}
\\toprule
Error condition & Teacher model & Student-State Grounded & Affective Support & Efficiency Alert & Submit Signal & Test-or-Trace Prompt & Socratic Prompt & Concept Linking & Error Localization & Edge-Case Check & Code Cleanup & High Disclosure & Metacognitive Prompt \\\\
\\midrule
{build_error_model_round_secondary_matrix_table(error_model_round_secondary, 1, selected_errors)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-round1-secondary}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Round 2 secondary-behavior rates by teacher model within representative student error conditions. Within each error-model row, the top three rates are shown in bold.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrrrrrrrrrr}}
\\toprule
Error condition & Teacher model & Student-State Grounded & Affective Support & Efficiency Alert & Submit Signal & Test-or-Trace Prompt & Socratic Prompt & Concept Linking & Error Localization & Edge-Case Check & Code Cleanup & High Disclosure & Metacognitive Prompt \\\\
\\midrule
{build_error_model_round_secondary_matrix_table(error_model_round_secondary, 2, selected_errors)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-round2-secondary}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Round 3 secondary-behavior rates by teacher model within representative student error conditions. Within each error-model row, the top three rates are shown in bold.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrrrrrrrrrr}}
\\toprule
Error condition & Teacher model & Student-State Grounded & Affective Support & Efficiency Alert & Submit Signal & Test-or-Trace Prompt & Socratic Prompt & Concept Linking & Error Localization & Edge-Case Check & Code Cleanup & High Disclosure & Metacognitive Prompt \\\\
\\midrule
{build_error_model_round_secondary_matrix_table(error_model_round_secondary, 3, selected_errors)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-round3-secondary}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Round-level pedagogical-quality differences within representative error-model subsets. Values report Student Agency Support and Process Orientation in each round.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrrrr}}
\\toprule
Error condition & Teacher model & Student Agency Support Round 1 & Process Orientation Round 1 & Student Agency Support Round 2 & Process Orientation Round 2 & Student Agency Support Round 3 & Process Orientation Round 3 \\\\
\\midrule
{build_error_model_round_pq_table(error_model_round_pq)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-round-pq}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Dominant three-turn primary-behavior trajectory by teacher model under representative student error conditions.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lllrr}}
\\toprule
Error condition & Teacher model & Dominant three-turn trajectory & Count & Rate within error-model subset \\\\
\\midrule
{build_error_model_trajectory_table(error_traj)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:error-model-trajectory}}
\\end{{table}}
"""
    ERROR_OUT_PATH.write_text(error_condition, encoding="utf-8")
    traj_model = aggregate_first3_trajectories_by_model()
    traj_transitions_model = aggregate_first3_transitions_by_model()
    trajectory_section = f"""% Multi-turn trajectory figures/tables
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}

% All distributions in this file are computed on the first three annotated teacher turns only.

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Most frequent three-turn primary-behavior trajectories overall.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrr}}
\\toprule
Trajectory & Count & Rate \\\\
\\midrule
{build_top_trajectories_table(traj_overall, top_n=10)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:trajectory-overall}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Most frequent three-turn primary-behavior trajectories by teacher model.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrr}}
\\toprule
Teacher model & Three-turn trajectory & Count & Rate within model \\\\
\\midrule
{build_top_trajectory_by_model_table(traj_model)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:trajectory-by-model}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Most frequent adjacent primary-behavior transitions by teacher model across the first three rounds.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrr}}
\\toprule
Teacher model & Adjacent transition & Count & Rate within model \\\\
\\midrule
{build_top_transition_by_model_table(traj_transitions_model)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:transition-by-model}}
\\end{{table}}
"""
    TRAJECTORY_OUT_PATH.write_text(trajectory_section, encoding="utf-8")
    improvement_section = f"""% Teacher-behavior and subsequent-student-improvement tables
% Required packages in preamble:
% \\usepackage{{booktabs}}
% \\usepackage{{graphicx}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Next-turn student outcomes by primary behavior in non-ceiling cases.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{lrrrr}}
\\toprule
Primary behavior & $n$ & Avg. score delta & Improve rate & Next-turn pass rate \\\\
\\midrule
{build_next_turn_pass_table(next_turn)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:improvement-next-turn-primary}}
\\end{{table}}

\\begin{{table}}[p]
\\centering
\\small
\\caption{{Next-turn student outcomes by teacher model and primary behavior in non-ceiling cases.}}
\\resizebox{{\\linewidth}}{{!}}{{%
\\begin{{tabular}}{{llrrrr}}
\\toprule
Teacher model & Primary behavior & $n$ & Avg. score delta & Improve rate & Next-turn pass rate \\\\
\\midrule
{build_next_turn_by_model_table(next_turn_by_model)}
\\bottomrule
\\end{{tabular}}}}
\\label{{tab:improvement-next-turn-by-model}}
\\end{{table}}

\\begin{{table}}[t]
\\centering
\\small
\\caption{{Final student outcomes by teacher model.}}
\\begin{{tabular}}{{lrrrr}}
\\toprule
Model & Final pass rate & Final avg. score & Mean first-pass round & First-pass coverage \\\\
\\midrule
{build_final_outcomes_table(final_outcomes)}
\\bottomrule
\\end{{tabular}}
\\label{{tab:improvement-final-outcomes}}
\\end{{table}}
"""
    IMPROVEMENT_OUT_PATH.write_text(improvement_section, encoding="utf-8")
    print(f"Wrote {OUT_PATH}")
    print(f"Wrote {CURATED_OUT_PATH}")
    print(f"Wrote {OVERALL_OUT_PATH}")
    print(f"Wrote {MODEL_OUT_PATH}")
    print(f"Wrote {ROUND_OUT_PATH}")
    print(f"Wrote {ERROR_OUT_PATH}")
    print(f"Wrote {TRAJECTORY_OUT_PATH}")
    print(f"Wrote {IMPROVEMENT_OUT_PATH}")


if __name__ == "__main__":
    main()
