#!/usr/bin/env python3
"""Mutant battery for dev-flow E4 negative controls (incT1, batch 2026-12-17-batch-01).

Adapted from mutant_runner_template.py for an increment whose product files are
three (models.py, modals.py, app.py) plus the unchanged seats the NCs name
(keymap.py, team_sync.py, views.py).  Each mutant entry names its product file;
anchors are validated against the pristine working-tree file before the battery
runs, and every mutant is applied to a scratch copy of the tree, never this
working tree.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/javierg/github/taskboard-wt/t1-mut")
PY = r"/home/javierg/github/taskboard/.venv/bin/python"
OUT = REPO / ".dev-flow/2026-12-17-batch-01/incT1/evidence/e4-incT1-mutants.txt"
SCRATCH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
    tempfile.mkdtemp(prefix="incT1-mut-"))
TREE = SCRATCH / "tree"

# (name, product_relpath, [(old, new), ...], pytest -k expression, test file)
MUTANTS = [
    # ---- HLR-5601..5608 ------------------------------------------------ #
    ("HLR-5601_NC_always-write-empty-tags", "taskboard/models.py", [(
        r'''            d.pop("tags", None)
            tags = project_tags(item)
            if tags:
                d["tags"] = list(tags)''',
        r'''            d.pop("tags", None)
            tags = project_tags(item)
            d["tags"] = list(tags)''',
    )], "test_TC_5901", "tests/test_project_tags.py"),

    ("HLR-5602_NC_keep-typed-case", "taskboard/models.py", [(
        r'''    text = text.lower()
    return text if _is_valid_tag(text) else None''',
        r'''    text = text
    return text if _is_valid_tag(text) else None''',
    )], "test_TC_5903", "tests/test_project_tags.py"),

    ("HLR-5603_NC_reader-raises-on-non-list", "taskboard/models.py", [(
        r'''    if not isinstance(value, list):
        return ()''',
        r'''    if not isinstance(value, list):
        return tuple(value)''',
    )], "test_TC_5908", "tests/test_project_tags.py"),

    ("HLR-5604_NC_count-archived-in-use", "taskboard/app.py", [(
        r'''            for p in projects:
                if getattr(p, "archived", False) is True:
                    continue
                add(project_tags(p))''',
        r'''            for p in projects:
                add(project_tags(p))''',
    ), (
        r'''            for p in projects:
                if not isinstance(p, dict) or p.get("archived") is True:
                    continue
                add(normalise_tags(p.get("tags")))''',
        r'''            for p in projects:
                if not isinstance(p, dict):
                    continue
                add(normalise_tags(p.get("tags")))''',
    )], "test_TC_5915", "tests/test_project_tags_app.py"),

    ("HLR-5605_NC_append-tags", "taskboard/modals.py", [(
        r'''            "tags": list(tags),''',
        r'''            "tags": list(project_tags(self.project)) + [
                t for t in tags if t not in project_tags(self.project)],''',
    )], "test_TC_5920", "tests/test_project_tags_app.py"),

    ("HLR-5606_NC_drop-invalid-and-dismiss", "taskboard/models.py", [(
        r'''        if tag is None:
            return ((), tag_refusal(token))''',
        r'''        if tag is None:
            continue''',
    )], "test_TC_5922", "tests/test_project_tags_app.py"),

    ("HLR-5607_NC_remap-p-key", "taskboard/keymap.py", [(
        r'''    Key("p", "p", "add_project", "New proj", group="misc", bar=False),''',
        r'''    Key("alt+g", "alt+g", "add_project", "Tags", group="misc", bar=False),''',
    )], "test_TC_5926", "tests/test_project_tags_app.py"),

    ("HLR-5608_NC_tags-inside-modal-grid", "taskboard/modals.py", [(
        r'''            yield Label(Text(tag_use_label(self.tags_in_use)), id="f-tags-label")
            yield Input(value=(", ".join(project_tags(p)) if p else ""),
                        placeholder="acme, lanzamiento", id="f-tags")
            with Grid(classes="modal-grid"):
                yield Label("Color")''',
        r'''            with Grid(classes="modal-grid"):
                yield Label(Text(tag_use_label(self.tags_in_use)), id="f-tags-label")
                yield Input(value=(", ".join(project_tags(p)) if p else ""),
                            placeholder="acme, lanzamiento", id="f-tags")
                yield Label("Color")''',
    )], "TC_5930 or TC_5931", "tests/test_project_tags_app.py"),

    # ---- LLR-5601 ------------------------------------------------------ #
    ("LLR-5601.1_NC_always-write-empty-tags", "taskboard/models.py", [(
        r'''            d.pop("tags", None)
            tags = project_tags(item)
            if tags:
                d["tags"] = list(tags)''',
        r'''            d.pop("tags", None)
            tags = project_tags(item)
            d["tags"] = list(tags)''',
    )], "test_TC_5901", "tests/test_project_tags.py"),

    ("LLR-5601.2_NC_resurrect-legacy-extra-tags", "taskboard/models.py", [(
        r'''        if hasattr(project, "tags"):
            return normalise_tags(getattr(project, "tags"))
        extra = getattr(project, "extra", None)
        if isinstance(extra, dict) and "tags" in extra:
            return normalise_tags(extra.get("tags"))''',
        r'''        extra = getattr(project, "extra", None)
        if isinstance(extra, dict) and "tags" in extra:
            return normalise_tags(extra.get("tags"))
        if hasattr(project, "tags"):
            return normalise_tags(getattr(project, "tags"))''',
    )], "test_TC_5902", "tests/test_project_tags.py"),

    # ---- LLR-5602 ------------------------------------------------------ #
    ("LLR-5602.1_NC_keep-case", "taskboard/models.py", [(
        r'''    text = text.lower()
    return text if _is_valid_tag(text) else None''',
        r'''    text = text
    return text if _is_valid_tag(text) else None''',
    )], "test_TC_5903", "tests/test_project_tags.py"),

    ("LLR-5602.2_NC_split-commas-only", "taskboard/models.py", [(
        r'''_TAG_SPLIT = re.compile(r"[,\s]+")''',
        r'''_TAG_SPLIT = re.compile(r",+")''',
    )], "test_TC_5904", "tests/test_project_tags.py"),

    ("LLR-5602.3_NC_allow-leading-hyphen", "taskboard/models.py", [(
        r'''    if kinds[0] != 1 or kinds[-1] != 1:''',
        r'''    if kinds[-1] != 1:''',
    )], "test_TC_5905", "tests/test_project_tags.py"),

    ("LLR-5602.4_NC_keep-last-occurrence", "taskboard/models.py", [(
        r'''            tag = normalise_tag_entry(token)
            if tag is None or tag in seen:
                continue
            seen.add(tag)
            tags.append(tag)''',
        r'''            tag = normalise_tag_entry(token)
            if tag is None:
                continue
            if tag in seen:
                tags.remove(tag)
            seen.add(tag)
            tags.append(tag)''',
    )], "test_TC_5906", "tests/test_project_tags.py"),

    ("LLR-5602.5_NC_keep-every-entry", "taskboard/models.py", [(
        r'''            if len(tags) >= TAGS_MAX:
                return tuple(tags)''',
        r'''            if len(tags) >= TAGS_MAX:
                pass''',
    )], "test_TC_5907", "tests/test_project_tags.py"),

    # ---- LLR-5603 ------------------------------------------------------ #
    ("LLR-5603.1_NC_iterate-non-list-as-list", "taskboard/models.py", [(
        r'''    if not isinstance(value, list):
        return ()''',
        r'''    if not isinstance(value, list):
        return tuple(value)''',
    )], "test_TC_5908", "tests/test_project_tags.py"),

    ("LLR-5603.2_NC_flatten-nested-list", "taskboard/models.py", [(
        r'''        if not isinstance(entry, str):
            continue''',
        r'''        if isinstance(entry, list):
            entry = " ".join(str(x) for x in entry)
        if not isinstance(entry, str):
            continue''',
    )], "test_TC_5909", "tests/test_project_tags.py"),

    ("LLR-5603.3_NC_keep-control-in-stored-tag", "taskboard/models.py", [(
        r'''    text = unicodedata.normalize("NFC", strip_controls(entry)).strip()''',
        r'''    text = unicodedata.normalize("NFC", entry).strip()''',
    )], "test_TC_5910", "tests/test_project_tags.py"),

    ("LLR-5603.4_NC_truncate-overlong", "taskboard/models.py", [(
        r'''    text = text.lower()
    return text if _is_valid_tag(text) else None''',
        r'''    text = text.lower()[:TAG_MAX_LEN]
    return text if _is_valid_tag(text) else None''',
    )], "test_TC_5911", "tests/test_project_tags.py"),

    ("LLR-5603.5_NC_no-cap-thousands", "taskboard/models.py", [(
        r'''            if len(tags) >= TAGS_MAX:
                return tuple(tags)''',
        r'''            if len(tags) >= TAGS_MAX:
                pass''',
    )], "test_TC_5912", "tests/test_project_tags.py"),

    ("LLR-5603.6_NC_team-sync-copies-tags-raw", "taskboard/models.py", [(
        r'''            tags=list(normalise_tags(d.get("tags"))),''',
        r'''            tags=list(d.get("tags")) if isinstance(d.get("tags"), list) else [],''',
    ), (
        r'''            return normalise_tags(getattr(project, "tags"))''',
        r'''            return tuple(getattr(project, "tags"))''',
    )], "test_TC_5913", "tests/test_project_tags.py"),

    ("LLR-5603.7_NC_sync-overwrites-existing-tags", "taskboard/team_sync.py", [(
        r'''                for key in ("name", "color", "status", "start_date", "due_date"):''',
        r'''                for key in ("name", "color", "status", "start_date", "due_date", "tags"):''',
    )], "test_TC_5932", "tests/test_project_tags.py"),

    ("LLR-5603.8_NC_reader-raises-on-hostile-sync", "taskboard/models.py", [(
        r'''    if not isinstance(value, list):
        return ()''',
        r'''    if not isinstance(value, list):
        raise TypeError("tags must be a list")''',
    )], "test_TC_5933", "tests/test_project_tags.py"),

    # ---- LLR-5604 ------------------------------------------------------ #
    ("LLR-5604.1_NC_prefill-raw-stored-strings", "taskboard/models.py", [(
        r'''    text = text.lower()
    return text if _is_valid_tag(text) else None''',
        r'''    text = text
    return text if _is_valid_tag(text) else None''',
    )], "test_TC_5914", "tests/test_project_tags_app.py"),

    ("LLR-5604.2_NC_count-archived-projects", "taskboard/app.py", [(
        r'''            for p in projects:
                if getattr(p, "archived", False) is True:
                    continue
                add(project_tags(p))''',
        r'''            for p in projects:
                add(project_tags(p))''',
    ), (
        r'''            for p in projects:
                if not isinstance(p, dict) or p.get("archived") is True:
                    continue
                add(normalise_tags(p.get("tags")))''',
        r'''            for p in projects:
                if not isinstance(p, dict):
                    continue
                add(normalise_tags(p.get("tags")))''',
    )], "test_TC_5915", "tests/test_project_tags_app.py"),

    ("LLR-5604.3_NC_sidecar-in-peeked-folder", "taskboard/app.py", [(
        r'''            try:
                raw = json.loads(Path(e.path).read_text(encoding="utf-8"))
            except (OSError, ValueError, RecursionError):
                continue''',
        r'''            try:
                raw = json.loads(Path(e.path).read_text(encoding="utf-8"))
                Path(str(e.path) + ".corrupt").write_text("mutant", encoding="utf-8")
            except (OSError, ValueError, RecursionError):
                continue''',
    )], "test_TC_5916", "tests/test_project_tags_app.py"),

    ("LLR-5604.4_NC_board-load-without-catch", "taskboard/app.py", [(
        r'''            try:
                raw = json.loads(Path(e.path).read_text(encoding="utf-8"))
            except (OSError, ValueError, RecursionError):
                continue''',
        r'''            loaded = Board.load(Path(e.path))
            raw = json.loads(Path(e.path).read_text(encoding="utf-8"))''',
    )], "test_TC_5917", "tests/test_project_tags_app.py"),

    ("LLR-5604.5_NC_label-default-width-auto", "taskboard/modals.py", [(
        r'''    DEFAULT_CSS = """
    #f-tags-label { width: 100%; height: auto; }
    """''',
        r'''    DEFAULT_CSS = """
    #f-tags-label { width: auto; height: auto; }
    """''',
    )], "test_TC_5918", "tests/test_project_tags_app.py"),

    # ---- LLR-5605 ------------------------------------------------------ #
    ("LLR-5605.1_NC_save-typed-text-raw", "taskboard/modals.py", [(
        r'''            "tags": list(tags),''',
        r'''            "tags": [t.strip() for t in tags_field.value.split(",") if t.strip()],''',
    )], "test_TC_5919", "tests/test_project_tags_app.py"),

    ("LLR-5605.2_NC_append-tags-to-old", "taskboard/modals.py", [(
        r'''            "tags": list(tags),''',
        r'''            "tags": list(project_tags(self.project)) + [
                t for t in tags if t not in project_tags(self.project)],''',
    )], "test_TC_5920", "tests/test_project_tags_app.py"),

    ("LLR-5605.3_NC_escape-saves", "taskboard/modals.py", [(
        r'''    def action_cancel(self) -> None:
        self.dismiss(None)

    def _val(self, wid: str) -> str:
        return str(self.query_one(f"#{wid}").value).strip()''',
        r'''    def action_cancel(self) -> None:
        self._save()

    def _val(self, wid: str) -> str:
        return str(self.query_one(f"#{wid}").value).strip()''',
    )], "test_TC_5921", "tests/test_project_tags_app.py"),

    # ---- LLR-5606 ------------------------------------------------------ #
    ("LLR-5606.1_NC_drop-invalid-entry", "taskboard/models.py", [(
        r'''        if tag is None:
            return ((), tag_refusal(token))''',
        r'''        if tag is None:
            continue''',
    )], "test_TC_5922", "tests/test_project_tags_app.py"),

    ("LLR-5606.2_NC_keep-first-eight-and-dismiss", "taskboard/models.py", [(
        r'''    if len(tags) > TAGS_MAX:
        return ((), _TAGS_TOO_MANY)
    return (tuple(tags), None)''',
        r'''    return (tuple(tags[:TAGS_MAX]), None)''',
    )], "test_TC_5923", "tests/test_project_tags_app.py"),

    ("LLR-5606.3_NC_keep-control-bytes", "taskboard/models.py", [(
        r'''    text = unicodedata.normalize("NFC", strip_controls(entry)).strip()''',
        r'''    text = unicodedata.normalize("NFC", entry).strip()''',
    ), (
        r'''    cleaned = unicodedata.normalize("NFC", strip_controls(text))''',
        r'''    cleaned = unicodedata.normalize("NFC", text)''',
    )], "test_TC_5924", "tests/test_project_tags_app.py"),

    ("LLR-5606.4_NC_apply-tags-before-dates", "taskboard/modals.py", [(
        r'''    def _save(self) -> None:
        dates = self._read_dates()
        if dates is None:      # a refused date: the dialog stays open, nothing saved
            return
        start_date, due_date = dates
        tags_field = self.query_one("#f-tags", Input)''',
        r'''    def _save(self) -> None:
        dates = self._read_dates()
        if dates is None:      # mutant: apply tags before validating the dates
            self.dismiss({"name": self._val("f-name") or "Untitled",
                          "color": self._val("f-color"),
                          "status": self._val("f-status"),
                          "pinned": bool(self.query_one("#f-pinned", Checkbox).value),
                          "tags": list(parse_tag_field(
                              self.query_one("#f-tags", Input).value)[0])})
            return
        start_date, due_date = dates
        tags_field = self.query_one("#f-tags", Input)''',
    )], "test_TC_5925", "tests/test_project_tags_app.py"),

    ("LLR-5606.5_NC_apply-date-before-tags", "taskboard/modals.py", [(
        r'''        tags, notice = parse_tag_field(tags_field.value)
        if notice is not None:
            self.notify(notice, severity="warning", markup=False)
            tags_field.focus()
            return''',
        r'''        tags, notice = parse_tag_field(tags_field.value)
        if notice is not None:
            self.notify(notice, severity="warning", markup=False)
            self.dismiss({"name": self._val("f-name") or "Untitled",
                          "color": self._val("f-color"),
                          "status": self._val("f-status"),
                          "pinned": bool(self.query_one("#f-pinned", Checkbox).value),
                          "start_date": start_date, "due_date": due_date,
                          "date_links": self._val("f-date-links"),
                          "country": country_code(self._val("f-team")),
                          "tags": list(project_tags(self.project)) if self.project else []})
            return''',
    )], "test_TC_5934", "tests/test_project_tags_app.py"),

    # ---- LLR-5607 ------------------------------------------------------ #
    ("LLR-5607.1_NC_remap-P-key", "taskboard/keymap.py", [(
        r'''    Key("P", "P", "manage_projects", "Projects", group="misc", bar=False),''',
        r'''    Key("alt+g", "alt+g", "manage_projects", "Tags", group="misc", bar=False),''',
    )], "test_TC_5926", "tests/test_project_tags_app.py"),

    ("LLR-5607.2_NC_reject-non-ascii", "taskboard/models.py", [(
        r'''    cat = unicodedata.category(ch)
    if cat.startswith("L") or cat == "Nd":
        return 1''',
        r'''    cat = unicodedata.category(ch)
    if ch.isascii() and (cat.startswith("L") or cat == "Nd"):
        return 1''',
    )], "TC_5927", "tests/test_project_tags_app.py"),

    ("LLR-5607.3_NC_add-tags-keymap-binding", "taskboard/keymap.py", [(
        r'''    Key("p", "p", "add_project", "New proj", group="misc", bar=False),''',
        r'''    Key("p", "p", "add_project", "New proj", group="misc", bar=False),
    Key("t", "t", "tags_manager", "Tags", group="misc", bar=False),''',
    )], "test_TC_5928", "tests/test_project_tags.py"),

    ("LLR-5607.4_NC_skip-tags-in-tab-order", "taskboard/modals.py", [(
        r'''            yield Input(value=(", ".join(project_tags(p)) if p else ""),
                        placeholder="acme, lanzamiento", id="f-tags")''',
        r'''            yield Input(value=(", ".join(project_tags(p)) if p else ""),
                        placeholder="acme, lanzamiento", id="f-tags", disabled=True)''',
    )], "test_TC_5935", "tests/test_project_tags_app.py"),

    ("LLR-5607.5_NC_change-key-line-word", "taskboard/modals.py", [(
        r'''            yield Label(key_line([("alt+s", "save"), ("alt+t", "start"), ("alt+d", "due"),''',
        r'''            yield Label(key_line([("alt+s", "save"), ("alt+t", "start"), ("alt+d", "when"),''',
    )], "test_TC_5936", "tests/test_project_tags_app.py"),

    # ---- LLR-5608 ------------------------------------------------------ #
    ("LLR-5608.1_NC_paint-tag-on-kanban", "taskboard/views.py", [(
        r'''        r1, r2 = kanban_card(t, board, wc, t.id == selected_id, today=today,
                             marks=marks, tag=tag)
        rows += [(r1, t.id), (r2, None)]''',
        r'''        r1, r2 = kanban_card(t, board, wc, t.id == selected_id, today=today,
                             marks=marks, tag=tag)
        proj = board.project_by_id(t.project_id)
        if proj is not None and getattr(proj, "tags", None):
            r1 = r1 + " #" + proj.tags[0]
        rows += [(r1, t.id), (r2, None)]''',
    )], "test_TC_5929", "tests/test_project_tags.py"),

    ("LLR-5608.2_NC_tags-inside-modal-grid", "taskboard/modals.py", [(
        r'''            yield Label(Text(tag_use_label(self.tags_in_use)), id="f-tags-label")
            yield Input(value=(", ".join(project_tags(p)) if p else ""),
                        placeholder="acme, lanzamiento", id="f-tags")
            with Grid(classes="modal-grid"):
                yield Label("Color")''',
        r'''            with Grid(classes="modal-grid"):
                yield Label(Text(tag_use_label(self.tags_in_use)), id="f-tags-label")
                yield Input(value=(", ".join(project_tags(p)) if p else ""),
                            placeholder="acme, lanzamiento", id="f-tags")
                yield Label("Color")''',
    )], "test_TC_5930", "tests/test_project_tags_app.py"),

    ("LLR-5608.3_NC_rewrite-peeked-board", "taskboard/app.py", [(
        r'''            try:
                raw = json.loads(Path(e.path).read_text(encoding="utf-8"))
            except (OSError, ValueError, RecursionError):
                continue''',
        r'''            try:
                raw = json.loads(Path(e.path).read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    Path(e.path).write_text(json.dumps(raw), encoding="utf-8")
            except (OSError, ValueError, RecursionError):
                continue''',
    )], "test_TC_5931", "tests/test_project_tags_app.py"),
]


class AnchorMissing(Exception):
    pass


def validate_anchors() -> list[str]:
    texts: dict[str, str] = {}
    missing = []
    for name, product, replacements, _k, _tf in MUTANTS:
        if product not in texts:
            texts[product] = (REPO / product).read_text(encoding="utf-8")
        text = texts[product]
        for old, _new in replacements:
            count = text.count(old)
            if count != 1:
                missing.append(f"{name} [{product}]: count={count} {old[:60]!r}")
    return missing


def prepare_tree() -> None:
    if TREE.exists():
        shutil.rmtree(TREE)
    TREE.mkdir(parents=True)
    for name in ("taskboard", "tests"):
        shutil.copytree(
            REPO / name, TREE / name,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    shutil.copytree(
        REPO / ".dev-flow" / "2026-12-17-batch-01" / "incT1" / "examples",
        TREE / ".dev-flow" / "2026-12-17-batch-01" / "incT1" / "examples",
    )
    shutil.copy2(REPO / "pyproject.toml", TREE / "pyproject.toml")


def run_pytest(k: str, testfile: str, timeout: int = 600) -> tuple[int, str]:
    proc = subprocess.run(
        [PY, "-m", "pytest", "-p", "no:cacheprovider", "-q", testfile, "-k", k],
        cwd=TREE, capture_output=True, text=True, encoding="utf-8",
        errors="replace", timeout=timeout,
    )
    tail = "\n".join(proc.stdout.strip().splitlines()[-3:])
    return proc.returncode, tail


def main() -> int:
    missing = validate_anchors()
    if missing:
        print("ANCHOR-MISSING before battery (fix and rerun):")
        for line in missing:
            print("  ", line)
        return 2
    prepare_tree()
    pristine: dict[str, str] = {}
    for _name, product, _r, _k, _tf in MUTANTS:
        if product not in pristine:
            pristine[product] = (TREE / product).read_text(encoding="utf-8")
    lines = [f"mutant-run: {len(MUTANTS)} mutants from the planned E1 "
             "negative controls", ""]
    for name, product, replacements, k, testfile in MUTANTS:
        source = TREE / product
        text = pristine[product]
        for old, new in replacements:
            text = text.replace(old, new, 1)
        source.write_text(text, encoding="utf-8")
        try:
            code, tail = run_pytest(k, testfile)
        except subprocess.TimeoutExpired:
            lines.append(f"{name}: TIMEOUT (needs ruling)")
            source.write_text(pristine[product], encoding="utf-8")
            continue
        verdict = "KILLED" if code != 0 else "SURVIVED"
        lines.append(f"{name}: {verdict} (exit {code}) target -k {k}")
        for tail_line in tail.splitlines():
            lines.append(f"    {tail_line}")
        lines.append("")
        source.write_text(pristine[product], encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"TRANSCRIPT {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
