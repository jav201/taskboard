"""The real-terminal alignment check for batch 2026-12-18-batch-01 (batch 8), in kitty.

The owner's worry: «Vi que algunos screenshots aparecen desalineados los caracteres y mapas...
esto espero sea sólo de la terminal utilizada para los screenshots y no un problema de la
aplicación en sí misma.» This script answers it on a real terminal grid, with no screenshot.

Per scene: a fresh fixture in a NEW temporary HOME (`capture_batch8.py --write-home`, the same
fixture the headless captures use), then a NEW kitty OS window started MINIMIZED, with remote
control on its own unix socket in /tmp, running `python -m taskboard` (what `taskboard` runs,
`taskboard/__main__.py`) from this worktree with `HOME` set to that folder. It is driven with
`kitty @ send-text` / `send-key`; kitty's own cell grid is read with
`kitty @ get-text --extent screen` (and `--ansi`, kept for the colours). The app is then quit
(`q`, and `y` when the quit question asks) and, if the window is still there,
`kitty @ close-window` closes it. Only the kitty processes this script started are ever stopped.

The comparison, per scene, against the headless frame of the same scene and size
(`captures/<scene>-<W>x<H>.txt`):
- every row, after masking clock times (`HH:MM[:SS]`: the headless clock is frozen at 09:05 +
  the session's minutes, kitty's is the wall clock);
- the cell column of every occurrence of the watched glyphs (axis ticks `┆ ┊ ╎ ┃`, bar ends
  `┣ ┫`, `▲ ▼ ~ ↵ · ╍ ━ ┄ ● ▸ ◂ ◇ ✓ ! │ ─`): the app's column from `rich.cells.cell_len` (what
  Textual lays out with), kitty's from kitty's OWN width function (`kitty.fast_data_types
  .wcswidth`, through `kitty +runpy`), so a glyph kitty drew wider or narrower than the app
  counted would move every later glyph of its row;
- every distinct character of both grids: its width in the app and in kitty.

    PYTHONDONTWRITEBYTECODE=1 python .dev-flow/2026-12-18-batch-01/evidence/kitty_check.py
    ... kitty_check.py --compare-only      # recompute compare.json from the saved grids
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
FONT_SIZE = os.environ.get("KCAP_FONT_SIZE", "7")     # small enough for 196x62 on screen
WATCH = "┆┊╎┃┣┫▲▼~↵·╍━┄●▸◂◇✓!│─"
TIME = re.compile(r"\b\d{2}:\d{2}(?::\d{2})?\b")


# --- one kitty window -----------------------------------------------------------
class Kitty:
    def __init__(self, tag: str, w: int, h: int):
        self.w, self.h = w, h
        self.home = tempfile.mkdtemp(prefix="kcap-home-")
        env = {**os.environ, "HOME": self.home, "PYTHONDONTWRITEBYTECODE": "1"}
        subprocess.run([PY, str(EVID / "capture_batch8.py"), "--write-home", self.home],
                       env=env, cwd=ROOT, check=True, capture_output=True)
        self.sock = f"/tmp/kcap-{os.getpid()}-{tag}"
        self.log = open(OUT / f"{tag}.kitty.log", "w")
        self.proc = subprocess.Popen(
            ["kitty", "--start-as", "minimized",
             "-o", "allow_remote_control=socket-only", "--listen-on", f"unix:{self.sock}",
             "-o", f"initial_window_width={w}c", "-o", f"initial_window_height={h}c",
             "-o", "remember_window_size=no", "-o", f"font_size={FONT_SIZE}",
             "--directory", str(ROOT),
             "-e", "env", f"HOME={self.home}", "PYTHONDONTWRITEBYTECODE=1", PY, "-m", "taskboard"],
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

    def text(self, s: str) -> None:
        """Typed text; `\\n` is sent as `\\r` (the Enter key); kitty reads Python escapes."""
        assert "\\" not in s
        self.at("send-text", "--", s.replace("\n", "\\r"))

    def key(self, *keys: str) -> None:
        self.at("send-key", *keys)

    def wait_for(self, needle: str, timeout: float = 15, gone: bool = False) -> str:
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
        for _ in range(4):                  # `q` closes a modal first (the help), then quits
            if self.proc.poll() is not None:
                break
            try:
                scr = self.screen()
                if "quit anyway?" in scr:
                    self.text("y")
                    steps.append("y (quit question)")
                elif "◆ PLAN ·" in scr:         # on the Plan `q` is typed text: esc first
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


# --- the scenes' keys (as `capture_batch8.py` presses them) -------------------------
PLAN = json.loads((EVID.parent / "incP2" / "examples" / "examples.json")
                  .read_text(encoding="utf-8"))["scenarios"]


def start(k: Kitty) -> None:
    k.wait_for("◆ TASKBOARD  boards")                 # the boards home (three boards)
    k.key("escape")
    k.wait_for("◆ TASKBOARD  boards", gone=True)
    time.sleep(0.8)
    k.text("4")
    k.wait_for("KANBAN")


def focus(k: Kitty, name: str) -> None:
    for _ in range(8):
        if f"focus: {name}" in k.screen().split("\n")[0]:
            return
        k.text("F")
        time.sleep(0.6)
    raise AssertionError(f"F never focused {name}")


def open_plan(k: Kitty) -> None:
    focus(k, "Portal Globex")
    k.text("p")
    k.wait_for("◆ PLAN · Portal Globex")
    time.sleep(0.5)


def type_plan(k: Kitty, text: str) -> None:
    k.text(text)
    last = text.split("\n")[-1]
    k.wait_for(last)
    time.sleep(1.5)                                     # past the 120 ms idle preview


def plan_typed(k):
    open_plan(k)
    type_plan(k, PLAN["typed"]["text"])


def plan_late(k):
    open_plan(k)
    type_plan(k, PLAN["late"]["text"])


def keep_outcome(k):
    plan_typed(k)
    k.key("ctrl+s")
    k.wait_for("planned · plan finish")
    time.sleep(1.0)


def toast_clock_row(k):
    focus(k, "Portal Acme")
    k.text("p")
    k.wait_for("already has stages")
    time.sleep(0.4)


def accumulate(k):
    focus(k, "Portal Acme")
    k.text("p")
    k.wait_for("already has stages")
    plan_typed(k)
    k.key("ctrl+s")
    k.wait_for("planned · plan finish")
    k.text("u")
    k.wait_for("Plan undone")
    k.text("p")
    k.wait_for("The Plan opens from the kanban")
    k.text("4")
    k.wait_for("KANBAN")
    for _ in range(4):
        if "focus:" not in k.screen().split("\n")[0]:
            break
        k.key("escape")
        time.sleep(0.6)


def status_counter(k):
    accumulate(k)
    time.sleep(7.5)                                     # the last toast row ends (6 s)


def tray_panel(k):
    accumulate(k)
    time.sleep(7.5)
    k.text("y")
    k.wait_for("NOTICES")
    time.sleep(0.8)


def help_keys(k):
    k.text("?")
    k.wait_for("y Notices")
    time.sleep(0.5)


RUNS = [("plan-typed", (196, 62), plan_typed), ("plan-late", (196, 62), plan_late),
        ("keep-outcome", (196, 62), keep_outcome), ("toast-clock-row", (196, 62), toast_clock_row),
        ("status-counter", (196, 62), status_counter), ("tray-panel", (196, 62), tray_panel),
        ("help-keys", (196, 62), help_keys),
        ("plan-typed", (194, 29), plan_typed), ("tray-panel", (194, 29), tray_panel),
        ("plan-typed", (80, 24), plan_typed), ("tray-panel", (80, 24), tray_panel)]


# --- comparing ---------------------------------------------------------------------
def kitty_widths(chars: set[str]) -> dict[str, int]:
    src = Path(tempfile.mkstemp(prefix="kcap-chars-", suffix=".json")[1])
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
    if "tray-panel-196x62" in frames:
        head = (CAPS / "status-counter-196x62.txt").read_text(encoding="utf-8").split("\n")
        r = compare(head, frames["tray-panel-196x62"].rstrip("\n").split("\n"), kw)
        out["cross_scene"] = {"headless": "status-counter-196x62", "kitty": "tray-panel-196x62",
                              "rows_differing": len(r["differing"])}
    if "plan-typed-196x62" in frames:
        head = (CAPS / "plan-typed-196x62.txt").read_text(encoding="utf-8").split("\n")
        r = compare(head, frames["plan-typed-196x62"].rstrip("\n").split("\n"),
                    {**kw, "┣": 2})
        out["simulated_wide_bar_start"] = {"scene": "plan-typed-196x62",
                                           "rows_with_moved_glyphs": len(r["moved_in_equal_rows"])}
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
    for scene, (w, h), steps in ([] if "--compare-only" in sys.argv else RUNS):
        tag = f"{scene}-{w}x{h}"
        if only and tag not in only:
            continue
        k = Kitty(tag, w, h)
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
            res["kitty_rows_full_width"] = sum(len(r) == width for r in kit if r)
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
    out = {"font_size": FONT_SIZE, "glyph_tally": tally, "kitty": subprocess.run(["kitty", "--version"],
                                                           capture_output=True, text=True)
           .stdout.strip(), "results": results, "widths": widths,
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
