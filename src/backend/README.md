# src/backend — Application logic

The server: it exposes the API and orchestrates the business logic.

| Folder | Role |
|---|---|
| `api/` | Routes/endpoints (HTTP input layer). |
| `schemas/` | Request/response schemas (validation and serialization). |
| `services/` | Reusable domain services. |
| `use_cases/` | Use cases: they orchestrate services to fulfil one specific intention. |
