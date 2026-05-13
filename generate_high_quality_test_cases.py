import json
import subprocess
import tempfile
from pathlib import Path

from student_sim.samples2 import samples
from tmp_brute_scores import BRUTE


TIMEOUT_OVERRIDES = {
    "custom_fenwick_range_sum": 0.09,
    "custom_median_of_stream": 0.08,
    "custom_dijkstra_shortest_path": 0.079,
}


def norm(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip("\n").splitlines())


def ints_line(values) -> str:
    return " ".join(str(v) for v in values)


def make_case(difficulty: str, note: str, input_data: str) -> dict:
    return {
        "difficulty": difficulty,
        "note": note,
        "input": input_data,
    }


def run_code(code: str, input_data: str, timeout_sec: float = 60.0) -> tuple[int, str, str]:
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "main.py"
        path.write_text(code.strip() + "\n", encoding="utf-8")
        proc = subprocess.run(
            ["./venv/bin/python", str(path)],
            input=input_data,
            text=True,
            capture_output=True,
            timeout=timeout_sec,
            cwd=".",
        )
        return proc.returncode, proc.stdout, proc.stderr


def verify_case(problem_id: str, gold_code: str, input_data: str) -> tuple[str, bool]:
    gold_rc, gold_stdout, gold_stderr = run_code(gold_code, input_data, timeout_sec=60.0)
    if gold_rc != 0:
        raise RuntimeError(f"Gold solution failed for {problem_id}: {gold_stderr[:300]}")

    gold_out = norm(gold_stdout)
    try:
        brute_rc, brute_stdout, brute_stderr = run_code(
            BRUTE[problem_id],
            input_data,
            timeout_sec=3.0,
        )
        if brute_rc != 0:
            raise RuntimeError(f"Brute solution failed for {problem_id}: {brute_stderr[:300]}")
        brute_out = norm(brute_stdout)
        return gold_out, gold_out == brute_out
    except subprocess.TimeoutExpired:
        return gold_out, False


def seq_values(n: int, mod: int, shift: int = 0) -> list[int]:
    return [((i * 37 + shift) % mod) - (mod // 2) for i in range(n)]


def gen_sliding_window() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single element", "1 1\n42\n"),
        make_case("correctness", "small classic sample", "8 3\n1 3 -1 -3 5 3 6 7\n"),
        make_case("correctness", "small with k=n", "6 6\n9 1 7 2 5 3\n"),
        make_case("correctness", "all equal values", f"20 7\n{ints_line([5] * 20)}\n"),
        make_case("correctness", "negative values and repeats", f"12 4\n{ints_line([-5, -1, -5, -2, -3, -1, -4, -4, -2, -1, -6, -1])}\n"),
    ]
    hard_configs = [
        (8000, 4000, 11),
        (10000, 5000, 23),
        (12000, 6000, 31),
        (14000, 7000, 41),
        (16000, 8000, 53),
    ]
    hard = [
        make_case(
            "anti_bruteforce",
            f"large n with k around n/2, seed={seed}",
            f"{n} {k}\n{ints_line(seq_values(n, 100003, seed))}\n",
        )
        for n, k, seed in hard_configs
    ]
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_next_greater() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single element", "1\n7\n"),
        make_case("correctness", "small increasing", "5\n1 2 3 4 5\n"),
        make_case("correctness", "small decreasing", "5\n5 4 3 2 1\n"),
        make_case("correctness", "duplicates and plateaus", "10\n1 3 3 2 5 5 4 6 6 0\n"),
        make_case("correctness", "mixed local peaks", "8\n2 7 3 5 4 6 8 1\n"),
    ]
    sizes = [8000, 10000, 12000, 14000, 16000]
    hard = [
        make_case(
            "anti_bruteforce",
            f"strictly decreasing array n={n}",
            f"{n}\n{ints_line(range(n, 0, -1))}\n",
        )
        for n in sizes
    ]
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_histogram() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single zero bar", "1\n0\n"),
        make_case("correctness", "classic sample", "6\n2 1 5 6 2 3\n"),
        make_case("correctness", "all zero bars", "6\n0 0 0 0 0 0\n"),
        make_case("correctness", "flat plateau", "8\n4 4 4 4 4 4 4 4\n"),
        make_case("correctness", "mixed small bars", "10\n1 3 2 1 2 3 1 4 4 1\n"),
    ]
    sizes = [2000, 2500, 3000, 3500, 4000]
    hard = [
        make_case(
            "anti_bruteforce",
            f"strictly increasing heights n={n}",
            f"{n}\n{ints_line(range(1, n + 1))}\n",
        )
        for n in sizes
    ]
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_lru() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "capacity one basic behavior", "1 5\nPUT 1 10\nGET 1\nPUT 2 20\nGET 1\nGET 2\n"),
        make_case("correctness", "update same key", "2 8\nPUT 1 5\nPUT 1 7\nGET 1\nPUT 2 9\nPUT 3 11\nGET 2\nGET 1\nGET 3\n"),
        make_case("correctness", "balanced cache", "3 6\nPUT 1 1\nPUT 2 2\nPUT 3 3\nGET 1\nGET 2\nGET 3\n"),
        make_case("correctness", "misses before inserts", "2 7\nGET 1\nPUT 1 10\nGET 1\nPUT 2 20\nPUT 3 30\nGET 2\nGET 1\n"),
        make_case("correctness", "small eviction pattern", "2 9\nPUT 1 1\nPUT 2 2\nGET 1\nPUT 3 3\nGET 2\nPUT 4 4\nGET 1\nGET 3\nGET 4\n"),
    ]
    hard = []
    for cap, q in [(10000, 20000), (15000, 30000), (20000, 40000), (25000, 50000), (30000, 60000)]:
        ops = []
        for i in range(1, q // 2 + 1):
            ops.append(f"PUT {i} {i * 2}")
        for i in range(1, q // 2 + 1):
            key = ((i * 17) % (q // 2)) + 1
            ops.append(f"GET {key}")
        hard.append(
            make_case(
                "anti_bruteforce",
                f"large capacity linear scans cap={cap}, q={q}",
                f"{cap} {len(ops)}\n" + "\n".join(ops) + "\n",
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_union_find() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single node", "1 1\nQUERY 1 1\n"),
        make_case("correctness", "merge two components", "4 5\nUNION 1 2\nUNION 3 4\nQUERY 1 3\nUNION 2 3\nQUERY 1 4\n"),
        make_case("correctness", "queries without unions", "5 3\nQUERY 2 3\nQUERY 4 5\nQUERY 1 5\n"),
        make_case("correctness", "self union and self query", "2 4\nUNION 1 1\nQUERY 1 1\nUNION 1 2\nQUERY 1 2\n"),
        make_case("correctness", "small chain checks", "5 6\nUNION 1 2\nUNION 2 3\nUNION 4 5\nQUERY 3 5\nUNION 3 4\nQUERY 1 5\n"),
    ]
    hard = []
    for n, queries in [(8000, 800), (10000, 1000), (12000, 1200), (14000, 1400), (16000, 1600)]:
        ops = [f"UNION {i} {i + 1}" for i in range(1, n)]
        for i in range(queries):
            a = 1 + (i % (n // 2))
            b = n - (i % (n // 2))
            ops.append(f"QUERY {a} {b}")
        hard.append(
            make_case(
                "anti_bruteforce",
                f"long chain with many expensive queries n={n}",
                f"{n} {len(ops)}\n" + "\n".join(ops) + "\n",
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_fenwick() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single element updates", "1 3\n7\nSUM 1 1\nADD 1 5\nSUM 1 1\n"),
        make_case("correctness", "range sums only", "5 3\n1 2 3 4 5\nSUM 1 5\nSUM 2 4\nSUM 3 3\n"),
        make_case("correctness", "negative values", "10 6\n3 -1 4 -5 9 -2 6 -5 3 5\nSUM 1 10\nSUM 3 7\nADD 4 8\nSUM 4 4\nADD 10 -5\nSUM 8 10\n"),
        make_case("correctness", "build from zero", "5 6\n0 0 0 0 0\nADD 1 5\nADD 2 6\nSUM 1 2\nADD 5 9\nSUM 1 5\nSUM 5 5\n"),
        make_case("correctness", "single index through zero", "1 4\n7\nADD 1 -7\nSUM 1 1\nADD 1 100\nSUM 1 1\n"),
    ]
    hard = []
    for n, q in [(12000, 1200), (16000, 1600), (20000, 2000), (24000, 2400), (28000, 2800)]:
        nums = [i % 11 - 5 for i in range(n)]
        ops = []
        for i in range(q):
            if i % 3 == 0:
                ops.append(f"ADD {((i * 97) % n) + 1} {(i % 9) - 4}")
            else:
                ops.append(f"SUM 1 {n}")
        hard.append(
            make_case(
                "anti_bruteforce",
                f"wide range sums on large array n={n}, q={q}",
                f"{n} {len(ops)}\n{ints_line(nums)}\n" + "\n".join(ops) + "\n",
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_median() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single element", "1\n42\n"),
        make_case("correctness", "small sample", "5\n5 2 10 4 8\n"),
        make_case("correctness", "all equal", f"20\n{ints_line([7] * 20)}\n"),
        make_case("correctness", "strictly decreasing", f"20\n{ints_line(range(20, 0, -1))}\n"),
        make_case("correctness", "duplicates around zero", "9\n42 -1 42 -1 42 -1 0 0 0\n"),
    ]
    hard = []
    for n, seed in [(5000, 11), (6000, 17), (7000, 23), (8000, 29), (9000, 31)]:
        nums = [((i * seed) % 100000) - 50000 for i in range(n)]
        hard.append(
            make_case(
                "anti_bruteforce",
                f"long stream requiring repeated sorting n={n}",
                f"{n}\n{ints_line(nums)}\n",
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_merge_k_lists() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single empty list", "1\n0\n\n"),
        make_case("correctness", "many singleton lists", "5\n1\n1\n1\n2\n1\n3\n1\n4\n1\n5\n"),
        make_case("correctness", "negatives and duplicates", "4\n3\n-5 -1 0\n3\n-4 -4 3\n3\n2 2 2\n1\n10\n"),
        make_case("correctness", "all lists empty", "3\n0\n\n0\n\n0\n\n"),
        make_case("correctness", "all zeros", "3\n3\n0 0 0\n1\n0\n2\n0 0\n"),
    ]
    hard = []
    for k, active in [(5000, 2500), (8000, 3500), (11000, 4500), (14000, 5500), (17000, 6500)]:
        parts = [str(k) + "\n"]
        for i in range(active):
            parts.append("1\n")
            parts.append(str(i * 2) + "\n")
        for _ in range(k - active):
            parts.append("0\n\n")
        hard.append(
            make_case(
                "anti_bruteforce",
                f"many lists with massive k={k}",
                "".join(parts),
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_dijkstra() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single node", "1 0\n"),
        make_case("correctness", "simple chain", "5 4\n1 2 1\n2 3 1\n3 4 1\n4 5 1\n"),
        make_case("correctness", "indirect path better than direct", "4 5\n1 2 10\n1 3 1\n3 2 1\n2 4 1\n3 4 100\n"),
        make_case("correctness", "zero-weight edges", "4 5\n1 2 0\n2 3 0\n1 3 5\n3 4 0\n2 4 7\n"),
        make_case("correctness", "unreachable nodes", "5 3\n2 3 1\n3 4 1\n4 5 1\n"),
    ]
    hard = []
    for n in [700, 900, 1100, 1300, 1500]:
        edges = []
        for i in range(1, n):
            edges.append(f"{i} {i + 1} 1")
        for i in range(1, n - 2):
            edges.append(f"{i} {i + 2} 2")
        for i in range(1, min(n, 400)):
            edges.append(f"1 {i} {i * 3}")
        hard.append(
            make_case(
                "anti_bruteforce",
                f"dense forward graph for Bellman-Ford n={n}",
                f"{n} {len(edges)}\n" + "\n".join(edges) + "\n",
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_trie() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single add and count", "2\nADD a\nCOUNT a\n"),
        make_case("correctness", "nested single-letter expansions", "7\nADD a\nADD aa\nADD aaa\nCOUNT a\nCOUNT aa\nCOUNT aaa\nCOUNT aaaa\n"),
        make_case("correctness", "disjoint prefixes", "5\nADD dog\nADD cat\nCOUNT d\nCOUNT c\nCOUNT z\n"),
        make_case("correctness", "deep prefix chain", "12\nADD ab\nADD abc\nADD abcd\nADD abcde\nADD abcdef\nCOUNT a\nCOUNT ab\nCOUNT abc\nCOUNT abcd\nCOUNT abcde\nCOUNT abcdef\nCOUNT abcdefg\n"),
        make_case("correctness", "repeated identical insertions", "24\n" + "\n".join(["ADD app"] * 20 + ["COUNT a", "COUNT ap", "COUNT app", "COUNT appl"]) + "\n"),
    ]
    hard = []
    for adds, counts in [(10000, 1000), (15000, 1500), (20000, 2000), (25000, 2500), (30000, 3000)]:
        ops = []
        for i in range(adds):
            ops.append(f"ADD word{i:05d}")
        for i in range(counts):
            ops.append(f"COUNT word{i % adds:05d}")
        hard.append(
            make_case(
                "anti_bruteforce",
                f"many words with many prefix scans adds={adds}",
                f"{len(ops)}\n" + "\n".join(ops) + "\n",
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


def gen_min_stack() -> list[dict]:
    cases = []
    correctness = [
        make_case("correctness", "single push min pop", "3\nPUSH 5\nMIN\nPOP\n"),
        make_case("correctness", "increasing pushes then pops", "8\nPUSH 1\nPUSH 2\nPUSH 3\nMIN\nPOP\nMIN\nPOP\nMIN\n"),
        make_case("correctness", "negative minima", "7\nPUSH -1\nPUSH -5\nMIN\nPUSH 0\nMIN\nPOP\nMIN\n"),
        make_case("correctness", "all equal values", "8\nPUSH 4\nPUSH 4\nPUSH 4\nMIN\nPOP\nMIN\nPOP\nMIN\n"),
        make_case("correctness", "duplicate minima and pops", "10\nPUSH 3\nPUSH 5\nMIN\nPUSH 2\nPUSH 2\nMIN\nPOP\nMIN\nPOP\nMIN\n"),
    ]
    hard = []
    for pushes, mins in [(10000, 10000), (15000, 15000), (20000, 20000), (25000, 25000), (30000, 30000)]:
        ops = [f"PUSH {pushes - i}" for i in range(pushes)]
        ops.extend(["MIN"] * mins)
        hard.append(
            make_case(
                "anti_bruteforce",
                f"deep stack with many MIN scans pushes={pushes}",
                f"{len(ops)}\n" + "\n".join(ops) + "\n",
            )
        )
    cases.extend(correctness)
    cases.extend(hard)
    return cases


GENERATORS = {
    "custom_sliding_window_maximum": gen_sliding_window,
    "custom_next_greater_element": gen_next_greater,
    "custom_largest_rectangle_histogram": gen_histogram,
    "custom_lru_cache_simulation": gen_lru,
    "custom_union_find_connectivity": gen_union_find,
    "custom_fenwick_range_sum": gen_fenwick,
    "custom_median_of_stream": gen_median,
    "custom_merge_k_sorted_lists": gen_merge_k_lists,
    "custom_dijkstra_shortest_path": gen_dijkstra,
    "custom_trie_prefix_counts": gen_trie,
    "custom_min_stack_operations": gen_min_stack,
}


def main() -> None:
    sample_by_id = {sample["problem_id"]: sample for sample in samples}
    exported = []
    verification_report = []

    for problem_id, generator in GENERATORS.items():
        sample = sample_by_id[problem_id]
        gold_code = sample["gold_standard_solution"]
        timeout_sec = sample["verification_info"].get("timeout_sec")
        cases = generator()
        if len(cases) != 10:
            raise ValueError(f"{problem_id} expected 10 cases, got {len(cases)}")

        output_cases = []
        for idx, case in enumerate(cases):
            output, matched = verify_case(problem_id, gold_code, case["input"])
            output_cases.append(
                {
                    "difficulty": case["difficulty"],
                    "note": case["note"],
                    "input": case["input"],
                    "output": output,
                }
            )
            verification_report.append(
                {
                    "problem_id": problem_id,
                    "case_index": idx,
                    "difficulty": case["difficulty"],
                    "note": case["note"],
                    "verified": matched,
                    "gold_only": not matched,
                    "input_chars": len(case["input"]),
                    "output_chars": len(output),
                }
            )

        exported.append(
            {
                "problem_id": problem_id,
                "task_type": sample["task_type"],
                "timeout_sec": TIMEOUT_OVERRIDES.get(problem_id, timeout_sec),
                "num_test_cases": len(output_cases),
                "test_cases": output_cases,
            }
        )

    Path("problem_test_cases_high_quality.json").write_text(
        json.dumps(exported, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    Path("problem_test_cases_high_quality_report.json").write_text(
        json.dumps(verification_report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("Wrote high-quality cases to problem_test_cases_high_quality.json")
    print("Wrote verification report to problem_test_cases_high_quality_report.json")


if __name__ == "__main__":
    main()
