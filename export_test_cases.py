import json
from pathlib import Path

from student_sim.samples2 import samples


def main() -> None:
    output_path = Path("problem_test_cases.json")
    exported = []

    for sample in samples:
        verification_info = sample.get("verification_info") or {}
        test_cases = verification_info.get("test_cases") or []
        exported.append(
            {
                "problem_id": sample.get("problem_id"),
                "task_type": sample.get("task_type"),
                "timeout_sec": verification_info.get("timeout_sec"),
                "num_test_cases": len(test_cases),
                "test_cases": test_cases,
            }
        )

    output_path.write_text(
        json.dumps(exported, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {len(exported)} problems to {output_path}")


if __name__ == "__main__":
    main()
