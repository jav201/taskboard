"""Mutant battery for Batch 11 inc11D (report_html.py, report_workspace.py, report_deck.py).

Each mutant injects one targeted regression for one LLR negative control with strict
backup/restore inside try/finally so the working tree stays clean.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PY = ROOT / ".venv/bin/python"
RHTML = ROOT / "taskboard/report_html.py"
RWS = ROOT / "taskboard/report_workspace.py"
RDECK = ROOT / "taskboard/report_deck.py"
TEST = "tests/test_batch11_inc11d.py"

MUTANTS: list[tuple[str, Path, str, str, str]] = [
    (
        "M01-LLR-6130.1-none",
        RHTML,
        "    if p is None or not models.project_has_info(p):\n        return None",
        "    if p is None:\n        return None",
        "test_tc_7960_extract_adds_info_key_readonly",
    ),
    (
        "M02-LLR-6130.2-urls",
        RHTML,
        '        "urls": [u for u in map(valid_url, p.urls) if u],',
        '        "urls": list(p.urls),',
        "test_tc_7961_extract_notes_html_text_and_valid_urls",
    ),
    (
        "M03-LLR-6131.1-budget",
        RHTML,
        "    budget[0] -= len(raw)",
        "    pass",
        "test_tc_7962_embed_valid_raster_formats_and_budget",
    ),
    (
        "M04-LLR-6131.1-basename",
        RHTML,
        '    base_name = Path(s.replace("\\\\", "/")).name or "image"',
        "    base_name = s",
        "test_tc_7971_zero_local_parent_path_leaks",
    ),
    (
        "M05-LLR-6131.2-singlecap",
        RHTML,
        '    if size > INFO_IMG_MAX_BYTES:\n'
        '        return {"name": base_name, "data_uri": None, "note": "over 2 MiB limit"}',
        '    if False:\n'
        '        return {"name": base_name, "data_uri": None, "note": "over 2 MiB limit"}',
        "test_tc_7963_embed_enforces_2mib_and_10mib_caps_before_read",
    ),
    (
        "M06-LLR-6131.2-totalcap",
        RHTML,
        '    if size > budget[0]:\n'
        '        return {"name": base_name, "data_uri": None, "note": "report 10 MiB image limit reached"}',
        '    if False:\n'
        '        return {"name": base_name, "data_uri": None, "note": "report 10 MiB image limit reached"}',
        "test_tc_7963_embed_enforces_2mib_and_10mib_caps_before_read",
    ),
    (
        "M07-LLR-6131.3-magic",
        RHTML,
        '    if mime == "image/png" and head.startswith(b"\\x89PNG\\r\\n\\x1a\\n"):\n        return mime',
        '    if mime == "image/png":\n        return mime',
        "test_tc_7964_embed_rejects_remote_unc_svg_spoofed_and_missing",
    ),
    (
        "M08-LLR-6131.3-remote",
        RHTML,
        '    if valid_url(s):\n'
        '        name = Path(s.split("?", 1)[0]).name or "image"\n'
        '        return {"name": name, "data_uri": None, "note": "remote image (offline)"}',
        "    if False:\n        pass",
        "test_tc_7964_embed_rejects_remote_unc_svg_spoofed_and_missing",
    ),
    (
        "M09-LLR-6132.1-haspinfo",
        RWS,
        "const SECTIONS = (HAS_PINFO ? ['project-info'] : [])",
        "const SECTIONS = ['project-info']",
        "test_tc_7965_workspace_conditional_section_order_and_filtering",
    ),
    (
        "M10-LLR-6132.1-projfilter",
        RWS,
        "  const shown = DATA.projects.filter(p => p.info && view.p.has(p.key));",
        "  const shown = DATA.projects.filter(p => p.info);",
        "test_tc_7965_workspace_conditional_section_order_and_filtering",
    ),
    (
        "M11-LLR-6132.2-reduce-off",
        RWS,
        "    info: keepInfo ? p.info : null});",
        "    info: p.info});",
        "test_tc_7966_workspace_download_view_reduce_parity",
    ),
    (
        "M12-LLR-6132.3-safedata",
        RWS,
        "  return /^data:image\\/(?:png|jpeg|gif|webp|bmp);base64,[A-Za-z0-9+/=]+$/.test(u || '') ? u : null;",
        "  return /^data:image\\//i.test(u || '') ? u : null;",
        "test_tc_7967_workspace_safe_data_img_and_text_content",
    ),
    (
        "M13-LLR-6133.1-deckempty",
        RDECK,
        "    info = p.get(\"info\")\n    if not info:\n        return \"\"",
        "    info = p.get(\"info\") or {}",
        "test_tc_7968_deck_renders_brief_on_populated_only",
    ),
    (
        "M14-LLR-6133.2-deckdata",
        RDECK,
        '    return (u if re.fullmatch(r"data:image/(?:png|jpeg|gif|webp|bmp);base64,[A-Za-z0-9+/=]+", u)\n            else None)',
        '    return (u if u.startswith("data:image/") else None)',
        "test_tc_7969_deck_rejects_svg_js_and_attr_breakout",
    ),
    (
        "M15-LLR-6133.2-deckhref",
        RDECK,
        '    links = [h for h in map(safe_href, info.get("urls") or ()) if h]',
        '    links = list(info.get("urls") or ())',
        "test_tc_7969_deck_rejects_svg_js_and_attr_breakout",
    ),
]


def run() -> int:
    rows = []
    killed = survived = 0
    env = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    for mid, fpath, old, new, kexpr in MUTANTS:
        orig = fpath.read_text(encoding="utf-8")
        assert orig.count(old) == 1, f"{mid}: anchor count {orig.count(old)} in {fpath.name}"
        try:
            fpath.write_text(orig.replace(old, new, 1), encoding="utf-8")
            with tempfile.TemporaryDirectory(prefix="mut11d-") as h:
                env["HOME"] = h
                r = subprocess.run(
                    [str(PY), "-m", "pytest", TEST, "-k", kexpr, "-q", "--tb=no"],
                    cwd=str(ROOT), env=env, capture_output=True, text=True, timeout=60,
                )
        finally:
            fpath.write_text(orig, encoding="utf-8")
        status = "KILLED" if r.returncode != 0 else "SURVIVED"
        killed += status == "KILLED"
        survived += status == "SURVIVED"
        summary = (r.stdout.strip().splitlines() or ["(no output)"])[-1]
        rows.append((mid, fpath.name, kexpr, status, summary))
        print(f"{mid:28s}  {status:8s}  {summary}", flush=True)

    md = [
        "# Mutant battery — inc11D (batch 2026-12-22-batch-01)",
        "",
        f"**Result: {killed}/{len(MUTANTS)} killed, {survived} survived.**",
        "",
        "| Mutant | File | Killer test | Status | Summary |",
        "|---|---|---|---|---|",
    ]
    for mid, fn, kexpr, st, summ in rows:
        md.append(f"| `{mid}` | `{fn}` | `{kexpr}` | **{st}** | `{summ}` |")
    out = Path(__file__).resolve().parent / "e4-mutants.md"
    out.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"TOTAL: {killed}/{len(MUTANTS)} killed -> {out}")
    return 1 if survived else 0


if __name__ == "__main__":
    raise SystemExit(run())
