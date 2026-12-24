"""Hipermodularidad: un archivo, un propósito, y que se lea de una sentada.

La regla y su porqué están en README_AGENTS.md ("Los dos principios"). Si esta prueba falla, la
salida es dividir por responsabilidad; no subir el número ni partir el archivo en dos mitades.
"""

import ast
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
CARPETAS = ("src", "tests")
META, TOPE, EXCEPCIONES = 200, 250, 0.10  # líneas por archivo; proporción que puede pasar de META
TOPE_CLASE = 150


def archivos(raiz: Path) -> list[Path]:
    """Los .py del proyecto. Las migraciones generadas (versions/) no cuentan."""
    todos = [p for carpeta in CARPETAS for p in (raiz / carpeta).rglob("*.py")]
    return [p for p in todos if "versions" not in p.parts]


def incumplimientos(raiz: Path) -> list[str]:
    malos, largos, rutas = [], [], archivos(raiz)
    for ruta in rutas:
        nombre, texto = ruta.relative_to(raiz).as_posix(), ruta.read_text(encoding="utf-8")
        lineas = len(texto.splitlines())
        if lineas > TOPE:
            malos.append(f"{nombre}: {lineas} líneas (tope {TOPE})")
        elif lineas > META:
            largos.append(f"{nombre}: {lineas} líneas")
        for nodo in ast.walk(ast.parse(texto)):
            if isinstance(nodo, ast.ClassDef):
                tamano = nodo.end_lineno - nodo.lineno + 1
                if tamano > TOPE_CLASE:
                    malos.append(
                        f"{nombre}: clase {nodo.name}, {tamano} líneas (tope {TOPE_CLASE})"
                    )
    if len(largos) > max(1, EXCEPCIONES * len(rutas)):
        malos.append(f"Demasiados archivos por encima de {META} líneas: {largos}")
    return malos


def test_el_proyecto_es_hipermodular():
    assert incumplimientos(RAIZ) == []


@pytest.mark.parametrize(
    ("contenidos", "esperado"),
    [
        ([], None),
        (["x = 1\n" * TOPE], None),
        (["x = 1\n" * (TOPE + 1)], "tope 250"),
        (["x = 1\n" * (META + 1)] * 2, "Demasiados archivos"),
        (["class A:\n" + "    x = 1\n" * TOPE_CLASE], "clase A"),
    ],
)
def test_la_regla_detecta_lo_que_debe(tmp_path, contenidos, esperado):
    (tmp_path / "src").mkdir()
    for i, contenido in enumerate(contenidos):
        (tmp_path / "src" / f"m{i}.py").write_text(contenido, encoding="utf-8")
    malos = incumplimientos(tmp_path)
    assert (malos == []) if esperado is None else (len(malos) == 1 and esperado in malos[0])
