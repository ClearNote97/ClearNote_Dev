"""Hypermodularity: one file, one purpose, and it can be read in one sitting.

The rule and its reason are in docs/contract/principles.md. If this test fails, the
way out is to split by responsibility; not to raise the number or cut the file into two halves.

Are you adopting the template in a project with long files? List them in LEGACY with their size
today. From then on they may only shrink: if they grow it fails, and if they shrink you update
the number.
"""

import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = ("src", "tests")
ENTRY_POINTS = "src/frontend/**/app.py"  # entry points: they only start things
TARGET, CAP, TOLERANCE = 200, 250, 0.10  # lines per file; share of files that may exceed TARGET
CLASS_CAP, ENTRY_CAP = 150, 40
LEGACY: dict[str, int] = {}  # {"src/old.py": 612, "src/old.py::Class": 300}


def measure(root: Path) -> list[tuple[str, int, int, int]]:
    """(name, lines, target, cap) of each file and class. Migrations (versions/) do not count."""
    measured = []
    entries = set(root.glob(ENTRY_POINTS))
    for path in (p for folder in FOLDERS for p in (root / folder).rglob("*.py")):
        if "versions" in path.parts:
            continue
        name, text = path.relative_to(root).as_posix(), path.read_text(encoding="utf-8")
        limits = (ENTRY_CAP, ENTRY_CAP) if path in entries else (TARGET, CAP)
        measured.append((name, len(text.splitlines()), *limits))
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.ClassDef):
                lines = node.end_lineno - node.lineno + 1
                measured.append((f"{name}::{node.name}", lines, CLASS_CAP, CLASS_CAP))
    return measured


def violations(root: Path, legacy: dict[str, int]) -> list[str]:
    measured = measure(root)
    bad, long_files = [], []
    for name, lines, target, cap in measured:
        if name in legacy:
            before = legacy[name]
            if lines > before:
                bad.append(f"{name}: grew from {before} to {lines} lines; it may only shrink")
            elif lines <= target:
                bad.append(f"{name}: already complies ({lines} lines); remove it from LEGACY")
            elif lines < before:
                bad.append(f"{name}: went down to {lines} lines; update its number in LEGACY")
        elif lines > cap:
            bad.append(f"{name}: {lines} lines (cap {cap})")
        elif lines > target:
            long_files.append(f"{name}: {lines} lines")
    names = {name for name, *_ in measured}
    bad += [f"{n}: no longer exists; remove it from LEGACY" for n in legacy if n not in names]
    files = sum("::" not in name for name in names)
    if len(long_files) > max(1, TOLERANCE * files):
        bad.append(f"Too many files above {TARGET} lines: {long_files}")
    return bad


def test_the_project_is_hypermodular():
    assert violations(ROOT, LEGACY) == []


def project(root: Path, files: dict[str, int | str]) -> Path:
    for name, content in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        text = "x = 1\n" * content if isinstance(content, int) else content
        path.write_text(text, encoding="utf-8")
    return root


@pytest.mark.parametrize(
    ("files", "legacy", "expected"),
    [
        ({}, {}, None),
        ({"src/a.py": CAP}, {}, None),
        ({"src/a.py": CAP + 1}, {}, "cap 250"),
        ({"src/a.py": TARGET + 1, "src/b.py": TARGET + 1}, {}, "Too many files"),
        ({"src/a.py": "class A:\n" + "    x = 1\n" * CLASS_CAP}, {}, "::A: 151 lines"),
        ({"src/frontend/app/app.py": ENTRY_CAP}, {}, None),
        ({"src/frontend/app/app.py": ENTRY_CAP + 1}, {}, "cap 40"),
        ({"src/a.py": 600}, {"src/a.py": 600}, None),
        ({"src/a.py": 601}, {"src/a.py": 600}, "grew"),
        ({"src/a.py": 599}, {"src/a.py": 600}, "update its number"),
        ({"src/a.py": TARGET}, {"src/a.py": 600}, "already complies"),
        ({}, {"src/a.py": 600}, "no longer exists"),
    ],
)
def test_the_rule_detects_what_it_should(tmp_path, files, legacy, expected):
    bad = violations(project(tmp_path, files), legacy)
    assert (bad == []) if expected is None else (len(bad) == 1 and expected in bad[0])
