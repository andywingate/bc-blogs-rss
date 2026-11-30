"""Repo validation: every YAML file parses (PyYAML), and every Python file
compiles. Used by the PR checks workflow.

    python tests/validate.py
"""
import py_compile
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".git", ".venv", "venv", "node_modules", ".temp", "__pycache__"}


def files(pattern: str):
    for p in sorted(ROOT.rglob(pattern)):
        if not SKIP.intersection(p.relative_to(ROOT).parts):
            yield p


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    problems, yaml_n, py_n = [], 0, 0
    for p in [*files("*.yml"), *files("*.yaml")]:
        yaml_n += 1
        try:
            data = yaml.safe_load(p.read_text(encoding="utf-8"))
            if data is None:
                problems.append(f"{p.relative_to(ROOT)}: file is empty")
        except yaml.YAMLError as exc:
            problems.append(f"{p.relative_to(ROOT)}: invalid YAML: {exc}")
    for p in files("*.py"):
        py_n += 1
        try:
            py_compile.compile(str(p), doraise=True, cfile=str(Path(__file__).parent / ".pyc-check"))
        except py_compile.PyCompileError as exc:
            problems.append(f"{p.relative_to(ROOT)}: doesn't compile: {exc.msg}")
    Path(Path(__file__).parent / ".pyc-check").unlink(missing_ok=True)
    for msg in problems:
        print(f"FAIL {msg}")
    print(f"{yaml_n} YAML files and {py_n} Python files checked, {len(problems)} problem(s).")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
