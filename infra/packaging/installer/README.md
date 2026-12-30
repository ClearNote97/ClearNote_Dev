# `infra/packaging/installer/` — Windows installer

Installer script (`<product>.iss` for Inno Setup), its images (`images/`) and the helper that sets the
version from `pyproject.toml`. Do not read the version of Inno Setup installed on the machine from the `.exe`
(it reports `0.0.0.0`): read it from the registry.
