import json
import os
from pathlib import Path
import subprocess
import tempfile
import textwrap


from verifier_runner.verifier_runner import VerifierRunner


DATA_ROOT = Path("verifiable-coding-problems")


def read_first_sample():
    root = Path("verifiable-coding-problems")

    # 1) 先兼容旧逻辑：如果 jsonl 存在，就照旧读
    jsonl_candidates = [
        root / "train.jsonl",
        root / "test.jsonl",
    ]
    for p in jsonl_candidates:
        if p.exists():
            import json
            with p.open("r", encoding="utf-8") as f:
                first_line = f.readline()
            return str(p), json.loads(first_line)

    # 2) 新逻辑：parquet 分片
    data_dir = root / "data"
    if not data_dir.exists():
        raise FileNotFoundError(f"Cannot find {data_dir}")

    parquet_files = sorted(data_dir.glob("train-*.parquet"))
    if not parquet_files:
        parquet_files = sorted(data_dir.glob("test-*.parquet"))
    if not parquet_files:
        raise FileNotFoundError(f"Cannot find parquet files under {data_dir}")

    # 用 datasets 读第一片的第一条，最稳（字段保持原样）
    from datasets import load_dataset
    ds = load_dataset("parquet", data_files={"train": str(parquet_files[0])})
    sample = ds["train"][0]
    return str(parquet_files[0]), sample

def pick_solution(sample):
    # 先跑通 demo：把 gold_standard_solution 当作 student_code
    if "gold_standard_solution" in sample and sample["gold_standard_solution"]:
        return sample["gold_standard_solution"]

    # 兼容其它可能字段（如果以后你换成模型输出）
    for k in ["solution", "student_solution", "pred", "prediction", "generated_solution", "completion", "answer"]:
        if k in sample and sample[k]:
            return sample[k]

    raise KeyError(f"Cannot find solution field. Available keys: {list(sample.keys())}")


def pick_verifier(sample):
    """
    Return (verifier_kind, verifier_val)
    """
    vi = sample.get("verification_info", None)
    if vi is None:
        raise KeyError(f"No verification_info in sample. keys={list(sample.keys())}")

    # 1) 如果是字符串：通常是 dict 的 repr / JSON 字符串
    if isinstance(vi, str):
        vi_str = vi.strip()
        parsed = None

        # 1.1 先尝试 JSON
        try:
            import json
            parsed = json.loads(vi_str)
        except Exception:
            parsed = None

        # 1.2 再尝试 Python literal（你这个是单引号，所以这个最有效）
        if parsed is None:
            try:
                import ast
                parsed = ast.literal_eval(vi_str)
            except Exception as e:
                raise ValueError(f"verification_info is str but cannot be parsed. head={vi_str[:200]}") from e

        vi = parsed  # 现在变成 dict

    # 2) dict 情况：提取 test cases
    if isinstance(vi, dict):
        # 常见字段：test_cases
        if "test_cases" in vi and vi["test_cases"]:
            return "stdin_stdout", vi

        # 兼容其它命名
        for k in ["tests", "unit_tests", "cases", "io_tests"]:
            if k in vi and vi[k]:
                return "stdin_stdout", {k: vi[k], "language": vi.get("language", "python")}

        # 兜底：把整个 dict 往后传
        return "stdin_stdout", vi

    # 3) 其它类型兜底
    return "stdin_stdout", {"raw": vi, "language": "python"}


def run_stdin_stdout_python(code: str, test_cases, timeout_sec=12):
    """
    code: 学生代码（python 源码字符串）
    test_cases: list[dict], 每个形如 {"type":"stdin_stdout","input":"...","output":"..."}
    Return: dict with pass/fail + logs
    """
    logs = []
    all_pass = True

    # 写临时 py 文件
    with tempfile.TemporaryDirectory() as td:
        prog_path = f"{td}/main.py"
        with open(prog_path, "w", encoding="utf-8") as f:
            f.write(code.strip() + "\n")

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
                logs.append({"case": i, "status": "timeout"})
                continue

            stdout = p.stdout
            stderr = p.stderr
            rc = p.returncode

            # 对拍：常见处理是去掉行尾空格并去掉末尾多余换行
            def norm(s):
                return "\n".join([line.rstrip() for line in s.strip("\n").splitlines()])

            ok = (rc == 0) and (norm(stdout) == norm(tc_out))

            if not ok:
                all_pass = False

            logs.append({
                "case": i,
                "status": "pass" if ok else "fail",
                "returncode": rc,
                "stdout_preview": stdout[:500],
                "stderr_preview": stderr[:500],
                "expected_preview": tc_out[:500],
            })

    return {"passed": all_pass, "logs": logs}


def resolve_timeout_sec(verification_info, default=2.0):
    if not isinstance(verification_info, dict):
        return default
    try:
        return float(verification_info.get("timeout_sec", default))
    except (TypeError, ValueError):
        return default

import re

def strip_code_fences(code: str) -> str:
    if not isinstance(code, str):
        return code

    s = code.strip()

    # 去掉 ```python / ``` 等 fence（只处理最常见的包裹形式）
    if s.startswith("```"):
        # 去掉第一行 ```xxx
        lines = s.splitlines()
        if len(lines) >= 2 and lines[0].startswith("```"):
            lines = lines[1:]
        # 去掉最后一行 ```
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        s = "\n".join(lines).strip()

    return s


def main():
    jsonl_path, sample = read_first_sample()
    print(f"[OK] Loaded first sample from: {jsonl_path}")
    print(f"[INFO] Sample keys: {list(sample.keys())}")
    vi = sample.get("verification_info", {})
    print("[INFO] verification_info type:", type(vi))
    if isinstance(vi, dict):
        print("[INFO] verification_info keys:", list(vi.keys()))
    # 只打印前 800 字符，避免太长
        import json
        print("[INFO] verification_info preview:", json.dumps(vi, ensure_ascii=False)[:800])
    else:
        print("[INFO] verification_info preview:", str(vi)[:800])


    student_code = pick_solution(sample)
    student_code = strip_code_fences(student_code)

    verifier_kind, verifier_val = pick_verifier(sample)

    if verifier_kind == "path":
        runner = VerifierRunner(verifier_path=verifier_val)
        print(f"[OK] Using verifier file: {verifier_val}")
    else:
        runner = VerifierRunner(verifier_code=verifier_val)
        print("[OK] Using embedded verifier code from sample field")

    # verifier_val 是我们解析后的 dict，里面有 test_cases
    test_cases = verifier_val.get("test_cases", [])
    timeout_sec = resolve_timeout_sec(verifier_val)
    res = run_stdin_stdout_python(student_code, test_cases, timeout_sec=timeout_sec)
    print("[RESULT] passed =", res["passed"])
    print("[RESULT] first log =", res["logs"][0] if res["logs"] else None)

    print("\n===== RESULT =====")
    print("passed:", res["passed"])
    import json

    print("\n===== SAMPLE PREVIEW =====")
    print("problem_id:", sample.get("problem_id"))
    print("task_type:", sample.get("task_type"))
    print("timeout_sec:", timeout_sec)
    print("prompt (head):")
    print(sample["prompt"][:500])
    
    print("\n--- gold_standard_solution (head) ---")
    print(strip_code_fences(sample["gold_standard_solution"])[:500])
    
    # verification_info 已经是 str，这里直接 parse 一下再打印
    import ast
    vi = ast.literal_eval(sample["verification_info"])
    print("\n--- verification_info ---")
    print(json.dumps(vi, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
