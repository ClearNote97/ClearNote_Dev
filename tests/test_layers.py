"""The layers of src/ go in one direction only (principle 8, Hypermodularity).

Inside the frontend and the backend, a module imports its own layer or the ones below, never the
ones above. Between zones: the interface reaches the backend only through `frontend/services` and
never the database; the database knows no one; the logic (use_cases, services) does not import the
API or UI framework.
"""

import ast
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


def zone_and_layer(module: str) -> tuple[str, str]:
    """`src.frontend.views.home` → ("frontend", "views"). Outside src: ("", "")."""
    parts = [*module.split("."), "", ""]
    return (parts[1], parts[2]) if parts[0] == "src" else ("", "")


def crossings(module: str, text: str, is_package: bool = False) -> list[str]:
    zone, layer = zone_and_layer(module)
    bad = []
    for name in sorted(imported(text, module, is_package)):
        other_zone, other_layer = zone_and_layer(name)
        levels = LEVELS.get(zone, {})
        goes_up = (
            zone == other_zone
            and layer in levels
            and other_layer in levels
            and levels[other_layer] < levels[layer]
        )
        skips = (zone, other_zone) == ("frontend", "backend") and layer != "services"
        framework = (zone, layer) in LOGIC and name.split(".")[0] in FRAMEWORKS
        if goes_up or skips or framework or other_zone in MUST_NOT_KNOW.get(zone, set()):
            bad.append(f"{module} imports {name}")
    return bad


def test_no_layer_imports_upwards():
    bad = []
    for path in SRC.rglob("*.py"):
        parts = path.relative_to(SRC.parent).with_suffix("").parts
        is_package = parts[-1] == "__init__"
        module = ".".join(parts[:-1] if is_package else parts)
        bad += crossings(module, path.read_text(encoding="utf-8"), is_package)
    assert bad == []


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
