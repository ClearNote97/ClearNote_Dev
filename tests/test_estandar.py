"""El estándar es un grafo de archivos: se entra por INICIO.md y se abre solo lo necesario."""

import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1] / "docs" / "estandar"
INICIO = RAIZ / "INICIO.md"
README = RAIZ / "README.md"  # para personas: explica la carpeta, no es parte del recorrido
ARCHIVOS = sorted(set(RAIZ.rglob("*.md")) - {README})
MAXIMO = {"INICIO.md": 2500, "temas": 3000, "reglas": 2500}  # caracteres: 4 son un token, aprox.
PARTES = ("**Estado:** aprobada", "**Qué hacer:**", "**Por qué:**", "**Fuente:**", "comprueba:**")


def enlaces(archivo: Path) -> list[Path]:
    destinos = re.findall(r"\]\(([^)#]+)", archivo.read_text(encoding="utf-8"))
    return [(archivo.parent / d).resolve() for d in destinos if "://" not in d]


def test_ningun_enlace_roto_ni_que_salga_de_la_carpeta():
    for archivo in (*ARCHIVOS, README):
        for destino in enlaces(archivo):
            assert destino.is_file(), f"{archivo.name}: enlace roto a {destino}"
            assert destino.is_relative_to(RAIZ), f"{archivo.name} depende de algo externo"


def test_todo_se_alcanza_en_dos_saltos():
    alcanzados = nivel = {INICIO}
    for _ in range(2):
        nivel = {d for a in nivel for d in enlaces(a)}
        alcanzados = alcanzados | nivel
    assert set(ARCHIVOS) == alcanzados


@pytest.mark.parametrize("archivo", ARCHIVOS, ids=lambda a: a.name)
def test_cada_archivo_es_corto(archivo):
    clase = archivo.relative_to(RAIZ).parts[0]
    assert len(archivo.read_text(encoding="utf-8")) <= MAXIMO[clase]


def test_cada_enlace_dice_cuando_abrirlo():
    for archivo in (INICIO, *(RAIZ / "temas").glob("*.md")):
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            if "](" in linea:
                celdas = [c.strip() for c in linea.strip("|").split("|")]
                assert len(celdas) == 2, f"{archivo.name}: {linea}"
                assert all(celdas), f"{archivo.name}: {linea}"


def test_cada_regla_pertenece_a_un_solo_tema():
    citadas = [d for tema in (RAIZ / "temas").glob("*.md") for d in enlaces(tema)]
    assert sorted(citadas) == sorted(set(citadas))


def test_cada_regla_esta_completa():
    reglas = list((RAIZ / "reglas").glob("*.md"))
    assert reglas
    for regla in reglas:
        texto = regla.read_text(encoding="utf-8")
        assert texto.startswith(f"# {regla.stem} — ")
        assert not [p for p in PARTES if p not in texto], regla.name
