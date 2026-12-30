# Data flows

This page is usually enough. Open a rule only if its "open it if" applies.

| Rule | Open it if… |
|---|---|
| **[CB-014](../rules/CB-014.md)** Running the same load twice leaves the same result: replace the period, or recognize by its key what already came in. | a load writes over something that already has data |
| **[CB-015](../rules/CB-015.md)** If a validation fails, stop the load. Set rows aside or flag them only if someone decided so; count them and save the reason. | bad rows arrive and you must decide whether to continue |
| **[CB-016](../rules/CB-016.md)** Save when it happened and when it arrived; group by when it happened. Decide beforehand what to do with what arrives late. | there is late data, or months already closed |
| **[CB-017](../rules/CB-017.md)** Every deliverable states its input, cutoff date, run time and code version. | you are going to publish a result, or someone asks where a figure comes from |
