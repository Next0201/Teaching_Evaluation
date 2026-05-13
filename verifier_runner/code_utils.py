import textwrap

def build_student_file(code: str) -> str:
    """
    Wrap student code if necessary.
    Assumes code already defines required function.
    """
    return textwrap.dedent(code).strip() + "\n"
