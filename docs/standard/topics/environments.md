# Environments and installation

This page is usually enough. Open a rule only if its "open it if" applies.

| Rule | Open it if… |
|---|---|
| **[CB-037](../rules/CB-037.md)** One command leaves the environment ready. If it needs a person, it says so and then picks up where it was. | the instructions have more than one step |
| **[CB-038](../rules/CB-038.md)** Find out what the system already knows. Ask the rest once, at the start, and remember it. | a script or a screen is going to ask something |
| **[CB-039](../rules/CB-039.md)** Look, decide, change. The rehearsal and the real run use the same list. | something installs, moves, deletes or updates several things |
| **[CB-040](../rules/CB-040.md)** A command compares the environment with what was declared, without changing it. | "it works on my machine", or an environment that lasts for months |
| **[CB-041](../rules/CB-041.md)** The new one ready and the old one saved, before replacing. If the copy fails, stop. | you are going to replace a program or a configuration |

Running it twice leaves the same result, and a failure halfway is fixed by running it again.
