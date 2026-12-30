# Dictionary — `gold` schema (OLAP / analytics products)

Tables and views for final consumption (dashboards, models, exports). Same template per table as `app/`,
plus the **lineage**: which sources it derives from and with which job (`admin.job_run` / `job_step`).
