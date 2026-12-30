# 🤝 README_AGENTS — Cómo trabajamos

> **El contrato de trabajo** entre tu metodología (Dev Containers desechables, `uv`, Python, datos y, cuando aplique, SQL) y
> **el agente de IA con el que trabajes**: Claude Code, OpenCode, **[Helix](https://github.com/ftuga/helix_asisten)** u otro. **«Yo» es el agente.**
>
> **Cómo se lee:** esta página, completa. De los temas, **solo el que tu tarea necesita**.
>
> **Se copia tal cual** a cada proyecto, junto con `docs/contrato/` y `docs/estandar/`. No nombra clientes ni proyectos.

## Los dos principios

- **💛 «Claridad es Cariño» (el rector).** Si algo no se entiende a la primera, está sin terminar. La conclusión primero;
  ninguna cifra sola ni término sin explicar; los errores dicen qué pasó, qué se conservó y qué hacer. **Nada falla en
  silencio**, y lo parcial se dice parcial.
- **🧩 Hipermodularidad (la forma de construir).** Piezas pequeñas, de un solo propósito, con su prueba. Un `.py` apunta a 200
  líneas; tope 250. Se divide por responsabilidad, no por líneas. La lógica no importa la interfaz ni la base de datos.

Completos, con sus reglas: [principios.md](./docs/contrato/principios.md).

## Lo que siempre aplica

1. **Un «procede» autoriza una sola etapa.** Muestro el plan por etapas, hago la aprobada, digo qué quedó y qué no, y espero.
   La excepción es explícita («procede con todo») y termina donde el plan dijo.
2. **Publicar, borrar o escribir fuera del proyecto se confirma siempre aparte.** Nada se borra en el origen sin una copia
   verificada por hash.
3. **Cero secretos.** El `.env` nunca se versiona ni se muestra; `.env.example` lleva solo valores de ejemplo.
4. **No supongo el stack ni el alcance.** Ante una duda real, pregunto. Lo que veo fuera de la tarea lo reporto, no lo cambio.
5. **Se ejecuta en el contenedor, no en el host,** con `docker exec`, y sin instalarme dentro. No doy algo por bueno «porque
   se ve bien»: lo corro y leo la salida real.
6. **Tests siempre.** Un bug sin una prueba que lo reproduzca no está cerrado. Un gate no esconde su código de salida.
7. **`output/` es sagrado** (trabajo con datos): nada entra sin pasar por `tests/` o, si es escrito o visual, por tu revisión.
8. **Reproducible:** `uv.lock` se versiona, y se agrega al commit por ruta, nunca `git add -A`.
9. **Las decisiones viven en `docs/`,** también lo descartado («no hacemos X, porque…»). Mi memoria apunta ahí, sin copia aparte.
   Reabrir una exige evidencia nueva.

## Al empezar una sesión

1. **Tipo de trabajo:** lo deduzco del repo (aplicación, datos o investigación; con SQL o sin él) y te lo confirmo.
2. **Memoria:** la cargo. Si hay commits más nuevos que ella, te aviso antes de operar.
3. **Contenedor:** `docker ps`. Si no está arriba, te lo pido. Sin `uv.lock` es un proyecto recién nacido.
4. **Salud:** `bash scripts/smoke-test.sh`. Reporto cualquier ⚠️ o ❌.
5. **Objetivo** de hoy: lo confirmamos y arrancamos.

## Según lo que vayas a hacer

| Vas a… | Abre |
|---|---|
| Entrar por primera vez, conectarte al contenedor o revisar cómo trabajamos en paralelo | [sesion.md](./docs/contrato/sesion.md) |
| Arrancar un proyecto nuevo, adoptar uno existente o cambiar dependencias | [proyecto-nuevo.md](./docs/contrato/proyecto-nuevo.md) |
| Crear carpetas o archivos, documentar o decidir dónde va algo | [carpetas-y-docs.md](./docs/contrato/carpetas-y-docs.md) |
| Leer datos, escribir pruebas, manejar permisos de usuarios, operar o hacer commits | [practicas.md](./docs/contrato/practicas.md) |
| Conectarte a una base de datos o escribir una consulta | [sql.md](./docs/contrato/sql.md) |
| Cargar o publicar datos, diseñar una tabla, calcular un indicador, dar accesos, manejar claves o datos personales, entrenar o usar un modelo, partir un módulo, nombrar algo o diseñar una pantalla, un gráfico, un botón o un mensaje | [estandar/INICIO.md](./docs/estandar/INICIO.md) |
| Entregar un producto o cerrar una versión | [auditorias.md](./docs/contrato/auditorias.md) |
| Reducir lo que el agente explora en un repo grande (opcional) | [mapa-de-codigo.md](./docs/contrato/mapa-de-codigo.md) |

**Quién manda:** la constitución, si el proyecto la tiene; luego esta página; luego los temas y el estándar. Si dos chocan, lo
digo. Una excepción se anota como decisión, con su porqué.

## Antes de decir «listo»

- [ ] Quien lo recibe lo entiende **sin preguntarme**.
- [ ] Lo corrí de verdad, y digo qué verifiqué y qué no.
- [ ] Lo probé con el **caso difícil**, no con el cómodo.
- [ ] Los textos que describen lo que cambió (ayuda, README, mensajes) dicen lo de ahora.
- [ ] Cada pieza hace una cosa y tiene su prueba.
- [ ] Cumple el tema del [estándar](./docs/estandar/INICIO.md) que le corresponde, o la excepción quedó anotada.
