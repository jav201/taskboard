"""Batch 11 inc11D tests — Project Info in H Workspace Report and x Board Deck (offline).

Requirements: .dev-flow/2026-12-22-batch-01/inc11D/01-requirements.md
  US-6104 · HLR-6130..6134 · LLR-6130.1..6134.2 · AT-6130..6134 · TC-7960..7971
"""
from __future__ import annotations

import base64
import html
import json
import re
import shutil
import subprocess
import tempfile
from datetime import date
from pathlib import Path

from PIL import Image
from test_report_html import extraction_offences, renderer_offences

from taskboard import models, people as people_mod, report_deck, report_html, report_workspace

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "taskboard"
EXAMPLES = json.loads(
    (ROOT / ".dev-flow/2026-12-22-batch-01/inc11D/examples/examples.json").read_text(
        encoding="utf-8"
    )
)
TODAY = date(2026, 12, 22)
PEOPLE = {"ana": people_mod.Person(id="ana", name="Ana Torres", role="Lead")}


def _make_img(path: Path, fmt: str = "PNG", size: tuple[int, int] = (24, 16)) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGB", size, "#a78bfa")
    im.save(path, format=fmt)
    return path


def _sample_lanes(tmp_path: Path, *, images: list[str] | None = None,
                  notes: str | None = None, urls: list[str] | None = None):
    p_pop = models.Project(
        name="Client Portal", color="violet", id="p-portal",
        start_date="2026-12-01", due_date="2027-01-22",
        notes=EXAMPLES["notes_oracle"]["raw"] if notes is None else notes,
        urls=(list(EXAMPLES["url_validation"].keys()) if urls is None else urls),
        images=list(images or []),
    )
    p_empty = models.Project(
        name="Legacy Cleanup", color="lime", id="p-legacy",
        due_date="2027-01-29",
    )
    tasks = [
        models.Task(id="t1", project_id="p-portal", title="OAuth flow",
                    phase="Doing", start_date="2026-12-10", due_date="2026-12-29"),
        models.Task(id="t2", project_id="p-legacy", title="Drop queues",
                    phase="Doing", start_date="2026-12-12", due_date="2027-01-15"),
        models.Task(id="t3", project_id=None, title="Inbox item", phase="Backlog"),
    ]
    b = models.Board([p_pop, p_empty], tasks, path=tmp_path / "board.json")
    return [("eng", "Engineering", "violet", b)], b


def _run_workspace_js(data: dict, script_tail: str) -> dict:
    """Execute report_workspace.JS inside Node with a minimal DOM shim (no network)."""
    node = shutil.which("node")
    assert node is not None, "node binary required to run workspace JS verification"
    # Extract the inline JS from report_workspace.render(data)
    page = report_workspace.render(data)
    m_data = re.search(r'<script id="board-data" type="application/json">(.*?)</script>', page, re.S)
    m_js = re.findall(r'<script>(.*?)</script>', page, re.S)
    assert m_data is not None and m_js
    raw_json = m_data.group(1)
    js_src = m_js[-1]
    # Remove auto-call `start();` at the end so our harness controls execution cleanly
    assert js_src.rstrip().endswith("start();")
    js_body = js_src.rstrip()[:-len("start();")]
    harness = f"""
const _nodes = new Map();
function _mk(tag){{
  return {{
    tagName: String(tag).toUpperCase(),
    className: '',
    textContent: '',
    innerHTML: '',
    value: '',
    checked: false,
    hidden: false,
    href: '',
    src: '',
    alt: '',
    target: '',
    rel: '',
    type: '',
    style: {{ setProperty(k, v){{ this[k] = v; }} }},
    dataset: {{}},
    attrs: {{}},
    children: [],
    classList: {{ add(){{}}, remove(){{}}, contains(){{ return false; }} }},
    setAttribute(k, v){{ this.attrs[k] = v; }},
    getAttribute(k){{ return this.attrs[k]; }},
    appendChild(c){{ this.children.push(c); return c; }},
    replaceChildren(...cs){{ this.children = cs; }},
    addEventListener(){{}},
    querySelector(){{ return null; }},
    focus(){{}},
  }};
}}
function _get(sel){{
  const id = sel.startsWith('#') ? sel.slice(1) : sel;
  if(!_nodes.has(id)) _nodes.set(id, _mk('div'));
  return _nodes.get(id);
}}
const boardDataEl = _get('board-data');
boardDataEl.textContent = {json.dumps(raw_json)};
globalThis.document = {{
  documentElement: {{ outerHTML: '<html><body><script id="board-data"></script></body></html>' }},
  getElementById: id => _get(id),
  querySelector: sel => _get(sel),
  createElement: tag => _mk(tag),
  createElementNS: (_ns, tag) => _mk(tag),
  createTextNode: txt => ({{ nodeType: 3, textContent: String(txt) }}),
  addEventListener(){{}},
  body: _mk('body'),
}};
globalThis.window = {{ innerWidth: 1200, addEventListener(){{}}, print(){{}} }};
globalThis.location = {{ hash: '', href: 'file:///report.html' }};
globalThis.history = {{ replaceState(){{}} }};
{js_body}
{script_tail}
"""
    with tempfile.TemporaryDirectory(prefix="tb_ws_js_") as td:
        script_path = Path(td) / "harness.js"
        script_path.write_text(harness, encoding="utf-8")
        r = subprocess.run(
            [node, str(script_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
            timeout=15,
        )
    return json.loads(r.stdout.strip())


# --------------------------------------------------------------------------- #
# HLR-6130 / LLR-6130.1..2 — Extract Project Info & Read-Only
# --------------------------------------------------------------------------- #
def test_tc_7960_extract_adds_info_key_readonly(tmp_path, monkeypatch):
    """TC-7960 (LLR-6130.1): extract adds `info` to every project dict without saving boards."""
    lanes, b = _sample_lanes(tmp_path)
    saves: list[Path] = []
    monkeypatch.setattr(models.Board, "save", lambda self: saves.append(self.path))
    monkeypatch.setattr(models.Board, "save_atomic", lambda self: saves.append(self.path))

    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    assert saves == []
    assert json.loads(json.dumps(d)) == d
    want_proj_keys = set(EXAMPLES["schema"]["target_project_keys"])
    for p in d["projects"]:
        assert set(p.keys()) == want_proj_keys

    by_key = {p["key"]: p for p in d["projects"]}
    assert by_key["eng:p-legacy"]["info"] is None
    assert by_key["eng:inbox"]["info"] is None
    info = by_key["eng:p-portal"]["info"]
    assert info is not None
    assert sorted(info.keys()) == EXAMPLES["schema"]["info_keys"]


def test_tc_7961_extract_notes_html_text_and_valid_urls(tmp_path):
    """TC-7961 (LLR-6130.2): notes_html escapes HTML & resolves @mentions; valid_url filters URLs."""
    lanes, _ = _sample_lanes(tmp_path)
    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    info = next(p["info"] for p in d["projects"] if p["key"] == "eng:p-portal")
    assert info["notes_html"] == EXAMPLES["notes_oracle"]["notes_html"]
    assert info["notes_text"] == EXAMPLES["notes_oracle"]["notes_text"]
    assert set(re.findall(r"</?([a-zA-Z]+)", info["notes_html"])) <= {"span", "br"}
    assert "@Ana Torres" in info["notes_html"]
    assert "&lt;b&gt;escape&lt;/b&gt;" in info["notes_html"]
    want_urls = [v for v in EXAMPLES["url_validation"].values() if v]
    assert info["urls"] == want_urls


def test_at_6130_extract_project_info_and_readonly(tmp_path, monkeypatch):
    """AT-6130 (HLR-6130): extraction schema, notes/URLs, and read-only invariant."""
    test_tc_7960_extract_adds_info_key_readonly(tmp_path / "a", monkeypatch)
    test_tc_7961_extract_notes_html_text_and_valid_urls(tmp_path / "b")


# --------------------------------------------------------------------------- #
# HLR-6131 / LLR-6131.1..3 — Offline Size-Capped Raster Image Embedding
# --------------------------------------------------------------------------- #
def test_tc_7962_embed_valid_raster_formats_and_budget(tmp_path):
    """TC-7962 (LLR-6131.1): PNG/JPEG/GIF/WEBP/BMP embed with base64 round-trip and basename."""
    caps = EXAMPLES["image_caps"]
    assert report_html.INFO_IMG_MAX_BYTES == caps["max_bytes_per_image"]
    assert report_html.INFO_IMG_TOTAL_MAX_BYTES == caps["max_total_bytes_per_report"]

    files = [
        (_make_img(tmp_path / "dir" / "a.png", "PNG"), "image/png"),
        (_make_img(tmp_path / "dir" / "b.jpg", "JPEG"), "image/jpeg"),
        (_make_img(tmp_path / "dir" / "c.gif", "GIF"), "image/gif"),
        (_make_img(tmp_path / "dir" / "d.webp", "WEBP"), "image/webp"),
        (_make_img(tmp_path / "dir" / "e.bmp", "BMP"), "image/bmp"),
    ]
    budget = [report_html.INFO_IMG_TOTAL_MAX_BYTES]
    total_sz = 0
    for fpath, mime in files:
        raw = fpath.read_bytes()
        total_sz += len(raw)
        rec = report_html._embed_info_image(str(fpath), budget)
        assert sorted(rec.keys()) == EXAMPLES["schema"]["image_entry_keys"]
        assert rec["name"] == fpath.name
        assert rec["note"] is None
        prefix = f"data:{mime};base64,"
        assert rec["data_uri"] is not None and rec["data_uri"].startswith(prefix)
        assert base64.b64decode(rec["data_uri"][len(prefix):]) == raw
    assert budget[0] == report_html.INFO_IMG_TOTAL_MAX_BYTES - total_sz


def test_tc_7963_embed_enforces_2mib_and_10mib_caps_before_read(tmp_path, monkeypatch):
    """TC-7963 (LLR-6131.2): >2 MiB rejected before reading; cumulative >10 MiB hits total cap."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    notes = EXAMPLES["image_caps"]["notes"]
    big = tmp_path / "huge.png"
    big.write_bytes(b"\x89PNG\r\n\x1a\n" + b"0" * (report_html.INFO_IMG_MAX_BYTES + 1))

    # Guard that read_bytes is NOT called for >2 MiB file (stat checked first)
    orig_read_bytes = Path.read_bytes
    read_calls: list[str] = []

    def _spy_read_bytes(self):
        read_calls.append(self.name)
        return orig_read_bytes(self)

    monkeypatch.setattr(Path, "read_bytes", _spy_read_bytes)
    budget = [report_html.INFO_IMG_TOTAL_MAX_BYTES]
    rec_big = report_html._embed_info_image(str(big), budget)
    assert rec_big == {"name": "huge.png", "data_uri": None, "note": notes["over_single"]}
    assert "huge.png" not in read_calls
    assert budget[0] == report_html.INFO_IMG_TOTAL_MAX_BYTES

    # Cumulative 10 MiB cap across multiple valid <=2 MiB files
    monkeypatch.setattr(Path, "read_bytes", orig_read_bytes)
    chunk_size = 2 * 1024 * 1024 - 16
    small_png = _make_img(tmp_path / "base.png", "PNG").read_bytes()
    pad = b"\x00" * (chunk_size - len(small_png))
    imgs = []
    for i in range(6):
        p = tmp_path / f"img_{i}.png"
        p.write_bytes(small_png + pad)
        imgs.append(str(p))

    lanes, _ = _sample_lanes(tmp_path, images=imgs)
    read_calls.clear()
    monkeypatch.setattr(Path, "read_bytes", _spy_read_bytes)
    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    out_imgs = next(p["info"]["images"] for p in d["projects"] if p["key"] == "eng:p-portal")
    # 5 * (~2 MiB) <= 10 MiB embed; 6th exceeds remaining budget without reading file bytes
    assert sum(1 for x in out_imgs if x["data_uri"] is not None) == 5
    assert out_imgs[5]["data_uri"] is None
    assert out_imgs[5]["note"] == notes["over_total"]
    assert "img_5.png" not in read_calls


def test_tc_7964_embed_rejects_remote_unc_svg_spoofed_and_missing(tmp_path):
    """TC-7964 (LLR-6131.3): remote offline, UNC/file:///svg/spoofed rejected, missing noted."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    notes = EXAMPLES["image_caps"]["notes"]
    spoof = tmp_path / "evil.png"
    spoof.write_text("<svg onload=alert(1)></svg>", encoding="utf-8")
    svg = tmp_path / "vector.svg"
    svg.write_text("<svg></svg>", encoding="utf-8")
    missing = tmp_path / "gone.png"

    budget = [report_html.INFO_IMG_TOTAL_MAX_BYTES]
    r_remote = report_html._embed_info_image("https://cdn.example.invalid/arch.png", budget)
    assert r_remote["data_uri"] is None and r_remote["note"] == notes["remote"]

    r_spoof = report_html._embed_info_image(str(spoof), budget)
    assert r_spoof == {"name": "evil.png", "data_uri": None, "note": notes["unsupported"]}

    r_svg = report_html._embed_info_image(str(svg), budget)
    assert r_svg == {"name": "vector.svg", "data_uri": None, "note": notes["unsupported"]}

    for bad_ref in EXAMPLES["image_security"]["rejected_local_refs"]:
        rec = report_html._embed_info_image(bad_ref, budget)
        assert rec["data_uri"] is None and rec["note"] == notes["unsupported"], bad_ref

    r_miss = report_html._embed_info_image(str(missing), budget)
    assert r_miss == {"name": "gone.png", "data_uri": None, "note": notes["missing"]}
    assert budget[0] == report_html.INFO_IMG_TOTAL_MAX_BYTES


def test_at_6131_offline_capped_raster_image_embedding(tmp_path, monkeypatch):
    """AT-6131 (HLR-6131): raster embedding, caps, and security gates."""
    test_tc_7962_embed_valid_raster_formats_and_budget(tmp_path / "a")
    test_tc_7963_embed_enforces_2mib_and_10mib_caps_before_read(tmp_path / "b", monkeypatch)
    test_tc_7964_embed_rejects_remote_unc_svg_spoofed_and_missing(tmp_path / "c")


# --------------------------------------------------------------------------- #
# HLR-6132 / LLR-6132.1..3 — H Workspace Report Section, Download Parity & XSS
# --------------------------------------------------------------------------- #
def test_tc_7965_workspace_conditional_section_order_and_filtering(tmp_path):
    """TC-7965 (LLR-6132.1): #s-project-info before #s-postmortem; conditional SECTIONS + view.p."""
    shell = report_workspace.SHELL
    assert shell.index('<section id="s-project-info"') < shell.index('<section id="s-postmortem"')
    assert shell.index('<section id="s-postmortem"') < shell.index('<section id="s-gantt"')

    # 1. Empty board (no Project Info anywhere): SECTIONS stays pre-Batch-11
    lanes_emp, _ = _sample_lanes(tmp_path / "emp", notes="", urls=[], images=[])
    d_emp = report_html.extract(lanes_emp, PEOPLE, {}, TODAY, postmortem=False)
    res_emp = _run_workspace_js(d_emp, "console.log(JSON.stringify({SECTIONS, HAS_PINFO}));")
    assert res_emp["HAS_PINFO"] is False
    assert res_emp["SECTIONS"] == EXAMPLES["workspace_sections"]["sections_when_empty"]

    # 2. Populated board: SECTIONS prepends 'project-info', cards follow view.p
    png = _make_img(tmp_path / "pop" / "arch.png", "PNG")
    lanes_pop, _ = _sample_lanes(tmp_path / "pop", images=[str(png)])
    d_pop = report_html.extract(lanes_pop, PEOPLE, {}, TODAY, postmortem=False)
    res_pop = _run_workspace_js(
        d_pop,
        """
        renderProjectInfo();
        const cardsAll = _get('s-project-info').children.filter(c => c.className === 'pi-card').length;
        view.p = new Set(['eng:p-legacy']);
        renderProjectInfo();
        const cardsLegacy = _get('s-project-info').children.filter(c => c.className === 'pi-card').length;
        console.log(JSON.stringify({SECTIONS, HAS_PINFO, cardsAll, cardsLegacy}));
        """,
    )
    assert res_pop["HAS_PINFO"] is True
    assert res_pop["SECTIONS"] == EXAMPLES["workspace_sections"]["sections_when_populated"]
    assert res_pop["cardsAll"] == 1
    assert res_pop["cardsLegacy"] == 0


def test_tc_7966_workspace_download_view_reduce_parity(tmp_path):
    """TC-7966 (LLR-6132.2): reduce() keeps info when enabled+selected, strips when disabled/unchecked."""
    png = _make_img(tmp_path / "arch.png", "PNG")
    lanes, _ = _sample_lanes(tmp_path, images=[str(png)])
    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)

    res = _run_workspace_js(
        d,
        """
        // Case 1: default view (project-info ON, p-portal selected)
        const dOn = reduce(applyFilters(view, DATA.tasks));
        const pOn = dOn.projects.find(p => p.key === 'eng:p-portal');

        // Case 2: project-info section toggled OFF -> info stripped to null
        view.sec.delete('project-info');
        const dOff = reduce(applyFilters(view, DATA.tasks));
        const pOff = dOff.projects.find(p => p.key === 'eng:p-portal');

        // Case 3: project-info ON, p-portal unchecked -> p-portal absent from download
        view.sec.add('project-info');
        view.p = new Set(['eng:p-legacy']);
        const dUnchecked = reduce(applyFilters(view, DATA.tasks));
        const pUnchecked = dUnchecked.projects.find(p => p.key === 'eng:p-portal') || null;

        console.log(JSON.stringify({
          onHasInfo: Boolean(pOn && pOn.info && pOn.info.images.length === 1),
          offInfo: pOff ? pOff.info : 'missing',
          uncheckedProj: pUnchecked,
        }));
        """,
    )
    assert res["onHasInfo"] is True
    assert res["offInfo"] is None
    assert res["uncheckedProj"] is None


def test_tc_7967_workspace_safe_data_img_and_text_content(tmp_path):
    """TC-7967 (LLR-6132.3): safeDataImg allows raster base64 only and rejects svg/html/js/http."""
    lanes, _ = _sample_lanes(tmp_path)
    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    rejected = EXAMPLES["image_security"]["rejected_uris"]
    good_uri = "data:image/png;base64,iVBORw0KGgo="
    res = _run_workspace_js(
        d,
        f"""
        const rejected = {json.dumps(rejected)};
        const out = {{
          good: safeDataImg({json.dumps(good_uri)}),
          bad: rejected.map(u => safeDataImg(u)),
        }};
        console.log(JSON.stringify(out));
        """,
    )
    assert res["good"] == good_uri
    assert res["bad"] == [None] * len(rejected)


def test_at_6132_workspace_section_filters_download_and_xss(tmp_path):
    """AT-6132 (HLR-6132): workspace Project Info section, download parity, and XSS guard."""
    test_tc_7965_workspace_conditional_section_order_and_filtering(tmp_path / "a")
    test_tc_7966_workspace_download_view_reduce_parity(tmp_path / "b")
    test_tc_7967_workspace_safe_data_img_and_text_content(tmp_path / "c")


# --------------------------------------------------------------------------- #
# HLR-6133 / LLR-6133.1..2 — x Board Deck Project Brief & XSS Defense
# --------------------------------------------------------------------------- #
def test_tc_7968_deck_renders_brief_on_populated_only(tmp_path):
    """TC-7968 (LLR-6133.1): .pi-deck sits after subtitle on populated slide, absent on empty."""
    png = _make_img(tmp_path / "arch.png", "PNG")
    missing = tmp_path / "missing.png"
    lanes, _ = _sample_lanes(tmp_path, images=[str(png), str(missing)])
    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    page = report_deck.render(d)

    portal_m = re.search(r'<section class="slide" data-project="eng:p-portal">.*?</section>', page, re.S)
    legacy_m = re.search(r'<section class="slide" data-project="eng:p-legacy">.*?</section>', page, re.S)
    assert portal_m is not None and legacy_m is not None
    portal_slide, legacy_slide = portal_m.group(0), legacy_m.group(0)

    # Populated slide has .pi-deck between <p class="sub"> and <svg
    assert 'class="pi-deck"' in portal_slide
    assert portal_slide.index('<p class="sub">') < portal_slide.index('class="pi-deck"') < portal_slide.index('<svg ')
    assert "data:image/png;base64," in portal_slide
    assert "missing.png (missing)" in portal_slide
    assert "@Ana Torres" in portal_slide

    # Empty slide has ZERO .pi-deck clutter
    assert "pi-deck" not in legacy_slide


def test_tc_7969_deck_rejects_svg_js_and_attr_breakout(tmp_path):
    """TC-7969 (LLR-6133.2): safe_data_image and escaping defeat tampered svg/js/attr payloads."""
    rejected = EXAMPLES["image_security"]["rejected_uris"]
    for uri in rejected:
        assert report_deck.safe_data_image(uri) is None
    assert report_deck.safe_data_image("data:image/png;base64,iVBORw0KGgo=") == "data:image/png;base64,iVBORw0KGgo="

    lanes, _ = _sample_lanes(tmp_path)
    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    p = next(x for x in d["projects"] if x["key"] == "eng:p-portal")
    p["info"] = {
        "notes_html": "ok",
        "notes_text": "ok",
        "urls": ["javascript:alert(1)", 'https://x.invalid/" onmouseover="alert(1)'],
        "images": [
            {"name": 'evil" onerror="alert(1).png', "data_uri": "data:image/svg+xml;base64,PHN2Zz4=", "note": None},
            {"name": 'bad<img src=x>.png', "data_uri": None, "note": "<script>alert(1)</script>"},
        ],
    }
    page = report_deck.render(d)
    assert "javascript:alert" not in page
    assert "data:image/svg" not in page
    assert 'onerror="alert(1)' not in page
    assert 'onmouseover="alert(1)' not in page
    assert "<script>alert(1)</script>" not in page
    assert html.escape("<script>alert(1)</script>") in page


def test_at_6133_deck_project_brief_and_xss_defense(tmp_path):
    """AT-6133 (HLR-6133): deck brief placement + XSS defense."""
    test_tc_7968_deck_renders_brief_on_populated_only(tmp_path / "a")
    test_tc_7969_deck_rejects_svg_js_and_attr_breakout(tmp_path / "b")


# --------------------------------------------------------------------------- #
# HLR-6134 / LLR-6134.1..2 — Import Purity, Determinism, Zero Local Path Leaks
# --------------------------------------------------------------------------- #
def test_tc_7970_import_purity_and_deterministic_bytes(tmp_path):
    """TC-7970 (LLR-6134.1): AST import laws pass and renders are byte-identical."""
    assert renderer_offences(PKG / "report_workspace.py") == []
    assert renderer_offences(PKG / "report_deck.py") == []
    assert extraction_offences(PKG / "report_html.py") == []

    png = _make_img(tmp_path / "arch.png", "PNG")
    lanes, _ = _sample_lanes(tmp_path, images=[str(png)])
    d1 = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    d2 = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    assert d1 == d2
    assert report_workspace.render(d1) == report_workspace.render(d2)
    assert report_deck.render(d1) == report_deck.render(d2)
    # Must remain populated (non-vacuous check)
    assert d1["projects"][0]["info"] is not None


def test_tc_7971_zero_local_parent_path_leaks(tmp_path):
    """TC-7971 (LLR-6134.2): parent directory marker never leaks into JSON, H, or x HTML."""
    marker = EXAMPLES["image_security"]["parent_marker"]
    secret_dir = tmp_path / marker / "nested_private"
    ok_png = _make_img(secret_dir / "diagram.png", "PNG")
    miss_png = secret_dir / "missing_shot.png"
    bad_svg = secret_dir / "bad.svg"
    bad_svg.write_text("<svg></svg>", encoding="utf-8")

    lanes, _ = _sample_lanes(tmp_path, images=[str(ok_png), str(miss_png), str(bad_svg)])
    d = report_html.extract(lanes, PEOPLE, {}, TODAY, postmortem=False)
    j = json.dumps(d)
    h_html = report_workspace.render(d)
    x_html = report_deck.render(d)

    for blob in (j, h_html, x_html):
        assert marker not in blob
        assert "nested_private" not in blob
        assert "diagram.png" in blob
        assert "missing_shot.png" in blob
        assert "bad.svg" in blob


def test_at_6134_import_purity_determinism_and_no_path_leaks(tmp_path):
    """AT-6134 (HLR-6134): architecture purity, determinism, and privacy."""
    test_tc_7970_import_purity_and_deterministic_bytes(tmp_path / "a")
    test_tc_7971_zero_local_parent_path_leaks(tmp_path / "b")
