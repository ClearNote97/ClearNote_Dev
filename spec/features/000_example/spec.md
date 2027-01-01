# Feature 000 — Example (template)

> Copy this folder as `NNN_short-name` for a new feature. Delete this notice when you do.

## Goal
_One sentence: which user problem this feature solves._

## Scope
- **Includes:** …
- **Does not include:** …

## Acceptance criteria (what MUST be true)
- [ ] Given _<context>_, when _<action>_, then _<observable result>_.
- [ ] **"Claridad es Cariño" (*Clarity is Care*):** _<who>_, without help or prior explanation, _<achieves or understands what>_.
- [ ] …

## Honesty
_What damages trust the most is not an error: it is a result accepted as good when it is not._

- **What the person cannot check on their own:** _e.g. that no row was missing._
- **How the product proves it to them, or how it tells them it cannot:** _e.g. "1,204 of 1,210 were loaded; these 6 were not"._

## What can go wrong
_Only what is likely or serious. Each row has a test that provokes it._

| If this happens… | the person sees and keeps… | Test |
|---|---|---|
| _e.g. the server does not answer_ | _a notice after 10 seconds; what was typed is still there_ | _`test_…`_ |

- **Not covered, and why:** …

## Actors and data
- **Actors/roles:** …
- **Data touched:** _new table? what is each row? bitemporal? PII, for what and until when? tenant-scoped (RLS)?_

## Risks / open questions
- …
