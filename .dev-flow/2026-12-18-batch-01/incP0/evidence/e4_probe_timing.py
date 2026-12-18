"""E4 implementer probe (incP0): panel_lines over 1,000 notices x 1,000 cells (E3 addendum 6)."""
import sys, time
from datetime import date, datetime
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4])); sys.dont_write_bytecode = True
from taskboard import tray
N = [tray.Notice(datetime(2026, 12, 18, 12, 0), "warning", "S" * 40, "x" * 1000, "Desarrollo", None, False, True) for _ in range(1000)]
for w in (53, 77):
    for cur in (0, 500):
        t = time.perf_counter()
        for _ in range(5):
            lines, rows = tray.panel_lines(tray.LiveGroups(), N, cur, w, date(2026, 12, 18), None)
            win = tray.panel_window(rows, cur, 59)
        print(f"width {w} cursor {cur}: {(time.perf_counter() - t) / 5 * 1000:.0f} ms per repaint, {len(lines)} lines")
