"""The contract is read in parts: README_AGENTS.md first, and each topic only if it is needed."""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
START_PAGE = REPO / "README_AGENTS.md"
ROOT = REPO / "docs" / "contract"
README = ROOT / "README.md"  # for people: explains the folder, it is not part of the route
TOPICS = sorted(set(ROOT.rglob("*.md")) - {README})
MAX_START_PAGE, MAX_TOPIC = 7000, 7000  # characters: 4 are one token, approx.
ALWAYS = (
    "go ahead",
    "delete",
    "secrets",
    "docker exec",
    "Tests always",
    "output/",
    "I don't assume",
    "Language",
)


def links(file: Path) -> list[Path]:
    targets = re.findall(r"\]\(([^)#]+)", file.read_text(encoding="utf-8"))
    return [(file.parent / t).resolve() for t in targets if "://" not in t]


@pytest.mark.parametrize("file", [START_PAGE, README, *TOPICS], ids=lambda f: f.name)
def test_no_broken_links(file):
    assert not [t for t in links(file) if not t.exists()]


def test_every_topic_is_reached_in_two_hops_through_its_table():
    first = {t for t in links(START_PAGE) if t.is_relative_to(ROOT)}
    second = {t for topic in first for t in links(topic) if t.is_relative_to(ROOT)}
    assert set(TOPICS) <= first | second
    assert {t for t in TOPICS if t.parent == ROOT} <= first, "a row is missing on the start page"


def test_the_start_page_and_the_topics_are_short():
    assert len(START_PAGE.read_text(encoding="utf-8")) <= MAX_START_PAGE
    assert not [t.name for t in TOPICS if len(t.read_text(encoding="utf-8")) > MAX_TOPIC]


def test_what_always_applies_is_not_hidden_behind_a_link():
    text = START_PAGE.read_text(encoding="utf-8")
    section = text.split("## What always applies")[1].split("\n## ")[0]
    assert not [key for key in ALWAYS if key not in section]


def test_every_principle_is_named_at_the_entrances():
    """Each one is written in full once, in principles.md; the entrances name them all."""
    principles = (ROOT / "principles.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (?:💛|🧩|🌤️) ([^(\n]+)", principles, re.MULTILINE)
    names = [h.strip() for h in headings]
    assert len(names) == 3
    for file in (START_PAGE, REPO / "AGENTS.md", REPO / "docs" / "standard" / "START.md"):
        text = file.read_text(encoding="utf-8")
        assert not [n for n in names if n not in text], f"a principle is missing in {file.name}"


def test_nobody_cites_the_contract_by_number():
    """Topics have names: a "§7" would point to a section that no longer exists."""
    assert not [f.name for f in (START_PAGE, *TOPICS) if re.search(r"§\s?\d", f.read_text("utf-8"))]
