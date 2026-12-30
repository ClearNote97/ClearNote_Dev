# docs/ — Cómo y por qué es así (descriptivo)

Documenta la **realidad construida**. Si los `docs/` no coinciden con el código, **los docs están mal**
(al revés que `spec/`). README como documento vivo.

**La excepción:** `contrato/`, `estandar/` y `agentes/` dan reglas, no describen. Los dos primeros son copias idénticas en
todas las plantillas; el tercero es propio de cada una.

| Carpeta | Contiene |
|---|---|
| `architecture/` | Diseño del sistema y **gobernanza de datos** (roles, RLS, audit, multi-tenancy). |
| `data-dictionary/` | Diccionario de datos: qué significa cada tabla/columna, por schema, y cómo se define cada **indicador**. |
| `decisions/` | ADRs (Architecture Decision Records): decisiones no triviales y su porqué. |
| `business/` | Contexto de negocio: reglas, glosario del dominio, stakeholders. |
| `contrato/` | Cómo trabajamos, por temas. El inicio es [`README_AGENTS.md`](../README_AGENTS.md). |
| `estandar/` | Buenas prácticas con su fuente. Se entra por [`INICIO.md`](./estandar/INICIO.md). |
| `agentes/` | Los agentes de IA que usa el proyecto y las juntas de auditoría. Ver su [`README.md`](./agentes/README.md). |
| `audit/` | Notas de auditoría/cumplimiento, evidencias e informes de las **juntas de auditoría**. |
