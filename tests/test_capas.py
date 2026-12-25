"""Las capas de src/ van en una sola dirección (principio 8, Hipermodularidad).

Dentro del frontend y del backend, un módulo importa su propia capa o las de abajo, nunca las de
arriba. Entre zonas: la interfaz llega al backend solo por `frontend/services` y nunca a la base; la
base no conoce a nadie; la lógica (use_cases, services) no importa el framework de la API ni de la UI.
"""

import ast
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
NIVELES = {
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
NO_CONOCE = {  # zona: zonas que no puede importar
    "frontend": {"database"},
    "backend": {"frontend"},
    "database": {"frontend", "backend"},
    "utils": {"frontend", "backend", "database", "analytics"},
}
LOGICA = {("backend", "use_cases"), ("backend", "services")}
FRAMEWORKS = {"fastapi", "starlette", "reflex", "flet"}  # agrega el de tu proyecto (03_stack)


def importados(texto: str, modulo: str, es_paquete: bool) -> set[str]:
    """Nombres completos que importa un módulo, con los relativos resueltos."""
    nombres = set()
    for nodo in ast.walk(ast.parse(texto)):
        if isinstance(nodo, ast.Import):
            nombres |= {alias.name for alias in nodo.names}
        elif isinstance(nodo, ast.ImportFrom):
            base = nodo.module or ""
            if nodo.level:
                partes = modulo.split(".")
                quitar = nodo.level - es_paquete
                padre = ".".join(partes[: len(partes) - quitar])
                base = f"{padre}.{base}" if base else padre
            nombres |= {f"{base}.{alias.name}" for alias in nodo.names}
    return nombres


def zona_y_capa(modulo: str) -> tuple[str, str]:
    """`src.frontend.views.inicio` → ("frontend", "views"). Fuera de src: ("", "")."""
    partes = [*modulo.split("."), "", ""]
    return (partes[1], partes[2]) if partes[0] == "src" else ("", "")


def cruces(modulo: str, texto: str, es_paquete: bool = False) -> list[str]:
    zona, capa = zona_y_capa(modulo)
    malos = []
    for nombre in sorted(importados(texto, modulo, es_paquete)):
        otra_zona, otra_capa = zona_y_capa(nombre)
        niveles = NIVELES.get(zona, {})
        sube = (
            zona == otra_zona
            and capa in niveles
            and otra_capa in niveles
            and niveles[otra_capa] < niveles[capa]
        )
        salta = (zona, otra_zona) == ("frontend", "backend") and capa != "services"
        framework = (zona, capa) in LOGICA and nombre.split(".")[0] in FRAMEWORKS
        if sube or salta or framework or otra_zona in NO_CONOCE.get(zona, set()):
            malos.append(f"{modulo} importa {nombre}")
    return malos


def test_ninguna_capa_importa_hacia_arriba():
    malos = []
    for ruta in SRC.rglob("*.py"):
        partes = ruta.relative_to(SRC.parent).with_suffix("").parts
        es_paquete = partes[-1] == "__init__"
        modulo = ".".join(partes[:-1] if es_paquete else partes)
        malos += cruces(modulo, ruta.read_text(encoding="utf-8"), es_paquete)
    assert malos == []


@pytest.mark.parametrize(
    ("modulo", "texto"),
    [
        ("src.frontend.components.boton", "from src.frontend.views.inicio import Inicio"),
        ("src.frontend.components.boton", "from ..views import inicio"),
        ("src.frontend.views.inicio", "import src.backend.services.pagos"),
        ("src.frontend.services.api", "from src.database.session import get_session"),
        ("src.backend.services.pagos", "from src.backend.use_cases.cobrar import cobrar"),
        ("src.backend.services.pagos", "from src.backend import api"),
        ("src.backend.use_cases.cobrar", "from fastapi import HTTPException"),
        ("src.database.app.models.usuario", "from src.backend.services import roles"),
        ("src.utils.fechas", "from src.database import connection"),
    ],
)
def test_detecta_los_cruces(modulo, texto):
    assert len(cruces(modulo, texto)) == 1


@pytest.mark.parametrize(
    ("modulo", "texto"),
    [
        ("src.frontend.app.app", "from src.frontend.views import inicio"),
        ("src.frontend.layout.marco", "from src.frontend.components import boton"),
        ("src.frontend.services.api", "from src.backend.use_cases import cobrar"),
        ("src.backend.api.pagos", "from fastapi import APIRouter\nfrom ..use_cases import cobrar"),
        ("src.backend.services.pagos", "from src.database.session import get_session"),
        ("src.analytics.ml.modelo", "import polars as pl"),
    ],
)
def test_deja_pasar_lo_correcto(modulo, texto):
    assert cruces(modulo, texto) == []


def test_un_paquete_resuelve_sus_imports_relativos():
    assert cruces("src.frontend.components", "from .boton import Boton", es_paquete=True) == []
    assert cruces("src.frontend.components", "from ..views import x", es_paquete=True) != []
