# `infra/packaging/installer/` — instalador de Windows

Script del instalador (`<producto>.iss` para Inno Setup), sus imágenes (`images/`) y la ayuda para fijar la
versión desde `pyproject.toml`. La versión de Inno Setup instalada en la máquina no se lee del `.exe`
(reporta `0.0.0.0`): se lee del registro.
