"""The layers of src/ go in one direction only (principle 8, Hypermodularity).

Inside the frontend and the backend, a module imports its own layer or the ones below, never the
ones above. Between zones: the interface reaches the backend only through `frontend/services` and
never the database; the database knows no one; the logic (use_cases, services) does not import the
API or UI framework.

With modules (src/modules/, optional) the same order applies inside each one. A module uses from another
only what its `__init__.py` publishes, and never in a circle. Only the entrances know the modules.
"""

import ast
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
LEVELS = {
    "frontend": {
        "app": 0,
        "views": 1,
        "components": 2,
        "layout": 2,
        "state": 3,
        "services": 4,
        "visuals": 4,
    },
    "backend": {"api": 0, "use_cases": 1, "services": 2, "schemas": 3},
}
MUST_NOT_KNOW = {  # zone: zones it cannot import
    "frontend": {"database"},
    "backend": {"frontend"},
    "database": {"frontend", "backend"},
    "utils": {"frontend", "backend", "database", "analytics"},
}
LOGIC = {("backend", "use_cases"), ("backend", "services")}
# What a module offers in its __init__.py: backend only, without its API
PUBLISHED = ("published", "")
PUBLISHABLE = {("backend", layer) for layer in ("schemas", "services", "use_cases")}
ENTRANCES = {  # the only ones outside that know the modules, and what they take from them
    ("frontend", "app"): {("frontend", "views")},
    ("backend", "api"): {("backend", "api"), PUBLISHED},
}
FRAMEWORKS = {"fastapi", "starlette", "reflex", "flet"}  # add your project's own (03_stack)


def imported(text: str, module: str, is_package: bool) -> set[str]:
    """Full names that a module imports, with relative imports resolved."""
    names = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            names |= {alias.name for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                parts = module.split(".")
                drop = node.level - is_package
                parent = ".".join(parts[: len(parts) - drop])
                base = f"{parent}.{base}" if base else parent
            names |= {f"{base}.{alias.name}" for alias in node.names}
    return names


def place(name: str) -> tuple[str, str, str]:
    """(business module, zone, layer). `src.frontend.views.home` → ("", "frontend", "views")."""
    parts = [*name.split("."), "", "", "", ""]
    if parts[0] != "src":
        return ("", "", "")
    if parts[1] == "modules" and parts[2]:
        inside = (parts[3], parts[4]) if parts[3] in LEVELS else PUBLISHED
        return (parts[2], *inside)
    return ("", parts[1], parts[2])


def breaks_a_module(here: tuple[str, str, str], there: tuple[str, str, str]) -> bool:
    """Whether an import goes around what a module publishes, or ties a module to an entrance."""
    (owner, *mine), (other, *theirs) = here, there
    mine, theirs = tuple(mine), tuple(theirs)
    if other and other != owner:
        return theirs != PUBLISHED if owner else theirs not in ENTRANCES.get(mine, set())
    if owner and mine == PUBLISHED:
        return theirs != ("", "") and not (other and theirs in PUBLISHABLE)
    return bool(owner) and not other and theirs in ENTRANCES


def crossings(module: str, text: str, is_package: bool = False) -> list[str]:
    here = place(module)
    _, zone, layer = here
    bad = []
    for name in sorted(imported(text, module, is_package)):
        there = place(name)
        _, other_zone, other_layer = there
        levels = LEVELS.get(zone, {})
        goes_up = (
            zone == other_zone
            and layer in levels
            and other_layer in levels
            and levels[other_layer] < levels[layer]
        )
        to_backend = other_zone in {"backend", "published"}
        skips = zone == "frontend" and layer != "services" and to_backend
        framework = (zone, layer) in LOGIC and name.split(".")[0] in FRAMEWORKS
        forbidden = other_zone in MUST_NOT_KNOW.get(zone, set())
        if goes_up or skips or framework or forbidden or breaks_a_module(here, there):
            bad.append(f"{module} imports {name}")
    return bad


def sources(src: Path) -> list[tuple[str, str, bool]]:
    """(full name, text, is it a package) of each Python file."""
    found = []
    for path in sorted(src.rglob("*.py")):
        parts = path.relative_to(src.parent).with_suffix("").parts
        is_package = parts[-1] == "__init__"
        name = ".".join(parts[:-1] if is_package else parts)
        found.append((name, path.read_text(encoding="utf-8"), is_package))
    return found


def circle(files: list[tuple[str, str, bool]]) -> list[str]:
    """The business modules that depend on each other in a circle, or an empty list."""
    uses: dict[str, set[str]] = {}
    for name, text, is_package in files:
        owner = place(name)[0]
        others = {place(other)[0] for other in imported(text, name, is_package)}
        if owner:
            uses.setdefault(owner, set()).update(others - {"", owner})
    try:
        TopologicalSorter(uses).prepare()
    except CycleError as error:
        return error.args[1]
    return []


def test_no_layer_imports_upwards():
    assert [bad for source in sources(SRC) for bad in crossings(*source)] == []


def test_no_modules_depend_in_a_circle():
    assert circle(sources(SRC)) == []


@pytest.mark.parametrize(
    ("module", "text"),
    [
        ("src.frontend.components.button", "from src.frontend.views.home import Home"),
        ("src.frontend.components.button", "from ..views import home"),
        ("src.frontend.views.home", "import src.backend.services.payments"),
        ("src.frontend.services.api", "from src.database.session import get_session"),
        ("src.backend.services.payments", "from src.backend.use_cases.charge import charge"),
        ("src.backend.services.payments", "from src.backend import api"),
        ("src.backend.use_cases.charge", "from fastapi import HTTPException"),
        ("src.database.app.models.user", "from src.backend.services import roles"),
        ("src.utils.dates", "from src.database import connection"),
    ],
)
def test_detects_the_crossings(module, text):
    assert len(crossings(module, text)) == 1


@pytest.mark.parametrize(
    ("module", "text"),
    [
        ("src.frontend.app.app", "from src.frontend.views import home"),
        ("src.frontend.layout.frame", "from src.frontend.components import button"),
        ("src.frontend.services.api", "from src.backend.use_cases import charge"),
        (
            "src.backend.api.payments",
            "from fastapi import APIRouter\nfrom ..use_cases import charge",
        ),
        ("src.backend.services.payments", "from src.database.session import get_session"),
        ("src.analytics.ml.model", "import polars as pl"),
    ],
)
def test_lets_correct_imports_through(module, text):
    assert crossings(module, text) == []


def test_a_package_resolves_its_relative_imports():
    assert crossings("src.frontend.components", "from .button import Button", is_package=True) == []
    assert crossings("src.frontend.components", "from ..views import x", is_package=True) != []
