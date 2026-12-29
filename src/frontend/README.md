# src/frontend — Interfaz de usuario

La UI. Framework definido en la constitución (`spec/constitution/03_stack`).

| Carpeta | Rol |
|---|---|
| `app/` | Entrada/arranque y ruteo de la app. |
| `views/` | Pantallas/páginas completas. |
| `components/` | Componentes reutilizables. |
| `layout/` | Estructura visual compartida (headers, shells, grids). |
| `state/` | Estado de la aplicación (stores). |
| `services/` | Cliente de la API y utilidades de datos del front. |
| `visuals/` | Recursos estáticos: assets, iconos, imágenes, temas. |

## Orden de las capas

`app/` → `views/` → `components/` y `layout/` → `state/` → `services/` y `visuals/`. Cada una importa solo su nivel o los
de abajo. Al backend se llega únicamente por `services/`, y a la base de datos nunca. Lo vigila `tests/test_capas.py`.

## Reglas de interfaz

Son «Claridad es Cariño» llevada a la pantalla. Cada una se comprueba, no se supone. **Antes de diseñar**, lee el tema del
estándar que te sirva: [pantallas y tableros](../../docs/estandar/temas/pantallas.md) (jerarquía, color, gráficos) o
[acciones y mensajes](../../docs/estandar/temas/acciones.md) (botones, «Deshacer», esperas). Aquí va lo que esos no cubren:

- **Tamaño mínimo e idioma más largo, desde el inicio.** Se fija la pantalla más pequeña que se soporta y se prueba ahí,
  con los textos más largos: nada se corta y la acción principal se ve.
- **Contraste medido.** Texto y fondo cumplen WCAG AA (4,5:1; 3:1 en texto grande), calculado en una prueba y en cada tema.
- **Lo deshabilitado se ve deshabilitado**, y cerca dice qué falta para habilitarlo.
- **Los textos viven en un solo lugar** (un catálogo), no repartidos en las vistas. Las pruebas los leen de ahí, sin copiarlos.
- **Se miran las capturas** de cada pantalla antes de entregar: hay errores que ninguna prueba ve.
