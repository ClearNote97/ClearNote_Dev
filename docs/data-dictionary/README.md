# docs/data-dictionary — Data dictionary (master index)

What each **table and column** means, organized **by schema** (it mirrors the medallion architecture +
governance). This file is the **index**; the detail lives in each subfolder.

| Schema | Folder | Role |
|---|---|---|
| `app` | [`app/`](./app/) | The application's transactional data (OLTP). |
| `gold` | [`gold/`](./gold/) | Analytics products ready for consumption (OLAP). |
| `admin` | — | Governance (audit_log, governance_registry, pii_columns). See `docs/architecture/`. |

> _bronze/silver_ are documented here once they are activated (today commented out in `admin/02_create_schemas.sql`).
> Convention per table: **name · purpose · what each row is · bitemporal? · PII? · tenant-scoped? · columns**.

- **What each row is**, in one sentence: "one product within an invoice" ([CB-018](../standard/rules/CB-018.md)).
- **Whatever changes over time** says, in its column, "corrected" or "kept" ([CB-019](../standard/rules/CB-019.md)).
- **Each item of personal data** says what it is used for and when it is deleted ([CB-024](../standard/rules/CB-024.md)).

## Metrics (KPIs)

They go in `metrics.md`, when the first one appears. **Each one is defined only once**, and screens and reports take it from
there ([CB-020](../standard/rules/CB-020.md)).

| Metric (KPI) | Formula | What it includes and excludes | Unit | Calculated in |
|---|---|---|---|---|
| _Margin_ | _total profit ÷ total sales_ | _Without returns or taxes_ | _%_ | _`gold.sales_by_month`_ |
