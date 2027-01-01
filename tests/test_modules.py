"""The shape of src/modules/ (optional): every business module is a small copy of src/.

It checks the names, that there are no empty folders and that the database stays outside. What one
module may import from another is in test_layers.py. Without modules there is nothing to check.
"""

import ast
import re
from pathlib import Path

import pytest
from test_layers import LEVELS, circle, crossings, sources
from test_structure import project

ROOT = Path(__file__).resolve().parents[1]
LAYERS = {  # the same names as src/; app and layout belong to the whole application
    "backend": set(LEVELS["backend"]),
    "frontend": set(LEVELS["frontend"]) - {"app", "layout"},
}
TAKEN = {*LAYERS, *LEVELS["backend"], *LEVELS["frontend"]}  # not valid as a business name
ONLY_DESCRIBES = {"README.md", "__init__.py"}


def children(folder: Path) -> list[Path]:
    """What is in a folder, without caches or the files that only describe it."""
    skip = ONLY_DESCRIBES | {"__pycache__"}
    return sorted(p for p in folder.iterdir() if p.name not in skip) if folder.is_dir() else []


def is_empty(folder: Path) -> bool:
    return all(child.is_dir() and is_empty(child) for child in children(folder))


def empty_folders(folder: Path) -> list[Path]:
    """Folders with no content of their own; of a whole empty branch, only the first one."""
    if is_empty(folder):
        return [folder]
    return [e for child in children(folder) if child.is_dir() for e in empty_folders(child)]


def defines_a_table(path: Path) -> bool:
    """A SQLModel table: `class Order(SQLModel, table=True)`."""
    return any(
        keyword.arg == "table" and getattr(keyword.value, "value", False) is True
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8")))
        if isinstance(node, ast.ClassDef)
        for keyword in node.keywords
    )


def unknown_names(module: Path) -> list[Path]:
    """What does not exist in the skeleton: at the first level (zones) and the second (layers)."""
    zones = children(module)
    bad = [z for z in zones if z.name not in LAYERS or not z.is_dir()]
    for zone in (z for z in zones if z not in bad):
        bad += [c for c in children(zone) if c.name not in LAYERS[zone.name] or not c.is_dir()]
    return [b for b in bad if b.name != "database"]  # it has its own message


def violations(root: Path) -> list[str]:
    bad = []
    for module in children(root / "src" / "modules"):
        if not (module.is_dir() and re.fullmatch(r"[a-z][a-z0-9_]*", module.name)):
            bad.append((module, "only folders go here, named after a business area in snake_case"))
            continue
        if module.name in TAKEN | {"database"}:
            bad.append((module, "name it after the business area, not after a layer"))
            continue
        bad += [(module / f, "is missing") for f in ONLY_DESCRIBES if not (module / f).exists()]
        bad += [(p, "is not a name of the skeleton") for p in unknown_names(module)]
        bad += [(p, "is empty: delete it") for p in empty_folders(module)]
        databases = [p for p in module.rglob("database") if p.is_dir()]
        tables = [p for p in module.rglob("*.py") if defines_a_table(p)]
        bad += [(p, "the database is only in src/database/") for p in databases + tables]
    return [f"{path.relative_to(root).as_posix()}: {reason}" for path, reason in bad]


def test_the_modules_have_the_shape_of_src():
    assert violations(ROOT) == []


ORDERS = "src/modules/orders"
BASE = {f"{ORDERS}/__init__.py": "", f"{ORDERS}/README.md": "# Orders\n"}
CODE = {**BASE, f"{ORDERS}/backend/use_cases/place_order.py": 1}


@pytest.mark.parametrize(
    "files",
    [
        {},
        {"src/modules/README.md": "", "src/modules/__init__.py": ""},
        CODE,
        {**CODE, f"{ORDERS}/backend/__init__.py": "", f"{ORDERS}/backend/schemas/order.py": 1},
        {**CODE, f"{ORDERS}/frontend/views/list.py": 1, f"{ORDERS}/frontend/visuals/box.svg": ""},
        {**CODE, f"{ORDERS}/backend/services/prices/rules.py": 1},
        {**CODE, "src/database/app/models/order.py": "class Order(SQLModel, table=True): ..."},
    ],
)
def test_lets_correct_modules_through(tmp_path, files):
    assert violations(project(tmp_path, files)) == []


@pytest.mark.parametrize(
    ("files", "expected"),
    [
        ({**CODE, f"{ORDERS}/domain/order.py": 1}, "orders/domain: is not a name"),
        ({**CODE, f"{ORDERS}/backend/helpers/x.py": 1}, "backend/helpers: is not a name"),
        ({**CODE, f"{ORDERS}/backend/loose.py": 1}, "backend/loose.py: is not a name"),
        ({**CODE, f"{ORDERS}/frontend/app/app.py": 1}, "frontend/app: is not a name"),
        ({"src/modules/Orders/backend/services/x.py": 1}, "snake_case"),
        ({"src/modules/orders.py": 1}, "only folders go here"),
        ({"src/modules/services/backend/services/x.py": 1}, "not after a layer"),
        ({f"{ORDERS}/__init__.py": "", f"{ORDERS}/backend/services/x.py": 1}, "README.md: is miss"),
        ({f"{ORDERS}/README.md": "", f"{ORDERS}/backend/services/x.py": 1}, "__init__.py: is miss"),
        (BASE, "modules/orders: is empty"),
        ({**CODE, f"{ORDERS}/backend/services/__init__.py": ""}, "backend/services: is empty"),
        ({**CODE, f"{ORDERS}/frontend/views/README.md": ""}, "orders/frontend: is empty"),
        ({**CODE, f"{ORDERS}/database/session.py": 1}, "orders/database: the database"),
        ({**CODE, f"{ORDERS}/backend/services/database/x.py": 1}, "services/database: the data"),
        (
            {**CODE, f"{ORDERS}/backend/schemas/o.py": "class O(SQLModel, table=True): ..."},
            "schemas/o.py: the database",
        ),
    ],
)
def test_detects_what_breaks_the_shape(tmp_path, files, expected):
    bad = violations(project(tmp_path, files))
    assert len(bad) == 1, bad
    assert expected in bad[0]


SHOP = "src.modules.shop"


@pytest.mark.parametrize(
    ("module", "text"),
    [
        (f"{SHOP}.backend.use_cases.buy", "from src.modules.orders import place_order"),
        (f"{SHOP}.backend.use_cases.buy", "from src.modules import orders"),
        (f"{SHOP}.backend.use_cases.buy", "from ..services import prices"),
        (f"{SHOP}.backend.services.stock", "from src.database.session import get_session"),
        (f"{SHOP}.frontend.services.client", "from ...backend.use_cases import buy"),
        (f"{SHOP}.frontend.services.client", "from src.modules.orders import place_order"),
        (f"{SHOP}.frontend.views.home", "from src.frontend.components import button"),
        ("src.frontend.app.routes", f"from {SHOP}.frontend.views import home"),
        ("src.backend.api.main", f"from {SHOP}.backend.api import router"),
    ],
)
def test_lets_correct_imports_through(module, text):
    assert crossings(module, text) == []


@pytest.mark.parametrize(
    ("module", "text"),
    [
        (f"{SHOP}.backend.use_cases.buy", "from src.modules.orders.backend.services import tax"),
        (f"{SHOP}.backend.use_cases.buy", "from src.modules.orders import backend"),
        (f"{SHOP}.frontend.views.home", "from src.modules.orders.frontend.components import row"),
        (f"{SHOP}.frontend.views.home", "from src.modules.orders import place_order"),
        (f"{SHOP}.backend.services.stock", "from ..use_cases import buy"),
        (f"{SHOP}.backend.services.stock", "from ...frontend.views import home"),
        (f"{SHOP}.backend.services.stock", "from fastapi import HTTPException"),
        (f"{SHOP}.frontend.components.card", "from ..views import home"),
        (f"{SHOP}.frontend.components.card", "from src.frontend.views import home"),
        (f"{SHOP}.frontend.views.home", "from ...backend.use_cases import buy"),
        (f"{SHOP}.frontend.services.client", "from src.database.session import get_session"),
        (f"{SHOP}.backend.api.routes", "from src.backend.api import main"),
        ("src.backend.services.mail", f"from {SHOP} import buy"),
        ("src.frontend.layout.menu", f"from {SHOP}.frontend.views import home"),
        ("src.frontend.app.routes", f"from {SHOP}.frontend.state import cart"),
        ("src.utils.dates", f"from {SHOP} import buy"),
    ],
)
def test_detects_the_crossings(module, text):
    assert len(crossings(module, text)) == 1


def test_a_module_publishes_only_its_backend():
    def publishes(text: str) -> bool:
        return crossings(SHOP, text, is_package=True) == []

    assert publishes("from .backend.use_cases.buy import buy\nfrom .backend.schemas import Cart")
    assert not publishes("from .frontend.views import home")
    assert not publishes("from .backend.api import router")
    assert not publishes("from src.modules.orders.backend.services import tax")


def test_detects_a_circle(tmp_path):
    one_way = {"src/modules/shop/backend/services/a.py": "from src.modules.orders import x\n"}
    assert circle(sources(project(tmp_path, one_way) / "src")) == []
    and_back = {"src/modules/orders/backend/services/b.py": "from ....stock import y\n"}
    closes = {"src/modules/stock/backend/services/c.py": "from src.modules import shop\n"}
    files = sources(project(tmp_path, {**and_back, **closes}) / "src")
    assert set(circle(files)) == {"shop", "orders", "stock"}
