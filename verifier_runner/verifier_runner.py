import os
import shutil
import tempfile
from typing import Optional

from verifier_runner.sandbox import run_python_file, ExecutionResult


class VerifierRunner:
    def __init__(self, verifier_path: Optional[str] = None, verifier_code: Optional[str] = None):
        if not verifier_path and not verifier_code:
            raise ValueError("Need either verifier_path or verifier_code.")
        self.verifier_path = verifier_path
        self.verifier_code = verifier_code

    def run(self, student_code: str, timeout_sec: float = 2.0) -> ExecutionResult:
        with tempfile.TemporaryDirectory() as tmpdir:
            # write solution
            solution_path = os.path.join(tmpdir, "solution.py")
            with open(solution_path, "w", encoding="utf-8") as f:
                f.write(student_code.strip() + "\n")

            # prepare verifier.py
            verifier_dst = os.path.join(tmpdir, "verifier.py")
            if self.verifier_path:
                shutil.copy(self.verifier_path, verifier_dst)
            else:
                with open(verifier_dst, "w", encoding="utf-8") as f:
                    f.write(self.verifier_code.strip() + "\n")

            # run in tmpdir
            cwd = os.getcwd()
            try:
                os.chdir(tmpdir)
                res = run_python_file("verifier.py", timeout_sec=timeout_sec)
            finally:
                os.chdir(cwd)

            return res
