# src/frontend — User interface

The UI. The framework is defined in the constitution (`spec/constitution/03_stack`).

| Folder | Role |
|---|---|
| `app/` | App entry/startup and routing. |
| `views/` | Complete screens/pages. |
| `components/` | Reusable components. |
| `layout/` | Shared visual structure (headers, shells, grids). |
| `state/` | Application state (stores). |
| `services/` | API client and data utilities for the frontend. |
| `visuals/` | Static resources: assets, icons, images, themes. |

## Layer order

`app/` → `views/` → `components/` and `layout/` → `state/` → `services/` and `visuals/`. Each one imports only from its own
level or the ones below. The backend is reached only through `services/`, and the database never. `tests/test_layers.py`
checks this.

## Interface rules

They are "Claridad es Cariño" (*Clarity is Care*) applied to the screen. Each one is checked, not assumed. **Before you
design**, read the standard topic you need: [screens and dashboards](../../docs/standard/topics/screens.md) (hierarchy, color,
charts) or [actions and messages](../../docs/standard/topics/actions.md) (buttons, "Undo", waits). Here is what those do not
cover:

- **Minimum size and longest language, from the start.** Set the smallest screen you support and test there, with the
  longest texts: nothing is cut off and the main action is visible.
- **Measured contrast.** Text and background meet WCAG AA (4.5:1; 3:1 for large text), calculated in a test and in every theme.
- **What is disabled looks disabled**, and a text nearby says what is missing to enable it.
- **Texts live in one place** (a catalog), not spread across the views. Tests read them from there, without copying them.
- **Look at the screenshots** of every screen before you deliver: there are errors that no test sees.
