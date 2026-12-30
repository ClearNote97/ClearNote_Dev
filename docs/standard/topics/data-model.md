# Data model and metrics

This page is usually enough. Open a rule only if its "open it if" applies.

| Rule | Open it if… |
|---|---|
| **[CB-018](../rules/CB-018.md)** Say in one sentence what each row is before choosing columns. Keep the detail and do not mix levels in one table. | you are designing a table, or a sum gives more than expected |
| **[CB-019](../rules/CB-019.md)** If a value changes because it was wrong, correct it; if the change was real and the past matters, keep the previous version with dates. | a value can change over time |
| **[CB-020](../rules/CB-020.md)** Each metric is defined only once, with its formula, what it includes and its unit. | you are going to create a metric, or two reports do not match |
| **[CB-021](../rules/CB-021.md)** Do not add or average percentages: store their two parts and divide the totals. Balances are not added across months. | you are calculating a percentage, an average or a balance |
