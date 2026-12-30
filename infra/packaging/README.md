# `infra/packaging/` — distribuir el producto

Todo lo que convierte el código en algo **que se entrega e instala**: paquete de Python, ejecutable,
instalador y notas de versión. Las **salidas** van a `build/` y `dist/`, que no se versionan.

| Pieza | Para qué | Herramienta habitual |
|---|---|---|
| Paquete de Python (wheel / sdist) | Publicar en PyPI o instalar con `pip`/`uv` | `uv build` (configuración en `pyproject.toml`) |
| `*.spec` + `launch_*.py` | Ejecutable de escritorio (un archivo o una carpeta) | PyInstaller |
| `installer/` | Instalador de Windows (accesos, desinstalador, versión) | Inno Setup (`.iss`) |
| `RELEASE_NOTES.md` | Qué cambia en cada versión, en lenguaje del usuario | — |
| `package.sh` | Un solo comando que arma todo lo anterior | bash |

**Reglas (de un proyecto real con esta estructura):**

- **La versión sale de un solo lugar** (`pyproject.toml`) y la leen el ejecutable, el instalador y las notas.
- **Se verifica lo que se entrega, no lo que se construyó:** el ejecutable se arranca y responde antes de
  publicarlo (`check_*.sh`), y el instalador se prueba instalando y desinstalando.
- **Una comprobación que depende del entorno** (versión de una herramienta, banner de un compilador) se prueba
  en una corrida manual **antes** de etiquetar un release.
- Si el producto no se distribuye como paquete o ejecutable (por ejemplo, una app web), esta carpeta se borra.
