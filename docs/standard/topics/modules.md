# Modules and boundaries

This page is usually enough. Open a rule only if its "open it if" applies.

| Rule | Open it if… |
|---|---|
| **[CB-001](../rules/CB-001.md)** A module hides more than it asks you to know. If using it is as hard as doing the work by hand, do not create it. | you doubt whether a piece deserves to exist separately |
| **[CB-002](../rules/CB-002.md)** Split only if the whole ends up simpler. Parts that always change together stay together. | a file goes over 200 lines, or you are about to split it |
| **[CB-003](../rules/CB-003.md)** Start with folders inside one application. Separate a service, database or repository only with a written reason. | someone proposes moving something out on its own |
| **[CB-005](../rules/CB-005.md)** First say whether the business rule is simple or complicated. Simple: a direct procedure and a few end-to-end tests. Complicated: an isolated core and many fast tests. | you are going to decide how many layers or which tests something needs |
