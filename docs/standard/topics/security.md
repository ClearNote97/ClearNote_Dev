# Security and personal data

This page is usually enough. Open a rule only if its "open it if" applies.

| Rule | Open it if… |
|---|---|
| **[CB-022](../rules/CB-022.md)** Each person and each program gets only the access it needs, for as long as it is needed. An analysis connects with a read-only account. | you are going to create an account, a role or a permission, or someone leaves the team |
| **[CB-023](../rules/CB-023.md)** A secret seen where it should not be is changed immediately; deleting it is not enough. | a secret reached git, a log, a chat or a screenshot |
| **[CB-024](../rules/CB-024.md)** Personal data comes in only if someone says what for, the minimum is shown, and it is deleted when no longer needed. | a table or a file contains data about people |
| **[CB-025](../rules/CB-025.md)** Tests use made-up data, never data from real people. | a case only appears with real data, or you need to copy production |
| **[CB-026](../rules/CB-026.md)** A backup counts once it has been restored somewhere else. | you are going to define, review or recover a backup |
| **[CB-027](../rules/CB-027.md)** Check the libraries against known vulnerabilities on every change and at regular intervals; update with the tests running. | you add or update a library, or a security vulnerability appears |
| **[CB-028](../rules/CB-028.md)** Log who did what and when, without secrets or unnecessary personal data. | you are going to write a log, an error message or an audit trail |
