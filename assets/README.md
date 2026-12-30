# `assets/` — all the project's visuals

Images, logos, icons, fonts and diagrams used by **the deliverables and the documentation**
(README, reports, presentations, notebooks). A single place so they are not scattered around the repo.

| Folder | What goes there |
|---|---|
| `brand/` | Logo(s) in their variants (light, dark, icon) and the color palette of the project's or client's brand |
| `images/` | Photos, screenshots and covers that get reused |
| `icons/` | Standalone icons (SVG preferred) |
| `fonts/` | Fonts the project embeds (with their license next to them) |
| `diagrams/` | Project diagrams: workflow, architecture (SVG preferred: sharp on GitHub and VS Code) |

> **Don't confuse these with the app's static files.** What the interface serves at
> runtime (CSS, UI images) lives with the frontend, in `src/frontend/`. Here goes the
> **project's** visuals: documentation, brand, presentations, installer.

**Rules:**

- **SVG before PNG** when possible: it is light, scales without losing sharpness and can be edited.
- **Lowercase, hyphenated names** (`logo-light.svg`, `workflow.svg`), no spaces.
- **Licenses:** a third-party font or image goes with its license or source next to it (`fonts/LICENSES.md`).
- **Client material:** if it is confidential and the repo is public, it goes in `.gitignore` (like `.env`), not here.
- What the analysis **generates** (result charts) does not go here: it follows the `sandbox/ → output/` flow.
