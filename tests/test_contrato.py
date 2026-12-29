"""El contrato se lee por partes: README_AGENTS.md es el inicio y cada tema se abre solo si hace falta."""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
INICIO = REPO / "README_AGENTS.md"
RAIZ = REPO / "docs" / "contrato"
README = RAIZ / "README.md"  # para personas: explica la carpeta, no es parte del recorrido
TEMAS = sorted(set(RAIZ.rglob("*.md")) - {README})
MAXIMO_INICIO, MAXIMO_TEMA = 7000, 7000  # caracteres: 4 son un token, aprox.
SIEMPRE = ("procede", "borrar", "secretos", "docker exec", "Tests siempre", "output/", "No supongo")


def enlaces(archivo: Path) -> list[Path]:
    destinos = re.findall(r"\]\(([^)#]+)", archivo.read_text(encoding="utf-8"))
    return [(archivo.parent / d).resolve() for d in destinos if "://" not in d]


@pytest.mark.parametrize("archivo", [INICIO, README, *TEMAS], ids=lambda a: a.name)
def test_ningun_enlace_roto(archivo):
    assert not [d for d in enlaces(archivo) if not d.exists()]


def test_todo_tema_se_alcanza_en_dos_saltos_por_su_tabla():
    primero = {d for d in enlaces(INICIO) if d.is_relative_to(RAIZ)}
    segundo = {d for tema in primero for d in enlaces(tema) if d.is_relative_to(RAIZ)}
    assert set(TEMAS) <= primero | segundo
    assert {t for t in TEMAS if t.parent == RAIZ} <= primero, "falta una fila en el inicio"


def test_el_inicio_y_los_temas_son_cortos():
    assert len(INICIO.read_text(encoding="utf-8")) <= MAXIMO_INICIO
    assert not [t.name for t in TEMAS if len(t.read_text(encoding="utf-8")) > MAXIMO_TEMA]


def test_lo_que_siempre_aplica_no_se_esconde_tras_un_enlace():
    texto = INICIO.read_text(encoding="utf-8")
    seccion = texto.split("## Lo que siempre aplica")[1].split("\n## ")[0]
    assert not [clave for clave in SIEMPRE if clave not in seccion]


def test_nadie_cita_el_contrato_por_numero():
    """Los temas tienen nombre: un «§7» apuntaría a una sección que ya no existe."""
    assert not [a.name for a in (INICIO, *TEMAS) if re.search(r"§\s?\d", a.read_text("utf-8"))]
