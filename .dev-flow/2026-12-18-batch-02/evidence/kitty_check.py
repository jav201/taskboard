"""The real-terminal alignment check for batch 2026-12-18-batch-02 (batch 9), in kitty.

Batch 8's check (`2026-12-18-batch-01/evidence/kitty_check.py`), run on batch 9's scenes: the
palette searched in Spanish and its refusal, the `?` legend at 80x24, the 80x24 Plan fix, the
tray and the stage gantt in working days, and the postmortem view (top, sections, open project,
the 50-row cap, its `?` window). No screenshot is taken.

Per run: a fresh fixture in a NEW temporary HOME (`capture_batch9.py --write-home DIR plan|pm`,
the fixture the headless captures use), then a NEW kitty OS window started MINIMIZED, with
remote control on its own unix socket in /tmp, running the app from this worktree with `HOME`
set to that folder. One change from batch 8: the app is started through
`capture_batch9.py --run-app`, which does what `python -m taskboard` does with no argument
(`__main__.main` → `open_app(None).run()`) with the day pinned to Friday 2026-12-18 (the wall
clock's time of day kept) and the clipboard stubbed. Batch 8's runs fell on the captures' own
day; this check runs on 2026-12-19, and an unpinned app would paint another today (another
`today` column, other "to today" numbers), so no row could be compared.

It is driven with `kitty @ send-text` / `send-key`; kitty's own cell grid is read with
`kitty @ get-text --extent screen` (and `--ansi`, kept for the colours). The app is then quit
(`esc` over the palette and the Plan, `q`, `y` when the quit question asks) and, if the window
is still there, `kitty @ close-window` closes it. Only the kitty processes this script started
are ever stopped.

The comparison, per run, against the headless frame of the same scene and size
(`captures/<scene>-<W>x<H>.txt`):
- every row, after masking clock times (`HH:MM[:SS]`: the headless clock is frozen at 09:05,
  kitty's is the wall clock);
- the cell column of every occurrence of the watched glyphs: the app's column from
  `rich.cells.cell_len` (what Textual lays out with), kitty's from kitty's OWN width function
  (`kitty.fast_data_types.wcswidth`, through `kitty +runpy`), so a glyph kitty drew wider or
  narrower than the app counted would move every later glyph of its row;
- every distinct character of both grids: its width in the app and in kitty.

    PYTHONDONTWRITEBYTECODE=1 python .dev-flow/2026-12-18-batch-02/evidence/kitty_check.py
    ... kitty_check.py --compare-only      # recompute compare.json from the saved grids
    KCAP_ONLY=pm-top-196x62,... restricts the runs.
Writes `evidence/kitty/<scene>-<W>x<H>.kitty.txt` / `.kitty.ansi` and `evidence/kitty/compare.json`.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

EVID = Path(__file__).resolve().parent
ROOT = EVID.parents[2]
PY = sys.executable
CAPS = EVID / "captures"
OUT = EVID / "kitty"
CAPTURE = EVID / "capture_batch9.py"
FONT_SIZE = os.environ.get("KCAP_FONT_SIZE", "7")     # small enough for 196x62 on screen
WATCH = "┆┊╎┃┣┫▲▼~↵·╍━┄●▸◂◇◆✓!│─╌┅┤╶╴▶▽+•█"
TIME = re.compile(r"\b\d{2}:\d{2}(?::\d{2})?\b")


# --- one kitty window -----------------------------------------------------------
class Kitty:
    def __init__(self, tag: str, w: int, h: int, fixture: str):
        self.w, self.h = w, h
        self.home = tempfile.mkdtemp(prefix="kcap9-home-")
        env = {**os.environ, "HOME": self.home, "PYTHONDONTWRITEBYTECODE": "1"}
        subprocess.run([PY, str(CAPTURE), "--write-home", self.home, fixture],
                       env=env, cwd=ROOT, check=True, capture_output=True)
        self.sock = f"/tmp/kcap9-{os.getpid()}-{tag}"
        self.log = open(OUT / f"{tag}.kitty.log", "w")
        self.proc = subprocess.Popen(
            ["kitty", "--start-as", "minimized",
             "-o", "allow_remote_control=socket-only", "--listen-on", f"unix:{self.sock}",
             "-o", f"initial_window_width={w}c", "-o", f"initial_window_height={h}c",
             "-o", "remember_window_size=no", "-o", f"font_size={FONT_SIZE}",
             "--directory", str(ROOT),
             "-e", "env", f"HOME={self.home}", "PYTHONDONTWRITEBYTECODE=1", PY, str(CAPTURE),
             "--run-app"],
            stdout=self.log, stderr=subprocess.STDOUT)
        for _ in range(100):
            if Path(self.sock).exists():
                break
            time.sleep(0.1)
        else:
            raise RuntimeError(f"kitty never opened its socket {self.sock}")

    def at(self, *args: str, check: bool = True) -> str:
        r = subprocess.run(["kitty", "@", "--to", f"unix:{self.sock}", *args],
                           capture_output=True, text=True, timeout=15)
        if check and r.returncode != 0:
            raise RuntimeError(f"kitty @ {args[0]} failed: {r.stderr.strip()}")
        return r.stdout

    def grid(self) -> tuple[int, int]:
        data = json.loads(self.at("ls"))
        win = data[0]["tabs"][0]["windows"][0]
        return win["columns"], win["lines"]

    def screen(self, ansi: bool = False) -> str:
        args = ["get-text", "--extent", "screen"] + (["--ansi"] if ansi else [])
        return self.at(*args)

    def rows(self) -> list[str]:
        return self.screen().split("\n")

    def text(self, s: str) -> None:
        """Typed text; `\\n` is sent as `\\r` (the Enter key); kitty reads Python escapes."""
        assert "\\" not in s
        self.at("send-text", "--", s.replace("\n", "\\r"))

    def key(self, *keys: str) -> None:
        self.at("send-key", *keys)

    def wait_for(self, needle: str, timeout: float = 20, gone: bool = False) -> str:
        end = time.time() + timeout
        while time.time() < end:
            scr = self.screen()
            if (needle in scr) != gone:
                return scr
            time.sleep(0.25)
        raise AssertionError(f"{'still' if gone else 'never'} on kitty's screen: {needle!r}\n"
                             + self.screen())

    def close(self) -> str:
        """Quit the app as the owner does; close the window if it is still there."""
        steps = []
        for _ in range(6):                  # `q` closes a modal first, then quits
            if self.proc.poll() is not None:
                break
            try:
                scr = self.screen()
                if "quit anyway?" in scr:
                    self.text("y")
                    steps.append("y (quit question)")
                elif "◆ PLAN ·" in scr or "🔎" in scr:   # typed text there: esc first
                    self.key("escape")
                    steps.append("esc")
                else:
                    self.text("q")
                    steps.append("q")
            except (RuntimeError, subprocess.TimeoutExpired):
                break
            time.sleep(1.2)
        how = ", ".join(steps) or "-"
        try:
            self.proc.wait(8)
        except subprocess.TimeoutExpired:
            how += " + close-window"
            self.at("close-window", check=False)
            try:
                self.proc.wait(8)
            except subprocess.TimeoutExpired:
                how += " + terminate (own process)"
                self.proc.terminate()
                self.proc.wait(8)
        self.log.close()
        if Path(self.log.name).stat().st_size == 0:     # kitty printed nothing
            Path(self.log.name).unlink()
        shutil.rmtree(self.home, ignore_errors=True)
        return how


# --- the scenes' keys (as `capture_batch9.py` presses them) -------------------------
PLAN = json.loads((ROOT / ".dev-flow" / "2026-12-18-batch-01" / "incP2" / "examples"
                   / "examples.json").read_text(encoding="utf-8"))["scenarios"]


def start(k: Kitty) -> None:
    """The boards home (if shown) closes with esc; `4`; the start's toast rows end."""
    end = time.time() + 25
    while time.time() < end:
        scr = k.screen()
        if "◆ TASKBOARD  boards" in scr or "KANBAN" in scr or " Desarrollo " in scr:
            break
        time.sleep(0.25)
    if "◆ TASKBOARD  boards" in k.screen():
        k.key("escape")
        k.wait_for("◆ TASKBOARD  boards", gone=True)
    time.sleep(0.8)
    k.text("4")
    k.wait_for("KANBAN")
    end = time.time() + 30
    while time.time() < end and "▌" in k.rows()[k.h - 3]:
        time.sleep(0.25)
    assert "▌" not in k.rows()[k.h - 3], k.rows()[k.h - 3]
    time.sleep(0.3)


def focus(k: Kitty, name: str) -> None:
    for _ in range(12):
        if re.search(rf"focus(ed)?: {re.escape(name)}\b", k.rows()[0]):
            return
        k.text("F")
        time.sleep(0.6)
    raise AssertionError(f"F never focused {name}")


def palette(k: Kitty, query: str, hit: str) -> None:
    k.key("ctrl+p")
    k.wait_for("🔎")
    time.sleep(0.4)
    k.text(query)
    k.wait_for(hit)
    time.sleep(1.2)


def type_plan(k: Kitty, text: str) -> None:
    k.text(text)
    k.wait_for(text.split("\n")[-1])
    time.sleep(1.5)                                     # past the 120 ms idle preview


def palette_nuevo(k):
    palette(k, "nuevo proyecto", "Q  New project")


def palette_avisos(k):
    palette(k, "avisos", "y  Notices")


def palette_postmortem(k):
    palette(k, "postmortem", "works in Gantt, Kanban or the P list")


def palette_refusal(k):
    k.text("2")
    k.wait_for("AGENDA")
    time.sleep(0.6)
    palette(k, "postmortem", "works in Gantt, Kanban or the P list")
    k.key("enter")
    k.wait_for("🔎", gone=True)
    k.wait_for("! Palette: Postmortem works in")
    time.sleep(0.5)


def help_legend(k):
    k.text("?")
    k.wait_for("y Notices")
    time.sleep(0.6)


def plan_one_cell(k):
    focus(k, "Portal Globex")
    k.text("p")
    k.wait_for("◆ PLAN · Portal Globex")
    time.sleep(0.5)
    type_plan(k, PLAN["typed"]["text"] + "\n  - Aviso")


def tray_wd(k):
    k.text("y")
    k.wait_for("NOTICES")
    time.sleep(0.8)


def stage_gantt_wd(k):
    k.text("3")
    k.wait_for("GANTT")
    time.sleep(0.6)
    focus(k, "Portal Acme")
    k.wait_for("OPEN ROADBLOCKS")
    time.sleep(0.8)


def open_pm(k, name: str) -> None:
    focus(k, name)
    k.text("r")
    k.wait_for(f"◆ POSTMORTEM · {name}")
    time.sleep(0.8)


def tabs(k, n: int) -> None:
    for _ in range(n):
        k.key("tab")
        time.sleep(0.4)
    time.sleep(0.6)


def pm_top(k):
    open_pm(k, "Portal Acme")


def pm_roadblocks(k):
    open_pm(k, "Portal Acme")
    tabs(k, 1)


def pm_slips(k):
    open_pm(k, "Portal Acme")
    tabs(k, 5)


def pm_lead(k):
    open_pm(k, "Portal Acme")
    tabs(k, 6)


def pm_open(k):
    open_pm(k, "Sitio Initech")


def pm_row_cap(k):
    """As the capture: `⇥`, then `j` until the "more" row is on screen."""
    open_pm(k, "Migración ERP")
    tabs(k, 1)
    more = "… 14 more roadblocks — H writes them all"
    for _ in range(60):
        if more in k.screen():
            break
        k.text("j")
        time.sleep(0.35)
    k.wait_for(more)
    time.sleep(0.6)


def pm_keys(k):
    open_pm(k, "Portal Acme")
    k.text("?")
    k.wait_for("POSTMORTEM KEYS")
    time.sleep(0.6)


RUNS = [  # (scene, size, fixture, steps)
    ("palette-nuevo-proyecto", (196, 62), "pm", palette_nuevo),
    ("palette-avisos", (194, 29), "pm", palette_avisos),
    ("palette-postmortem", (196, 62), "pm", palette_postmortem),
    ("palette-postmortem", (80, 24), "pm", palette_postmortem),
    ("palette-refusal", (196, 62), "pm", palette_refusal),
    ("palette-refusal", (80, 24), "pm", palette_refusal),
    ("help-legend", (80, 24), "pm", help_legend),
    ("plan-one-cell", (80, 24), "plan", plan_one_cell),
    ("tray-wd-silent", (80, 24), "plan", tray_wd),
    ("stage-gantt-wd", (196, 62), "plan", stage_gantt_wd),
    ("stage-gantt-wd", (80, 24), "plan", stage_gantt_wd),
    ("pm-top", (196, 62), "pm", pm_top),
    ("pm-top", (194, 29), "pm", pm_top),
    ("pm-top", (80, 24), "pm", pm_top),
    ("pm-roadblocks", (194, 29), "pm", pm_roadblocks),
    ("pm-slips", (80, 24), "pm", pm_slips),
    ("pm-lead-times", (194, 29), "pm", pm_lead),
    ("pm-open", (196, 62), "pm", pm_open),
    ("pm-open", (80, 24), "pm", pm_open),
    ("pm-row-cap", (196, 62), "pm", pm_row_cap),
    ("pm-row-cap", (80, 24), "pm", pm_row_cap),
    ("pm-keys", (196, 62), "pm", pm_keys),
]


# --- comparing (batch 8's) ------------------------------------------------------------
def kitty_widths(chars: set[str]) -> dict[str, int]:
    src = Path(tempfile.mkstemp(prefix="kcap9-chars-", suffix=".json")[1])
    src.write_text(json.dumps(sorted(chars)), encoding="utf-8")
    code = ("import json,sys; from kitty.fast_data_types import wcswidth; "
            f"c=json.load(open({str(src)!r},encoding='utf-8')); "
            "print(json.dumps({x: wcswidth(x) for x in c}))")
    r = subprocess.run(["kitty", "+runpy", code], capture_output=True, text=True, check=True)
    src.unlink()
    return json.loads(r.stdout)


def app_width(ch: str) -> int:
    from rich.cells import cell_len
    return cell_len(ch)


def columns(row: str, width) -> list[tuple[str, int]]:
    out, col = [], 0
    for ch in row:
        if ch in WATCH:
            out.append((ch, col))
        col += width(ch)
    return out


def compare(head: list[str], kit: list[str], kw: dict[str, int]) -> dict:
    n = max(len(head), len(kit))
    head = head + [""] * (n - len(head))
    kit = kit + [""] * (n - len(kit))
    differing, glyphs, moved, raw_equal = [], 0, [], 0
    for i, (a, b) in enumerate(zip(head, kit)):
        raw_equal += a.rstrip() == b.rstrip()
        ma, mb = TIME.sub("##:##", a.rstrip()), TIME.sub("##:##", b.rstrip())
        if ma != mb:
            differing.append({"row": i, "headless": a.rstrip(), "kitty": b.rstrip()})
        ca = columns(a, app_width)
        cb = columns(b, lambda ch: kw.get(ch, 1))
        glyphs += len(ca)
        if ca != cb and ma == mb:
            moved.append({"row": i, "headless": ca, "kitty": cb})
    return {"rows": n, "rows_equal": n - len(differing), "rows_equal_unmasked": raw_equal,
            "differing": differing, "watched_glyphs": glyphs, "moved_in_equal_rows": moved}


def controls(frames: dict, kw: dict) -> dict:
    """The comparison can fail: (a) another scene's headless frame differs from this kitty grid;
    (b) a terminal that drew `┣` two cells wide would move the glyphs after it."""
    out = {}
    if "pm-top-196x62" in frames:
        head = (CAPS / "pm-open-196x62.txt").read_text(encoding="utf-8").split("\n")
        r = compare(head, frames["pm-top-196x62"].rstrip("\n").split("\n"), kw)
        out["cross_scene"] = {"headless": "pm-open-196x62", "kitty": "pm-top-196x62",
                              "rows_differing": len(r["differing"])}
        head = (CAPS / "pm-top-196x62.txt").read_text(encoding="utf-8").split("\n")
        r = compare(head, frames["pm-top-196x62"].rstrip("\n").split("\n"), {**kw, "┣": 2})
        out["simulated_wide_bar_start"] = {"scene": "pm-top-196x62",
                                           "rows_with_moved_glyphs": len(r["moved_in_equal_rows"])}
    if "palette-postmortem-80x24" in frames:
        head = (CAPS / "palette-avisos-80x24.txt").read_text(encoding="utf-8").split("\n")
        r = compare(head, frames["palette-postmortem-80x24"].rstrip("\n").split("\n"), kw)
        out["cross_scene_palette"] = {"headless": "palette-avisos-80x24",
                                      "kitty": "palette-postmortem-80x24",
                                      "rows_differing": len(r["differing"])}
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    results, frames = [], {}
    only = set(filter(None, os.environ.get("KCAP_ONLY", "").split(",")))
    if "--compare-only" in sys.argv:        # recompute from the grids a full run saved
        prev = json.loads((OUT / "compare.json").read_text(encoding="utf-8"))["results"]
        for res in prev:
            tag = f"{res['scene']}-{res['size']}"
            if (OUT / f"{tag}.kitty.txt").exists():
                frames[tag] = (OUT / f"{tag}.kitty.txt").read_text(encoding="utf-8")
            results.append({k: res[k] for k in ("scene", "size", "kitty_grid", "closed_by",
                                                "skipped", "error") if k in res})
    for scene, (w, h), fixture, steps in ([] if "--compare-only" in sys.argv else RUNS):
        tag = f"{scene}-{w}x{h}"
        if only and tag not in only:
            continue
        k = Kitty(tag, w, h, fixture)
        res = {"scene": scene, "size": f"{w}x{h}"}
        try:
            got = k.grid()
            if got != (w, h):
                k.at("resize-os-window", "--unit", "cells", "--width", str(w),
                     "--height", str(h), check=False)
                time.sleep(1.0)
                got = k.grid()
            res["kitty_grid"] = f"{got[0]}x{got[1]}"
            if got != (w, h):
                res["skipped"] = f"kitty's grid is {got[0]}x{got[1]}, not {w}x{h}"
                continue
            start(k)
            steps(k)
            text, ansi = k.screen(), k.screen(ansi=True)
            (OUT / f"{tag}.kitty.txt").write_text(text, encoding="utf-8")
            (OUT / f"{tag}.kitty.ansi").write_text(ansi, encoding="utf-8")
            frames[tag] = text
            print("read", tag, flush=True)
        except Exception as exc:                            # recorded, never hidden
            res["error"] = f"{type(exc).__name__}: {exc}"[:2000]
            print("ERROR", tag, res["error"][:300], flush=True)
        finally:
            res["closed_by"] = k.close()
            results.append(res)
    chars = set()
    for tag, text in frames.items():
        chars |= set(text)
        if (CAPS / f"{tag}.txt").exists():
            chars |= set((CAPS / f"{tag}.txt").read_text(encoding="utf-8"))
    chars -= {"\n"}
    kw = kitty_widths(chars)
    widths = {c: {"app": app_width(c), "kitty": kw[c]} for c in sorted(chars) if ord(c) > 0x7E}
    for res in results:
        tag = f"{res['scene']}-{res['size']}"
        if tag in frames and (CAPS / f"{tag}.txt").exists():
            head = (CAPS / f"{tag}.txt").read_text(encoding="utf-8").rstrip("\n").split("\n")
            kit = frames[tag].rstrip("\n").split("\n")
            res.update(compare(head, kit, kw))
            width = int(res["size"].split("x")[0])
            res["kitty_rows_full_width"] = sum(
                sum(kw.get(c, 1) for c in r) == width for r in kit if r)
            res["kitty_rows_written"] = sum(1 for r in kit if r)
    tally = {g: {"app_width": app_width(g), "kitty_width": kw.get(g, 1), "occurrences": 0,
                 "same_column": 0} for g in WATCH}
    for tag, text in frames.items():
        if not (CAPS / f"{tag}.txt").exists():
            continue
        head = (CAPS / f"{tag}.txt").read_text(encoding="utf-8").split("\n")
        for a, b in zip(head, text.split("\n")):
            ca, cb = columns(a, app_width), columns(b, lambda ch: kw.get(ch, 1))
            for g, col in cb:
                tally[g]["occurrences"] += 1
                tally[g]["same_column"] += (g, col) in ca
    out = {"font_size": FONT_SIZE, "glyph_tally": tally,
           "kitty": subprocess.run(["kitty", "--version"], capture_output=True,
                                   text=True).stdout.strip(),
           "results": results, "widths": widths,
           "width_mismatches": {c: v for c, v in widths.items() if v["app"] != v["kitty"]},
           "controls": controls(frames, kw)}
    (OUT / "compare.json").write_text(json.dumps(out, indent=1, ensure_ascii=False),
                                      encoding="utf-8")
    for res in results:
        print(res["scene"], res["size"], res.get("kitty_grid"), res.get("skipped", ""),
              res.get("error", "")[:80],
              f"rows {res.get('rows_equal')}/{res.get('rows')} (unmasked "
              f"{res.get('rows_equal_unmasked')})",
              f"full-width {res.get('kitty_rows_full_width')}/{res.get('kitty_rows_written')}",
              f"glyphs {res.get('watched_glyphs')}", f"moved {len(res.get('moved_in_equal_rows', []))}",
              "closed:", res["closed_by"])
    print("width mismatches:", out["width_mismatches"] or "none")
    print("controls:", out["controls"])


if __name__ == "__main__":
    main()
