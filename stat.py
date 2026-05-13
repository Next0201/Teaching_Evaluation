import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path


def load_records(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as fin:
        for line_no, raw_line in enumerate(fin, start=1):
            raw_line = raw_line.strip()
            if not raw_line:
                continue
            try:
                records.append(json.loads(raw_line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_no}: {exc}") from exc
    return records


def iter_teachers(record: dict) -> list[dict]:
    teachers = record.get("teachers")
    if isinstance(teachers, list):
        return teachers

    teacher = record.get("teacher")
    if isinstance(teacher, dict) and teacher:
        return [teacher]

    return []


def summarize_by_error(records: list[dict], error_key: str) -> tuple[Counter, Counter, dict, dict]:
    action_counts = Counter()
    model_counts = Counter()
    label_freq = defaultdict(Counter)
    pair_stats = defaultdict(lambda: {"same_exact": 0, "total": 0, "jaccard_sum": 0.0})

    for record in records:
        error_type = record.get(error_key) or record.get("student_action") or record.get("forced_action") or "UNKNOWN"
        action_counts[error_type] += 1

        model_to_labels = {}
        for teacher in iter_teachers(record):
            model = teacher.get("teacher_model", "UNKNOWN_MODEL")
            labels = tuple(sorted(set(teacher.get("labels", []))))
            model_counts[model] += 1
            label_freq[(error_type, model)].update(labels)
            model_to_labels[model] = set(labels)

        for model_a, model_b in combinations(sorted(model_to_labels), 2):
            labels_a = model_to_labels[model_a]
            labels_b = model_to_labels[model_b]
            stats = pair_stats[(error_type, model_a, model_b)]
            stats["total"] += 1
            if labels_a == labels_b:
                stats["same_exact"] += 1
            union = labels_a | labels_b
            intersection = labels_a & labels_b
            stats["jaccard_sum"] += len(intersection) / len(union) if union else 1.0

    return action_counts, model_counts, label_freq, pair_stats


def summarize_overall_by_model(records: list[dict]) -> tuple[Counter, dict, dict]:
    model_counts = Counter()
    label_freq = defaultdict(Counter)
    pair_stats = defaultdict(lambda: {"same_exact": 0, "total": 0, "jaccard_sum": 0.0})

    for record in records:
        model_to_labels = {}
        for teacher in iter_teachers(record):
            model = teacher.get("teacher_model", "UNKNOWN_MODEL")
            labels = tuple(sorted(set(teacher.get("labels", []))))
            model_counts[model] += 1
            label_freq[model].update(labels)
            model_to_labels[model] = set(labels)

        for model_a, model_b in combinations(sorted(model_to_labels), 2):
            labels_a = model_to_labels[model_a]
            labels_b = model_to_labels[model_b]
            stats = pair_stats[(model_a, model_b)]
            stats["total"] += 1
            if labels_a == labels_b:
                stats["same_exact"] += 1
            union = labels_a | labels_b
            intersection = labels_a & labels_b
            stats["jaccard_sum"] += len(intersection) / len(union) if union else 1.0

    return model_counts, label_freq, pair_stats


def summarize_label_cooccurrence(records: list[dict]) -> tuple[Counter, dict, dict]:
    model_counts = Counter()
    label_counts = defaultdict(Counter)
    pair_counts = defaultdict(Counter)

    for record in records:
        for teacher in iter_teachers(record):
            model = teacher.get("teacher_model", "UNKNOWN_MODEL")
            labels = sorted(set(teacher.get("labels", [])))
            model_counts[model] += 1
            label_counts[model].update(labels)
            for label_a, label_b in combinations(labels, 2):
                pair_counts[model][(label_a, label_b)] += 1

    return model_counts, label_counts, pair_counts


def print_report(
    action_counts: Counter,
    model_counts: Counter,
    label_freq: dict,
    pair_stats: dict,
) -> None:
    print(f"Total error types: {len(action_counts)}")
    print(f"Total models: {len(model_counts)}")
    print()

    print("ERROR_COUNTS")
    for error_type, count in sorted(action_counts.items()):
        print(f"{error_type}\t{count}")
    print()

    print("MODEL_COUNTS")
    for model, count in sorted(model_counts.items()):
        print(f"{model}\t{count}")
    print()

    print("LABEL_FREQUENCY_BY_ERROR_AND_MODEL")
    for error_type in sorted(action_counts):
        print(f"## {error_type} ({action_counts[error_type]})")
        for model in sorted(model_counts):
            freq = label_freq.get((error_type, model))
            if not freq:
                continue
            summary = ", ".join(
                f"{label}:{count}/{action_counts[error_type]}"
                for label, count in freq.most_common()
            )
            print(f"{model}\t{summary}")
        print()

    print("PAIRWISE_MODEL_AGREEMENT_BY_ERROR")
    for error_type in sorted(action_counts):
        print(f"## {error_type}")
        rows = []
        for (row_error, model_a, model_b), stats in pair_stats.items():
            if row_error != error_type:
                continue
            total = stats["total"]
            exact = stats["same_exact"] / total if total else 0.0
            avg_jaccard = stats["jaccard_sum"] / total if total else 0.0
            rows.append((avg_jaccard, exact, model_a, model_b, total))

        for avg_jaccard, exact, model_a, model_b, total in sorted(rows, reverse=True):
            print(
                f"{model_a} vs {model_b}\t"
                f"exact={exact:.3f}\tavg_jaccard={avg_jaccard:.3f}\tn={total}"
            )
        print()


def print_overall_model_report(
    model_counts: Counter,
    label_freq: dict,
    pair_stats: dict,
) -> None:
    print("OVERALL_LABEL_FREQUENCY_BY_MODEL")
    for model in sorted(model_counts):
        summary = ", ".join(
            f"{label}:{count}/{model_counts[model]}"
            for label, count in label_freq[model].most_common()
        )
        print(f"{model}\t{summary}")
    print()

    print("OVERALL_PAIRWISE_MODEL_AGREEMENT")
    rows = []
    for (model_a, model_b), stats in pair_stats.items():
        total = stats["total"]
        exact = stats["same_exact"] / total if total else 0.0
        avg_jaccard = stats["jaccard_sum"] / total if total else 0.0
        rows.append((avg_jaccard, exact, model_a, model_b, total))

    for avg_jaccard, exact, model_a, model_b, total in sorted(rows, reverse=True):
        print(
            f"{model_a} vs {model_b}\t"
            f"exact={exact:.3f}\tavg_jaccard={avg_jaccard:.3f}\tn={total}"
        )
    print()


def print_label_cooccurrence_report(
    model_counts: Counter,
    label_counts: dict,
    pair_counts: dict,
) -> None:
    print("LABEL_COOCCURRENCE_BY_MODEL")
    for model in sorted(model_counts):
        total_feedback = model_counts[model]
        print(f"## {model} (n={total_feedback})")
        rows = []
        for (label_a, label_b), pair_count in pair_counts[model].items():
            support = pair_count / total_feedback if total_feedback else 0.0
            confidence_a_to_b = pair_count / label_counts[model][label_a] if label_counts[model][label_a] else 0.0
            confidence_b_to_a = pair_count / label_counts[model][label_b] if label_counts[model][label_b] else 0.0
            rows.append(
                (
                    support,
                    pair_count,
                    confidence_a_to_b,
                    confidence_b_to_a,
                    label_a,
                    label_b,
                )
            )

        for support, pair_count, confidence_a_to_b, confidence_b_to_a, label_a, label_b in sorted(
            rows, reverse=True
        ):
            print(
                f"{label_a} + {label_b}\t"
                f"count={pair_count}/{total_feedback}\t"
                f"support={support:.3f}\t"
                f"P({label_b}|{label_a})={confidence_a_to_b:.3f}\t"
                f"P({label_a}|{label_b})={confidence_b_to_a:.3f}"
            )
        print()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Statistics for same error type across different teacher models."
    )
    parser.add_argument(
        "--input",
        default="output_labeled.jsonl",
        help="Path to the labeled JSONL file.",
    )
    parser.add_argument(
        "--error-key",
        default="student_action",
        help="Field used as the error type key. Default: student_action.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path = Path(args.input)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    records = load_records(input_path)
    action_counts, model_counts, label_freq, pair_stats = summarize_by_error(
        records, args.error_key
    )
    print_report(action_counts, model_counts, label_freq, pair_stats)
    overall_model_counts, overall_label_freq, overall_pair_stats = summarize_overall_by_model(
        records
    )
    print_overall_model_report(
        overall_model_counts,
        overall_label_freq,
        overall_pair_stats,
    )
    co_model_counts, co_label_counts, co_pair_counts = summarize_label_cooccurrence(records)
    print_label_cooccurrence_report(
        co_model_counts,
        co_label_counts,
        co_pair_counts,
    )


if __name__ == "__main__":
    main()
