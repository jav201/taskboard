# E3 Design & Security Review — inc11D (batch 2026-12-22-batch-01)

**Verdict: OK to advance to E4 (0 BLOCKER, 0 MAJOR, 0 MINOR).**

Reviewed `inc11D/01-requirements.md`, `inc11D/examples/examples.json`,
`inc11D/graph-baseline-11D.cw.md`, and `inc11D/graph-11D.cw.md` against the approved Batch 11
commission (`I-11-5`, verdict #5 & #6) and the existing HTML report security laws (`HLR-3101`,
`HLR-3106`).

## 1. Architecture & strict import purity (`TC-3104`)

- Strictly **3 source files** (under the ≤ 4 cap): `taskboard/report_html.py`,
  `taskboard/report_workspace.py`, and `taskboard/report_deck.py`.
- `report_workspace.py` and `report_deck.py` import ONLY stdlib + `taskboard.report_html`
  (zero imports of `models`, `views`, `boards`, `app`, or `modals` — `renderer_offences == []`).
- `report_html.py` uses stdlib `base64`, `os`, `Path` plus its existing allowed `models` and
  `views` imports (`extraction_offences == []`), keeping `extract(...)` strictly read-only
  and deterministic.

## 2. Offline image embedding security & resource bounds (`HLR-6131`)

- **Raster-only MIME allowlist + magic header check:** `_INFO_IMG_MIME` allows ONLY
  `.png`, `.jpg`, `.jpeg`, `.gif`, `.webp`, `.bmp` (NEVER `.svg`). `_detect_image_mime`
  verifies the file's magic header bytes (`\x89PNG\r\n\x1a\n`, `\xff\xd8\xff`,
  `GIF87a`/`GIF89a`, `RIFF....WEBP`, `BM`) so an HTML/SVG script renamed `evil.png` is
  rejected with `"unsupported image format"` and never encoded into a `data:` URI.
- **Pre-read size caps (`os.stat` first):** `_embed_info_image` checks `os.stat(ref).st_size`
  BEFORE calling `read_bytes()`, preventing memory spikes on oversized files. Individual
  files `> 2 MiB` (`INFO_IMG_MAX_BYTES`) degrade to `"over 2 MiB limit"`; once remaining
  report raw-byte budget (`INFO_IMG_TOTAL_MAX_BYTES = 10 MiB`) would be exceeded, subsequent
  images degrade to `"report 10 MiB image limit reached"`.
- **100% offline, zero path leaks:**
  - Remote `http(s)` image URLs NEVER issue network requests and NEVER become `<img src="https://...">`;
    they emit `"data_uri": None, "note": "remote image (offline)"`.
  - UNC (`\\`, `//`) and `file://` refs are refused before `stat`.
  - Every image entry stores ONLY `Path(ref).name` (basename) in `"name"` — local parent
    directories, usernames, and mount paths NEVER reach extracted JSON, `H` workspace HTML,
    or `x` deck HTML.

## 3. XSS, markup injection & defense-in-depth (`HLR-3106`, `HLR-6132`, `HLR-6133`)

- **Server-built `notes_html`:** reuses `report_html.notes_html(p.notes, people)` (constant
  `<span>`/`<br>` tags only, every board character escaped with `esc`).
- **URLs:** filtered through `views.valid_url` at extraction AND re-checked by `safeHref` in
  `report_workspace.py` JS and `safe_href` in `report_deck.py` (`http(s)` only,
  `target="_blank" rel="noopener noreferrer"`).
- **Data URIs (defense in depth):** both `report_workspace.py` (`safeDataImg`) and
  `report_deck.py` (`safe_data_image`) independently validate
  `^data:image/(?:png|jpeg|gif|webp|bmp);base64,[A-Za-z0-9+/=]+$` before setting `<img src>`,
  blocking `data:image/svg+xml`, `data:text/html`, and `javascript:` even if the JSON dict is
  tampered with.
- **DOM & attribute safety:** `report_workspace.py` writes project name, link labels, image
  names, and fallback notes strictly via `textContent`; `report_deck.py` escapes every text
  node and attribute (`href`, `alt`, `border-left-color` via `_hue`) through `esc`.
- **Script isolation:** `embed_json` escapes `<`, `>`, `&` so no Project Info string or base64
  payload can close `<script id="board-data">`.

## 4. Backward compatibility & *"Download this view"* parity

- When no project in a report holds Project Info (`HAS_PINFO === false`), `report_workspace`
  keeps `SECTIONS` unchanged and `#s-project-info` hidden, and `report_deck` emits zero
  `.pi-deck` markup — preserving 100% of existing report tests (apart from the declared
  `LLR-3101.1` `PROJECT_KEYS` + `"info"` update in `tests/test_report_html.py`).
- In `report_workspace` `reduce(kept)`, disabling `'project-info'` strips `info: null` on all
  exported projects, and unchecking a project excludes it entirely, preventing hidden Project
  Info or embedded images from traveling inside filtered downloads.
