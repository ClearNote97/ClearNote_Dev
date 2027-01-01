# src/modules — Business areas (optional)

For software that brings **two or more business areas that change separately** into one application. If yours has a single
area, leave this folder as it is: the usual `src/` is enough, and nothing else changes.

Each module is a small copy of `src/`, with the same names:

```
src/modules/<module>/
├── README.md     what it is for, what it publishes and which tables it owns
├── __init__.py   what the other modules can use
├── backend/      schemas · services · use_cases   (api, only if the module exposes HTTP)
└── frontend/     views · components · state       (services, if its screens use the backend; visuals, if it has its own)
```

## Rules

1. **Same names.** The skeleton is in English and no module invents other folders. The module is named after the business
   area, in `snake_case`.
2. **Only the folders it uses.** A folder with nothing but a `README.md` or an `__init__.py` counts as empty. That is why
   there is one README per module, not one per subfolder.
3. **One database.** The tables, repositories and migrations stay in [`src/database/`](../database/README.md).
4. **A module uses from another only what its `__init__.py` publishes,** and never in a circle. It publishes backend
   (`schemas`, `services`, `use_cases`), not screens or routes: whoever imports it must not load the interface.
5. **The same layer order** as in [`src/`](../README.md). The screens reach the backend, their own or another module's,
   only through their `frontend/services/`, with or without an API in between.

`tests/test_modules.py` checks the first three; `tests/test_layers.py`, the last two. Their tests go in
`tests/modules/<module>/`, with the module in the file name (`test_orders_prices.py`): as the
test folders are set up, pytest does not accept two files with the same name.

## What stays outside

| Folder | With modules, it holds |
|---|---|
| `src/frontend/` | What assembles the application (startup, routes, menu) and the components that several modules share. |
| `src/backend/` | What belongs to the whole software: sign-in, permissions, email. |
| `src/database/`, `src/analytics/`, `src/utils/` | The same as always. |

Only two places know the modules: `src/frontend/app/` takes their `views`, and `src/backend/api/` takes their routes and what
they publish. The menu (`layout/`) does not import modules: it receives its entries from `app/`.

## Example (made up)

A bookshop with two areas: `orders` and `inventory`. An order needs to know whether there are copies left.

```
src/modules/
├── inventory/
│   ├── README.md
│   ├── __init__.py                    what you see below
│   └── backend/use_cases/reserve_copies.py
└── orders/
    ├── README.md
    ├── __init__.py                    (empty: nobody uses it yet)
    ├── backend/use_cases/place_order.py    from src.modules.inventory import reserve_copies
    └── frontend/
        ├── views/new_order.py              from ..services.orders import send_order
        └── services/orders.py              from ...backend.use_cases.place_order import place_order
```

`inventory/__init__.py` publishes one thing, and says so in `__all__` (without it, `ruff` takes the import for a leftover):

```python
from .backend.use_cases.reserve_copies import reserve_copies

__all__ = ["reserve_copies"]
```

- `orders` cannot import `src.modules.inventory.backend…`: how the copies are reserved can change without telling it.
- `inventory` cannot import `orders`: that would be a circle. If both need the same thing, it goes in `src/backend/` or in a
  third module.
- `inventory` has no `frontend/` because it has no screens.

## What the tests do not see

**Two modules that write to the same table are tied together,** even if neither imports the other. Each table has one owner
module, written in its README; the others ask that module for the data.
