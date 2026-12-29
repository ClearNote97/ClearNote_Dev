# `estandar/` — Buenas prácticas, a la mano

Reglas concretas sacadas de libros técnicos, cada una con su fuente y su página. Los principios dicen hacia dónde; esto
dice cómo.

**Cómo se usa:** entra por [`INICIO.md`](./INICIO.md), que lleva al tema, y el tema a cada regla. Se abre solo lo necesario:
así el agente no gasta tokens en lo que no va a usar.

- **Quién manda:** el contrato (`README_AGENTS.md`) y, si el proyecto la tiene, la constitución. El estándar los detalla.
- **¿Una excepción?** Se anota como decisión en `docs/`, con el código de la regla (`CB-009`) y el porqué.
- **No se edita aquí:** es una copia idéntica en todas las plantillas ClearNote. Una regla nueva se propone y se aprueba
  aparte, y llega a todas por igual.

`tests/test_estandar.py` vigila que no haya enlaces rotos, reglas sueltas ni archivos demasiado largos.
