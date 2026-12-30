# data/seeds — Seed data

Minimal, stable data to initialize the application (base catalogs, sample users).
It must be small and **versionable**. Do not put real customer data or PII here.

## Pattern: a credentials seed must CONVERGE to the secret file

If you add a seed that creates a user with a password (e.g. an initial admin), **do not make it
insert-only**. A seed that only "inserts if it does not exist" **ignores later changes**: if you rotate the
password in `secrets/…` after the first start, the login will keep failing because the hash
still belongs to the **first** password.

**Rule:** the **secret file is the source of truth** and the seed must **converge** to it:
- if the user does not exist → create it with the hash of the password in the file;
- if it exists but the password in the file no longer matches → **re-hash and update** (and align its role).

This way, a rotated secret takes effect without recreating the database, **as long as the seed runs again**: by default Postgres
runs this folder only the first time it creates the database. For a seed that must converge, turn on the seeds block
at the end of `init.sh`, which runs them on every start of the environment.
