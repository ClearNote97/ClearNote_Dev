# src/backend/api — Endpoints (input layer)

HTTP routes. Thin: they validate input, call `use_cases/`/`services/` and serialize the output.
Business logic does **not** live here. Register every new router in the main router.
