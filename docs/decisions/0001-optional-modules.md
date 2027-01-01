# ADR-0001: Optional business modules in `src/modules/`

- **Status:** accepted (2027-01-01). It comes with the template.
- **Context:** `src/` separates by layer. When one software brings several business areas together, each layer mixes them all:
  changing one area means touching folders it shares with the others, and nothing says where it ends.
- **Decision:** an optional `src/modules/<module>/` folder, where each area repeats the skeleton of `src/` with the same names.
  One single database, outside. One module uses from another only what it publishes in its `__init__.py`. The tests watch it.
- **Why:** moving code between folders is cheap, and the boundary is tested before paying for a separate service
  ([CB-003](../standard/rules/CB-003.md)). Repeating the names means there is nothing new to learn.
- **What we don't do:**
  - **Modules always,** even with a single area: more folders without the whole becoming simpler
    ([CB-002](../standard/rules/CB-002.md)).
  - **Free names in each module:** every area would have to be learned from scratch, and the tests could not watch the layers.
  - **One database or one service per module:** it makes reports and changes that touch two areas harder. It is reopened with a
    written reason.
  - **Publishing screens in `__init__.py`:** the backend of another module would load the interface when importing it.
  - **Letting the screens call the backend directly when there is no API:** the day there is one, every screen would change.
    With `frontend/services/`, only that folder does.
- **Consequences:** each area is read and changed on its own, and a project without modules notices no difference. The cost is
  more folders and an `__init__.py` to look after. The tests only see imports: two modules can still be tied together through
  the same table, so each table has one owner module, written in its README.
