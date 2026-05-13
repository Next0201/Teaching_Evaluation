import subprocess

class ExecutionResult:
    def __init__(self, passed: bool, stdout: str, stderr: str, timeout: bool, returncode: int):
        self.passed = passed
        self.stdout = stdout
        self.stderr = stderr
        self.timeout = timeout
        self.returncode = returncode

def run_python_file(path: str, timeout_sec: float = 2.0) -> ExecutionResult:
    try:
        proc = subprocess.run(
            ["python", path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout_sec,
            text=True,
        )
        return ExecutionResult(
            passed=(proc.returncode == 0),
            stdout=proc.stdout or "",
            stderr=proc.stderr or "",
            timeout=False,
            returncode=proc.returncode,
        )
    except subprocess.TimeoutExpired as e:
        return ExecutionResult(
            passed=False,
            stdout=(e.stdout or ""),
            stderr="TIMEOUT",
            timeout=True,
            returncode=-1,
        )
