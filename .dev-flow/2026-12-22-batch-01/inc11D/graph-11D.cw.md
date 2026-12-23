# Code-Wire prototype — inc11D (report_html.py, report_workspace.py, report_deck.py)

Differences from `graph-baseline-11D.cw.md` for inc11D (`US-6104`, `HLR-6130`–`HLR-6134`,
`I-11-5`). Every oracle value is read from `inc11D/examples/examples.json`.

## Nodes

_detect_image_mime
req: LLR-6131.1, LLR-6131.3
in: bytes head; str suffix
out: str?
func: NEW: validates suffix against raster-only _INFO_IMG_MIME allowlist (png/jpg/jpeg/gif/webp/bmp; never svg) and verifies matching magic header bytes, returning MIME string or None
module: taskboard/report_html.py
examples: (TC-7962, TC-7964) valid PNG header returns image/png; HTML/SVG renamed .png returns None

_embed_info_image
req: LLR-6131.1, LLR-6131.2, LLR-6131.3, LLR-6134.2
in: str ref; list budget
out: dict
func: NEW: classifies remote http(s) URL offline, rejects UNC/file:///unsupported suffixes, checks os.stat size against INFO_IMG_MAX_BYTES (2 MiB) and cumulative budget[0] (10 MiB) before reading, validates magic header, encodes base64 data URI, returns basename-only {"name", "data_uri", "note"} with zero local parent path leaks
module: taskboard/report_html.py
examples: (TC-7962, TC-7963, TC-7964, TC-7971) enforces 2 MiB/10 MiB caps and strips parent directories

_extract_project_info
req: LLR-6130.1, LLR-6130.2, LLR-6131.1
in: Project? p; dict people; list budget
out: dict?
func: NEW: returns None when p is None or not models.project_has_info(p); otherwise builds {"notes_html", "notes_text", "urls", "images"} using notes_html, _notes_text, valid_url, and _embed_info_image
module: taskboard/report_html.py
examples: (TC-7960, TC-7961) None on empty project; exact 4 keys on populated project

report_html.extract
req: LLR-6130.1, LLR-6134.1
in: list boards; dict people; dict marks; date today; str? project = None; bool postmortem = True
out: dict
func: CHANGED: initializes shared img_budget = [INFO_IMG_TOTAL_MAX_BYTES] and attaches "info": _extract_project_info(p, people, img_budget) to every out_projects record while remaining strictly read-only
module: taskboard/report_html.py
examples: (TC-7960, TC-7970) out_projects records hold 17 keys including "info"

report_workspace.render
req: LLR-6132.1, LLR-6132.2, LLR-6132.3, LLR-6134.1
in: dict d
out: str
func: CHANGED: renders #s-project-info before #s-postmortem and #s-gantt; JS computes HAS_PINFO = DATA.projects.some(p => p.info), prepends "project-info" to SECTIONS only when HAS_PINFO, renders cards via textContent/safeHref/safeDataImg/notes_html, and strips or scopes p.info in reduce() for Download this view
module: taskboard/report_workspace.py
examples: (TC-7965, TC-7966, TC-7967) filters by view.p and view.sec; zero clutter when HAS_PINFO is false

safe_data_image
req: LLR-6133.2
in: str? u
out: str?
func: NEW: allowlists strictly raster base64 data URIs (data:image/(png|jpeg|gif|webp|bmp);base64,...) for deck <img> src, rejecting svg/html/javascript/http
module: taskboard/report_deck.py
examples: (TC-7969) rejects all examples.json["image_security"]["rejected_uris"]

_project_info_brief
req: LLR-6133.1, LLR-6133.2, LLR-6134.2
in: dict p
out: str
func: NEW: returns "" when not p.get("info"); else builds compact <div class="pi-deck"> with notes_html, safe_href clickable links, inline safe_data_image thumbnails (escaped alt), and escaped fallback notes for non-embedded images
module: taskboard/report_deck.py
examples: (TC-7968, TC-7969, TC-7971) zero markup on empty info; escaped attributes and basenames only

report_deck._project_slide
req: LLR-6133.1, LLR-6134.1
in: dict p; list tasks; dict boards; dict marks; date today; int n; dict? entries = None
out: str
func: CHANGED: inserts _project_info_brief(p) immediately after subtitle <p class="sub"> and before the SVG Gantt
module: taskboard/report_deck.py
examples: (TC-7968) .pi-deck sits between subtitle and Gantt when info present

## Entities

[Data: INFO_IMG_MAX_BYTES]
in: int
desc: 2 MiB (2097152) per-image raw size cap in taskboard/report_html.py

[Data: INFO_IMG_TOTAL_MAX_BYTES]
in: int
desc: 10 MiB (10485760) per-report cumulative embedded raw image budget in taskboard/report_html.py

[Data: report_workspace.SHELL]
in: str
desc: CHANGED: adds <section id="s-project-info" hidden></section> before #s-postmortem

[Data: report_workspace.JS]
in: str
desc: CHANGED: adds HAS_PINFO, safeDataImg, renderProjectInfo, and reduce() Project Info filter/strip parity

[Data: report_deck.CSS]
in: str
desc: CHANGED: adds responsive dark/light/print styles for .pi-deck

## Edges

[Data: INFO_IMG_MAX_BYTES] ──▶ _embed_info_image
[Data: INFO_IMG_TOTAL_MAX_BYTES] ──▶ report_html.extract
_detect_image_mime ──▶ _embed_info_image
_embed_info_image ──▶ _extract_project_info
_extract_project_info ──▶ report_html.extract
report_html.extract ──▶ report_workspace.render
report_html.extract ──▶ report_deck._project_slide
[Data: report_workspace.SHELL] ──▶ report_workspace.render
[Data: report_workspace.JS] ──▶ report_workspace.render
safe_data_image ──▶ _project_info_brief
_project_info_brief ──▶ report_deck._project_slide
[Data: report_deck.CSS] ──▶ report_deck._project_slide
