# SQL: materialized tables and the job log (pending standard)

> _Applies only to SQL projects with materialized tables filled by scheduled jobs._

**Materialized tables** are not resolved at query time like views: a **scheduled job** fills them (e.g. a SQL Agent job) by running their load procedure (TRUNCATE + INSERT inside `TRY/TRANSACTION`). To operate and monitor those loads we adopt a **Data Engineering** standard:

- **Log in an administrative table (Bronze/Silver layer):** a table is kept where, for each job run, we write the **job configuration**, the **execution date**, the **start time** and the **end time**. A standard **for all projects**, to be implemented **when all migrations are finished**.
- **Each load procedure records its run:** one row at the **start** (status `RUNNING`) and another at the **end** (end time, affected rows, status `SUCCESS`/`FAILURE`), ideally in `TRY/CATCH` to capture failures too.
- **Why in the business DB and not in the scheduler's native history:** the Agent's native history (`msdb`) usually requires elevated roles (`SQLAgentReaderRole`/sysadmin) and **is restricted** for an analytics login (error 229 *EXECUTE denied*). A log in the business layer itself keeps it **readable by the analytics login**, without depending on the DBA.

> Formal definition and schema/name to be set in the project's documentation (`docs/`), linking to the doctrine on jobs and procedure names.
