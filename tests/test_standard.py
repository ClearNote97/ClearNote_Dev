"""The standard is a graph of files: enter through START.md and open only what is needed."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1] / "docs" / "standard"
START = ROOT / "START.md"
README = ROOT / "README.md"  # for people: explains the folder, it is not part of the path
FILES = sorted(set(ROOT.rglob("*.md")) - {README})
MAXIMUM = {"START.md": 2500, "topics": 3000, "rules": 2500}  # characters: 4 are about one token
PARTS = (
    "**Status:** approved on",
    "**What to do:**",
    "**Why:**",
    "**Source:**",
    "**How to check:**",
)


def links(file: Path) -> list[Path]:
    targets = re.findall(r"\]\(([^)#]+)", file.read_text(encoding="utf-8"))
    return [(file.parent / t).resolve() for t in targets if "://" not in t]


def test_no_link_is_broken_or_leaves_the_folder():
    for file in (*FILES, README):
        for target in links(file):
            assert target.is_file(), f"{file.name}: broken link to {target}"
            assert target.is_relative_to(ROOT), f"{file.name} depends on something external"


def test_everything_is_reached_in_two_hops():
    reached = level = {START}
    for _ in range(2):
        level = {t for f in level for t in links(f)}
        reached = reached | level
    assert set(FILES) == reached


@pytest.mark.parametrize("file", FILES, ids=lambda f: f.name)
def test_each_file_is_short(file):
    kind = file.relative_to(ROOT).parts[0]
    assert len(file.read_text(encoding="utf-8")) <= MAXIMUM[kind]


def test_each_link_says_when_to_open_it():
    for file in (START, *(ROOT / "topics").glob("*.md")):
        for line in file.read_text(encoding="utf-8").splitlines():
            if "](" in line:
                cells = [c.strip() for c in line.strip("|").split("|")]
                assert len(cells) == 2, f"{file.name}: {line}"
                assert all(cells), f"{file.name}: {line}"


def test_each_rule_belongs_to_a_single_topic():
    cited = [t for topic in (ROOT / "topics").glob("*.md") for t in links(topic)]
    assert sorted(cited) == sorted(set(cited))


def test_each_rule_is_complete():
    rules = list((ROOT / "rules").glob("*.md"))
    assert rules
    for rule in rules:
        text = rule.read_text(encoding="utf-8")
        assert text.startswith(f"# {rule.stem} — ")
        assert not [p for p in PARTS if p not in text], rule.name
