# visuals/templates — Render / document templates

**Template** files that the code fills with data to produce an artifact:
LaTeX (`.tex`, `.cls`), Jinja2 (→ LaTeX / HTML / Markdown), report templates, email templates, etc.

**What goes here:** the template files themselves, organized by purpose (one subfolder per
template family if they grow). The render code (in `src/…`) finds them and fills them in.

**Images and static files that the template references:**
- **Shared** institutional images (logos, banners) → `../images/`.
- Fonts / static files that are not images → `../assets/`.
- Static files **tied** to one specific template (a `.cls`, its own background) → next to the
  template, in its subfolder here.

**State 0:** the folder **travels** with the template; its **content depends on the project** (agnostic —
it brings no institutional material). Fill it when your project generates documents.

> Example (a project that generates résumés): `templates/cv/altacv.cls` + `templates/cv/cv.tex.jinja`; the render code in
> `src/…` loads the template from here, fills it with the data and compiles it to PDF.
