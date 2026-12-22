# Requirements — inc11D (batch 2026-12-22-batch-01)

Project Info extraction and offline size-capped inline raster image embedding in
`report_html.py` (`2 MiB`/image, `10 MiB`/report, magic-byte validation, zero local path
leaks), filterable `<section id="s-project-info">` with *"Download this view"* parity in
`report_workspace.py` (`H`), and compact **Project brief** cards on project slides in
`report_deck.py` (`x`) for Batch 11 (`US-6104`, `I-11-5`).

Base commit: `main` `1bf4ae8` (stacked on `inc11A` `f67260d`, `inc11B` `ba50fc6`, and
`inc11C` `a766cd8`). Examples: `inc11D/examples/examples.json` (computed by
`inc11D/examples/compute_examples.py` directly from the live codebase).

## User stories

- **US-6104** — Project Info in `H` Workspace Report and `x` Board Deck (offline): as the
  owner, `H` workspace reports render a filterable Project Info section (honoured by project
  filters and *"Download this view"*) and `x` board decks render a Project Brief at the top
  of each project slide, with ink highlights, `@mentions`, clickable links, and size-capped
  inline data-URI images that keep both exports 100% offline and free of local path leaks.

## Canon rows amended

| Canon id | How inc11D amends it |
|---|---|
| `LLR-3101.1` | `report_html.extract` adds `"info"` (`dict \| None`) to each project record in `d["projects"]` (`None` when `not models.project_has_info(p)` or Inbox; `{"notes_html", "notes_text", "urls", "images"}` when non-empty). |
| `LLR-3102.1` | When any project in `DATA.projects` has non-null `info`, `report_workspace` prepends `'project-info'` to `SECTIONS` (`<section id="s-project-info">` before `#s-postmortem` and `#s-gantt`) and filters its cards by `view.p` and `view.sec`. Reports with zero Project Info keep `SECTIONS` and visible layout unchanged. |
| `LLR-3103.1` | In `report_workspace` *"Download this view"* (`reduce`), kept projects retain `p.info` only when `view.sec.has('project-info')` is true and `view.p.has(p.key)`; turning off `'project-info'` strips `info: null` on every exported project, and unchecked projects are omitted. |
| `LLR-3105.1` | `report_deck` renders a compact Project Brief (`<div class="pi-deck">`) at the top of each project slide whose `p["info"]` is non-null, leaving slides without Project Info unchanged. |

## High-level requirements

- **HLR-6130 — Event (US-6104).** When `report_html.extract(...)` extracts projects across
  loaded boards, it shall attach `"info"` to every project dict in `d["projects"]` (`None`
  for Inbox and for projects where `models.project_has_info(p)` is `False`; otherwise
  `{"notes_html", "notes_text", "urls", "images"}`), remain strictly read-only, produce
  lossless deterministic JSON, render `notes_html` through `report_html.notes_html(p.notes,
  people)`, and keep only `views.valid_url`-approved `http(s)` URLs.
  - Threshold: exact keys `{"notes_html", "notes_text", "urls", "images"}` when populated,
    `None` when empty or Inbox; zero `Board.save` calls; `javascript:` and `file://` URLs
    excluded.
  - *NC:* omit `"info"` key on empty projects, mutate/save any board, emit unescaped HTML in
    `notes_html`, or allow `javascript:` URLs: RED. (AT-6130)
- **HLR-6131 — Event (US-6104).** When extracting `project.images` for HTML reports, the
  system shall embed valid local raster images (`.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`,
  `.bmp`) inline as `data:image/<mime>;base64,...` subject to `INFO_IMG_MAX_BYTES = 2 MiB`
  per image (checked via `os.stat` before reading) and `INFO_IMG_TOTAL_MAX_BYTES = 10 MiB`
  cumulative raw bytes per report, verify magic header bytes (rejecting `.svg` and spoofed
  HTML/script files), reject UNC/`file://` paths, never fetch remote `http(s)` URLs over the
  network, emit only `Path(ref).name` basenames (never parent directory paths), and record a
  plain fallback `"note"` whenever an image is not embedded.
  - Threshold: matches `examples.json["image_caps"]` and `examples.json["image_security"]`;
    oversized, over-budget, missing, remote, UNC, and spoofed-header refs yield
    `"data_uri": None` with exact safe `"note"`; parent directory path never appears in JSON.
  - *NC:* embed an image > 2 MiB, exceed 10 MiB total across images, embed `.svg` or an HTML
    file renamed `.png`, fetch a remote URL, or leak a local directory path: RED. (AT-6131)
- **HLR-6132 — Event (US-6104).** When `report_workspace.render(d)` builds the `H`
  interactive workspace report, it shall render `<section id="s-project-info">` before
  `#s-postmortem` and `#s-gantt` with a `'project-info'` section toggle ONLY when at least
  one project has non-null `info`, filter Project Info cards by `view.p` and `view.sec`,
  keep *"Download this view"* (`reduce`) faithful to both project and section filters,
  validate every URL (`safeHref`) and inline image (`safeDataImg` raster base64 only), and
  escape all user text via `textContent` / server-built inert `notes_html`.
  - Threshold: `SECTIONS` excludes `'project-info'` when no project has info and prepends
    `'project-info'` when any project has info; unchecked projects and disabled
    `'project-info'` section never carry `p.info` into downloaded HTML; zero XSS on hostile
    payloads.
  - *NC:* show `'project-info'` toggle on reports with no Project Info, leak disabled or
    unchecked `p.info` in *"Download this view"*, allow `data:image/svg+xml` in `<img>`, or
    inject raw HTML from project name/URL/image name: RED. (AT-6132)
- **HLR-6133 — Event (US-6104).** When `report_deck.render(d)` builds the `x` board deck,
  each project slide whose `p.get("info")` is non-null shall render a compact **Project
  brief** (`<div class="pi-deck">`) immediately after the slide subtitle `<p class="sub">`
  showing ink-highlighted `notes_html`, clickable `safe_href` links, inline `safe_data_image`
  thumbnails, and escaped fallback notes for omitted images; slides whose `p.get("info")` is
  `None` shall render zero `.pi-deck` markup.
  - Threshold: populated slide contains `<div class="pi-deck"` right after `<p class="sub">`,
    inline raster `data:image/` thumbnails, and escaped fallback notes; empty slide contains
    zero `pi-deck`; tampered `data:image/svg+xml`, `javascript:`, or attribute-breakout
    strings never execute or break attributes.
  - *NC:* render `.pi-deck` on an empty-info slide, allow `data:image/svg+xml` or
    `javascript:`, or leave attribute quotes unescaped: RED. (AT-6133)
- **HLR-6134 — Ubiquitous (US-6104).** Both HTML reports shall preserve strict layered
  import purity (`report_workspace.py` and `report_deck.py` import only stdlib +
  `report_html`; `report_html.py` passes `extraction_offences`), deterministic byte-for-byte
  output for identical extractions, 100% offline execution (zero external stylesheets,
  scripts, or remote image fetches), and zero local filesystem parent directory path leaks.
  - Threshold: `renderer_offences` == `[]` on both renderers; `extraction_offences` == `[]`
    on `report_html.py`; repeated renders produce identical bytes; unique secret parent
    directory name never appears anywhere in extracted JSON, workspace HTML, or deck HTML.
  - *NC:* import `models` or `views` directly in `report_workspace.py` or `report_deck.py`,
    embed `<img src="https://...">`, or leak a parent directory path into either HTML file:
    RED. (AT-6134)

## Low-level requirements

- **LLR-6130.1 — Event (HLR-6130).** `report_html.extract` shall include `"info"` on every
  project entry in `d["projects"]`: `None` when `p is None` (Inbox) or
  `not models.project_has_info(p)`, else `{"notes_html": str, "notes_text": str,
  "urls": list[str], "images": list[dict]}`, while remaining strictly read-only.
  - Threshold: `set(p)` equals amended `PROJECT_KEYS`; `p["info"] is None` on empty projects
    and Inbox; `set(p["info"]) == {"notes_html", "notes_text", "urls", "images"}` on
    populated projects; `Board.save` is never invoked.
  - *NC:* omit `"info"` key or populate a non-None dict on an empty-info project: RED.
    (TC-7960)
- **LLR-6130.2 — Event (HLR-6130).** For a populated project, `info["notes_html"]` shall
  equal `report_html.notes_html(p.notes, people)` (constant `<span>`/`<br>` tags only, all
  text escaped, `@mentions` resolved to `@Name`), `info["notes_text"]` shall equal
  `_notes_text(p.notes)`, and `info["urls"]` shall equal `[u for u in map(valid_url, p.urls)
  if u]`.
  - Threshold: hostile HTML in `p.notes` is escaped; `@ana` resolves to `@Ana Torres`;
    `javascript:` and `file://` URLs in `p.urls` are dropped while `http(s)` URLs survive.
  - *NC:* skip `notes_html` escaping or keep `javascript:`/`file://` in `info["urls"]`: RED.
    (TC-7961)
- **LLR-6131.1 — Event (HLR-6131).** `_embed_info_image(ref, budget)` shall embed an
  existing local file with suffix in `{.png, .jpg, .jpeg, .gif, .webp, .bmp}`, valid matching
  magic header bytes, size `<= INFO_IMG_MAX_BYTES` (`2 * 1024 * 1024`), and remaining
  `budget[0] >= size` as `{"name": Path(ref).name, "data_uri": "data:image/<mime>;base64,...",
  "note": None}` and decrement `budget[0]` by `size`.
  - Threshold: real PNG/JPEG/GIF/WEBP/BMP files embed with exact base64 round-trip and
    basename-only `"name"`; `budget[0]` decreases by exact file byte size.
  - *NC:* store full `str(path)` in `"name"`, omit `data:image/<mime>;base64,` prefix, or
    fail to decrement `budget[0]`: RED. (TC-7962)
- **LLR-6131.2 — Event (HLR-6131).** `_embed_info_image(ref, budget)` shall check
  `os.stat(ref).st_size` BEFORE reading file contents: if `size > INFO_IMG_MAX_BYTES`, return
  `{"name": Path(ref).name, "data_uri": None, "note": "over 2 MiB limit"}`; if
  `size > budget[0]`, return `{"name": Path(ref).name, "data_uri": None,
  "note": "report 10 MiB image limit reached"}` without decrementing `budget[0]`.
  - Threshold: a file of `INFO_IMG_MAX_BYTES + 1` bytes yields `"over 2 MiB limit"` without
    reading full bytes; multiple valid files whose cumulative bytes exceed
    `INFO_IMG_TOTAL_MAX_BYTES` embed up to cap and mark excess files `"report 10 MiB image
    limit reached"`.
  - *NC:* embed a file exceeding `INFO_IMG_MAX_BYTES` or exceed `INFO_IMG_TOTAL_MAX_BYTES`
    total across projects: RED. (TC-7963)
- **LLR-6131.3 — Event (HLR-6131).** `_embed_info_image(ref, budget)` shall refuse remote
  `http(s)` URLs offline (`"data_uri": None`, `"note": "remote image (offline)"`, zero
  network I/O), refuse UNC `\\`/`//` and `file://` refs and `.svg` or magic-byte-mismatched
  files (`"data_uri": None`, `"note": "unsupported image format"`), and report missing local
  files as `"note": "missing"`.
  - Threshold: matches all cases in `examples.json["image_security"]`; an HTML or SVG file
    renamed `evil.png` yields `"data_uri": None` and `"note": "unsupported image format"`.
  - *NC:* embed a spoofed `.png` holding `<svg>`/`<html>`, embed `.svg`, or attempt network
    I/O for an `https://` image ref: RED. (TC-7964)
- **LLR-6132.1 — Event (HLR-6132).** `report_workspace` shall place
  `<section id="s-project-info" hidden></section>` before `<section id="s-postmortem"
  hidden></section>`, compute `HAS_PINFO = DATA.projects.some(p => p.info)`, prepend
  `'project-info'` to `SECTIONS` iff `HAS_PINFO`, and render one `.pi-card` per project in
  `DATA.projects` where `p.info && view.p.has(p.key)` (showing an empty message if none of
  the selected projects have info).
  - Threshold: shell order satisfies `#s-project-info < #s-postmortem < #s-gantt`; JS defines
    `HAS_PINFO` and `renderProjectInfo`; report with zero Project Info omits `'project-info'`
    from `SECTIONS`; report with populated project renders `#s-project-info` card and hides
    it when toggled off or when project is unchecked.
  - *NC:* place `#s-project-info` after `#s-gantt`, include `'project-info'` in `SECTIONS`
    when no project has info, or ignore `view.p` filter: RED. (TC-7965)
- **LLR-6132.2 — Event (HLR-6132).** In `report_workspace` `reduce(kept)` (*"Download this
  view"*), `info` is preserved on exported projects ONLY when `view.sec.has('project-info')`
  is true and `view.p.has(p.key)` (including projects with `p.info && view.p.has(p.key)` in
  `wl.p` and `boards`), and set to `null` on all exported projects when `'project-info'` is
  turned off.
  - Threshold: `reduce` output carries `p.info` for checked projects when `'project-info'` is
    on, strips `info: null` when `'project-info'` is off, and omits unchecked projects' info.
  - *NC:* retain `p.info` in downloaded JSON when `'project-info'` is turned off or when the
    project was unchecked: RED. (TC-7966)
- **LLR-6132.3 — Event (HLR-6132).** `report_workspace` JS shall guard inline `<img src>`
  with `safeDataImg` (`/^data:image\/(?:png|jpeg|gif|webp|bmp);base64,[A-Za-z0-9+/=]+$/`),
  guard `<a href>` with `safeHref`, assign all project/URL/image text via `textContent`, and
  set `innerHTML` ONLY from server-built `p.info.notes_html`.
  - Threshold: `safeDataImg` rejects `data:image/svg+xml;base64,...` and `javascript:...`;
    no raw unescaped board text reaches `innerHTML` in `renderProjectInfo`.
  - *NC:* assign `img.src = item.data_uri` without `safeDataImg` or build `.pi-card` HTML via
    string interpolation of project name/URL: RED. (TC-7967)
- **LLR-6133.1 — Event (HLR-6133).** `report_deck._project_info_brief(p)` shall return `""`
  when `not p.get("info")`, and otherwise render `<div class="pi-deck">` right after
  `<p class="sub">...</p>` in `_project_slide` with `notes_html`, `safe_href` links, inline
  `safe_data_image` `<img>` thumbnails, and escaped `<span class="pi-dnote">` fallbacks for
  non-embedded images.
  - Threshold: populated slide contains `<div class="pi-deck"` between `<p class="sub">` and
    the Gantt SVG; empty-info slide contains zero `pi-deck` markup; non-embedded images show
    escaped `name (note)`.
  - *NC:* emit `.pi-deck` on empty-info slides, place it after the Gantt, or drop fallback
    notes for omitted images: RED. (TC-7968)
- **LLR-6133.2 — Event (HLR-6133).** `report_deck.safe_data_image(u)` shall accept ONLY
  `^data:image/(?:png|jpeg|gif|webp|bmp);base64,[A-Za-z0-9+/=]+$`, and `_project_info_brief`
  shall escape all attributes (`href`, `alt`) and text nodes via `esc(...)` so tampered
  `data:image/svg+xml`, `javascript:`, or quote-breakout strings cannot inject markup.
  - Threshold: tampered dict with `data:image/svg+xml;base64,PHN2Zz4=`, `javascript:alert(1)`,
    and `x" onerror="alert(1)` produces zero `<img src="data:image/svg`, zero `javascript:`,
    and zero unescaped `onerror=` attributes.
  - *NC:* emit `src="data:image/svg+xml..."` or unescaped attribute quotes in `.pi-deck`:
    RED. (TC-7969)
- **LLR-6134.1 — Ubiquitous (HLR-6134).** `renderer_offences` shall be `[]` for both
  `report_workspace.py` and `report_deck.py`, `extraction_offences` shall be `[]` for
  `report_html.py`, and repeated calls to `report_workspace.render(d)` and
  `report_deck.render(d)` on the same extraction shall return identical bytes.
  - Threshold: AST import checks pass with 0 offences; `render(d) == render(d)` for both
    renderers on a populated-info extraction.
  - *NC:* import `taskboard.models` or `taskboard.views` inside `report_workspace.py` or
    `report_deck.py`: RED. (TC-7970)
- **LLR-6134.2 — Event (HLR-6134).** When a project references local images inside a
  directory containing a unique parent path marker (e.g. `secret_local_parent_dir_99`), that
  parent directory string shall NEVER appear in `json.dumps(extract(...))`,
  `report_workspace.render(...)`, or `report_deck.render(...)`.
  - Threshold: marker absent from extracted JSON, workspace HTML, and deck HTML for both
    embedded images and fallback-note images (missing/over-cap/unsupported); basename present.
  - *NC:* include parent path in `"name"`, `"note"`, or `alt`: RED. (TC-7971)

## Vertical slice (3 source files, ≤ 4 cap)

| # | File | Change | Requirements |
|---|---|---|---|
| 1 | `taskboard/report_html.py` | Add `INFO_IMG_MAX_BYTES`, `INFO_IMG_TOTAL_MAX_BYTES`, `_detect_image_mime`, `_embed_info_image`, `_extract_project_info`, and `"info"` field on every `out_projects` entry in `extract`. | `HLR-6130`, `HLR-6131`, `HLR-6134`, `LLR-6130.1`–`.2`, `LLR-6131.1`–`.3`, `LLR-6134.1`–`.2` |
| 2 | `taskboard/report_workspace.py` | Add `#s-project-info` CSS (including print), `<section id="s-project-info" hidden></section>`, conditional `HAS_PINFO` `'project-info'` section toggle, `safeDataImg`, `renderProjectInfo`, and *"Download this view"* (`reduce`) parity. | `HLR-6132`, `HLR-6134`, `LLR-6132.1`–`.3`, `LLR-6134.1`–`.2` |
| 3 | `taskboard/report_deck.py` | Add `.pi-deck` CSS (including mobile + print), `safe_data_image`, and `_project_info_brief` rendered right after `<p class="sub">` in `_project_slide`. | `HLR-6133`, `HLR-6134`, `LLR-6133.1`–`.2`, `LLR-6134.1`–`.2` |

## Counts

- User stories: 1 (`US-6104`)
- High-level requirements: 5 (`HLR-6130`–`HLR-6134`)
- Low-level requirements: 12 (`LLR-6130.1`–`LLR-6134.2`)
- Total active requirements: 17 (0 withdrawn)
- Source files in slice: 3 (`taskboard/report_html.py`, `taskboard/report_workspace.py`, `taskboard/report_deck.py`)
