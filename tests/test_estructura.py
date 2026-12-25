"""Hipermodularidad: un archivo, un propósito, y que se lea de una sentada.

La regla y su porqué están en README_AGENTS.md ("Los dos principios"). Si esta prueba falla, la
salida es dividir por responsabilidad; no subir el número ni partir el archivo en dos mitades.

¿Adoptas la plantilla en un proyecto con archivos largos? Anótalos en HEREDADOS con su tamaño de
hoy. Desde ahí solo pueden encogerse: si crecen falla, y si bajan se actualiza el número.
"""

import ast
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
CARPETAS = ("src", "tests")
ENTRADAS = "src/frontend/**/app.py"  # puntos de entrada: solo arrancan
META, TOPE, TOLERANCIA = 200, 250, 0.10  # líneas por archivo; proporción que puede pasar de META
TOPE_CLASE, TOPE_ENTRADA = 150, 40
HEREDADOS: dict[str, int] = {}  # {"src/viejo.py": 612, "src/viejo.py::Clase": 300}


def medir(raiz: Path) -> list[tuple[str, int, int, int]]:
    """(nombre, líneas, meta, tope) de cada archivo y clase. Las migraciones (versions/) no cuentan."""
    medidas = []
    entradas = set(raiz.glob(ENTRADAS))
    for ruta in (p for carpeta in CARPETAS for p in (raiz / carpeta).rglob("*.py")):
        if "versions" in ruta.parts:
            continue
        nombre, texto = ruta.relative_to(raiz).as_posix(), ruta.read_text(encoding="utf-8")
        limites = (TOPE_ENTRADA, TOPE_ENTRADA) if ruta in entradas else (META, TOPE)
        medidas.append((nombre, len(texto.splitlines()), *limites))
        for nodo in ast.walk(ast.parse(texto)):
            if isinstance(nodo, ast.ClassDef):
                lineas = nodo.end_lineno - nodo.lineno + 1
                medidas.append((f"{nombre}::{nodo.name}", lineas, TOPE_CLASE, TOPE_CLASE))
    return medidas


def incumplimientos(raiz: Path, heredados: dict[str, int]) -> list[str]:
    medidas = medir(raiz)
    malos, largos = [], []
    for nombre, lineas, meta, tope in medidas:
        if nombre in heredados:
            antes = heredados[nombre]
            if lineas > antes:
                malos.append(f"{nombre}: creció de {antes} a {lineas} líneas; solo puede encogerse")
            elif lineas <= meta:
                malos.append(f"{nombre}: ya cumple ({lineas} líneas); quítalo de HEREDADOS")
            elif lineas < antes:
                malos.append(f"{nombre}: bajó a {lineas} líneas; actualiza su número en HEREDADOS")
        elif lineas > tope:
            malos.append(f"{nombre}: {lineas} líneas (tope {tope})")
        elif lineas > meta:
            largos.append(f"{nombre}: {lineas} líneas")
    nombres = {nombre for nombre, *_ in medidas}
    malos += [f"{n}: ya no existe; quítalo de HEREDADOS" for n in heredados if n not in nombres]
    archivos = sum("::" not in nombre for nombre in nombres)
    if len(largos) > max(1, TOLERANCIA * archivos):
        malos.append(f"Demasiados archivos por encima de {META} líneas: {largos}")
    return malos


def test_el_proyecto_es_hipermodular():
    assert incumplimientos(RAIZ, HEREDADOS) == []


def proyecto(raiz: Path, archivos: dict[str, int | str]) -> Path:
    for nombre, contenido in archivos.items():
        ruta = raiz / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        texto = "x = 1\n" * contenido if isinstance(contenido, int) else contenido
        ruta.write_text(texto, encoding="utf-8")
    return raiz


@pytest.mark.parametrize(
    ("archivos", "heredados", "esperado"),
    [
        ({}, {}, None),
        ({"src/a.py": TOPE}, {}, None),
        ({"src/a.py": TOPE + 1}, {}, "tope 250"),
        ({"src/a.py": META + 1, "src/b.py": META + 1}, {}, "Demasiados archivos"),
        ({"src/a.py": "class A:\n" + "    x = 1\n" * TOPE_CLASE}, {}, "::A: 151 líneas"),
        ({"src/frontend/app/app.py": TOPE_ENTRADA}, {}, None),
        ({"src/frontend/app/app.py": TOPE_ENTRADA + 1}, {}, "tope 40"),
        ({"src/a.py": 600}, {"src/a.py": 600}, None),
        ({"src/a.py": 601}, {"src/a.py": 600}, "creció"),
        ({"src/a.py": 599}, {"src/a.py": 600}, "actualiza su número"),
        ({"src/a.py": META}, {"src/a.py": 600}, "ya cumple"),
        ({}, {"src/a.py": 600}, "ya no existe"),
    ],
)
def test_la_regla_detecta_lo_que_debe(tmp_path, archivos, heredados, esperado):
    malos = incumplimientos(proyecto(tmp_path, archivos), heredados)
    assert (malos == []) if esperado is None else (len(malos) == 1 and esperado in malos[0])
