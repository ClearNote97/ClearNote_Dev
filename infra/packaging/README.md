# `infra/packaging/` — distribute the product

Everything that turns the code into something **you deliver and install**: Python package, executable,
installer and release notes. The **outputs** go to `build/` and `dist/`, which are not versioned.

| Piece | What it is for | Usual tool |
|---|---|---|
| Python package (wheel / sdist) | Publish on PyPI or install with `pip`/`uv` | `uv build` (configuration in `pyproject.toml`) |
| `*.spec` + `launch_*.py` | Desktop executable (one file or one folder) | PyInstaller |
| `installer/` | Windows installer (shortcuts, uninstaller, version) | Inno Setup (`.iss`) |
| `RELEASE_NOTES.md` | What changes in each version, in the user's language | — |
| `package.sh` | A single command that builds all of the above | bash |

**Rules (from a real project with this structure):**

- **The version comes from a single place** (`pyproject.toml`), and the executable, the installer and the notes read it.
- **Check what you deliver, not what you built:** the executable is started and responds before it is
  published (`check_*.sh`), and the installer is tested by installing and uninstalling.
- **A check that depends on the environment** (version of a tool, banner of a compiler) is tested
  in a manual run **before** tagging a release.
- If the product is not distributed as a package or executable (for example, a web app), delete this folder.
