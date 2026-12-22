"""Compute concrete expected values and reference benchmarks for inc10C
(batch 2026-12-21-batch-01 · US-6005).

Verifies bit-for-bit equivalence between the baseline `models.migrate_links`
and the bitmask reverse-BFS design across all TC-518 stress boards plus 50
seeded random graphs, measures CPU timings on the current host, verifies
`fold_text` parity with `keymap._fold`, and verifies AT-4656 LF/CRLF SHA-256
identities.
"""
from __future__ import annotations

import json
import random
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))

from taskboard import keymap, models, views  # noqa: E402
from taskboard.models import Board, LinkChange, Task, is_open, migrate_links  # noqa: E402
import milestone_row_fixture as mr_fx  # noqa: E402
import milestone_row_present_fixture as mr_mp  # noqa: E402


def _migrate_links_bitmask(board: Board) -> list[LinkChange]:
    """Reference implementation of the bitmask reverse-BFS algorithm for inc10C."""
    by_id: dict[str, Task] = {}
    idx: dict[str, int] = {}
    open_flag: list[bool] = []
    for t in board.tasks:
        if t.id not in by_id:
            by_id[t.id] = t
            idx[t.id] = len(open_flag)
            open_flag.append(is_open(board, t))
    in_mask = [0] * len(open_flag)
    done_mask = 0
    changes: list[LinkChange] = []
    for t in board.tasks:
        if by_id[t.id] is not t:
            continue
        u = idx[t.id]
        stored = list(t.depends_on)
        live = list(dict.fromkeys(x for x in stored if x != t.id and x in by_id))
        last = stored[-1] if stored else None
        blocker = last if t.blocked and last in by_id and last != t.id else None
        wanted = [x for x in live if not open_flag[idx[x]] or x == blocker]
        wanted_done = 0
        if in_mask[u]:
            for x in wanted:
                xb = 1 << idx[x]
                if done_mask & xb:
                    wanted_done |= xb
        if wanted_done:
            reach = 1 << u
            frontier = in_mask[u] & ~reach
            while frontier:
                reach |= frontier
                if not (wanted_done & ~reach):
                    break
                nxt = 0
                while frontier:
                    lsb = frontier & -frontier
                    frontier ^= lsb
                    nxt |= in_mask[lsb.bit_length() - 1]
                frontier = nxt & ~reach
            keep = [x for x in wanted if not ((reach >> idx[x]) & 1)]
        else:
            keep = wanted
        t_bit = 1 << u
        for x in keep:
            in_mask[idx[x]] |= t_bit
        done_mask |= t_bit
        blocked, note = t.blocked, "released links dropped"
        if blocker is not None and open_flag[idx[blocker]]:
            if blocker in keep:
                blocked = False
                note = "flag cleared, waits on its blocker — press b if this was an outside block"
            else:
                note = "blocked kept — its link would close a loop"
        elif t.blocked:
            note = ("blocked kept — its last link is done" if blocker is not None
                    else "blocked kept — no task to wait on")
        if (blocked, keep) != (t.blocked, stored):
            changes.append(LinkChange(t.id, t.title, (t.blocked, stored),
                                      (blocked, keep), note))
    return changes


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="tb-ex10c-") as td:
        tmp = Path(td)
        chain = [Task(f"c{i}", blocked=True, depends_on=[f"c{i - 1}"] if i else [], id=f"c{i}")
                 for i in range(5000)]
        many = [Task("hub", blocked=True, depends_on=[f"c{i % 5000}" for i in range(100_000)],
                     id="hub")]
        dense = [Task(f"d{i}", blocked=True,
                      depends_on=[f"d{j}" for j in range(800) if j != i][:400], id=f"d{i}")
                 for i in range(800)]
        n = 400
        hub = [Task("hub", phase="Done", depends_on=[f"h{i}" for i in range(n)], id="hub")]
        spokes = [Task(f"h{i}", phase="Done", id=f"h{i}",
                       depends_on=[f"h{j}" for j in range(i + 1, min(n, i + 150))])
                  for i in range(n)][::-1]
        closed_chain = [Task(f"k{i}", phase="Done", id=f"k{i}",
                             depends_on=[f"k{i + 1}"] if i < 4999 else [])
                        for i in range(5000)]
        rotating = [Task(f"r{i}", phase="Done", id=f"r{i}",
                         depends_on=[f"r{(i + k) % 800}" for k in range(1, 401)])
                    for i in range(800)]

        stress = [
            ("chain", chain, 1.0, None),
            ("chain_many", chain + many, 1.0, None),
            ("dense", dense, 1.0, None),
            ("hub_spokes", hub + spokes, 1.0, None),
            ("closed_chain", closed_chain, 1.0, ["Doing", "Done"]),
            ("rotating", rotating, 2.0, ["Doing", "Done"]),
        ]
        bench = {}
        for name, tasks, bound, phases in stress:
            b = Board([], tasks, tmp / f"{name}.json", phases=phases, _baseline=False)
            t0 = time.process_time()
            base_res = migrate_links(b)
            base_s = round(time.process_time() - t0, 4)

            t1 = time.process_time()
            fast_res = _migrate_links_bitmask(b)
            fast_s = round(time.process_time() - t1, 4)

            assert base_res == fast_res, f"mismatch on {name}"
            bench[name] = {
                "tasks": len(tasks),
                "changes": len(base_res),
                "bound_s": bound,
                "baseline_cpu_s": base_s,
                "bitmask_cpu_s": fast_s,
                "exact_match": True,
            }

        # 50 seeded random graphs (cycles, open/closed, blocked, duplicates, dangling, self)
        rng = random.Random(20261221)
        random_checked = 0
        for seed_i in range(50):
            k = rng.randint(5, 45)
            ids = [f"t{j}" for j in range(k)] + ["ghost"]
            ts = []
            for j in range(k):
                phase = rng.choice(["Backlog", "Doing", "Done"])
                blocked = rng.random() < 0.45
                deg = rng.randint(0, min(8, k))
                deps = [rng.choice(ids) for _ in range(deg)]
                ts.append(Task(f"T{j}", phase=phase, blocked=blocked,
                               depends_on=deps, id=f"t{j}"))
            # Occasionally inject a repeated id (F4)
            if seed_i % 5 == 0:
                ts.append(Task("Dup", phase="Done", blocked=True,
                               depends_on=["t0"], id="t0"))
            b = Board([], ts, tmp / f"rnd_{seed_i}.json", _baseline=False)
            assert migrate_links(b) == _migrate_links_bitmask(b), f"random mismatch {seed_i}"
            random_checked += 1

    # E5-B9-3 / E5-B9-4 / E5-B9-5 constants and fold_text parity
    screen_keys = ["agenda_all", "people_directory", "marks_manager", "added_list", "capture"]
    palette_screen_keys = ["quit"] + screen_keys
    fold_samples = [
        "Kanban", "  Café  ", "São Paulo", "Straße", "POSTMORTEM", "reunión", "123", ""
    ]
    fold_pairs = {s: keymap._fold(s) for s in fold_samples}
    for s, want in fold_pairs.items():
        assert models._fold(s).casefold() == want, (s, want)

    # AT-4656 golden hash parity (LF deck_l0 vs CRLF deck_app)
    gold = mr_mp.golden()
    deck_hashes = {}
    for v in (1, 2, 3):
        raw = mr_mp.deck_bytes(mr_fx.board(), v)
        crlf = raw.replace(b"\n", b"\r\n")
        k = str(v)
        assert mr_mp.sha(raw) == gold["deck_l0"][k]
        assert mr_mp.sha(crlf) == gold["deck_app"][k]
        deck_hashes[k] = {
            "lf_sha256": gold["deck_l0"][k],
            "crlf_sha256": gold["deck_app"][k],
            "lf_matches_deck_l0": True,
            "crlf_matches_deck_app": True,
        }

    out = {
        "migrate_links": {
            "stress": bench,
            "random_graphs_checked": random_checked,
            "rotating_target_max_s": 0.5,
        },
        "simplicity": {
            "screen_keys": screen_keys,
            "palette_screen_keys": palette_screen_keys,
            "milestone_class_suffix": views.MILESTONE_CLASS_SUFFIX,
            "fold_samples": fold_pairs,
            "retired_symbols": {
                "modals_HELP_CLASS_SUFFIX": False,
                "history_KINDS": False,
                "app_fold_query": False,
            },
            "note_failure_try_nodes": 0,
        },
        "ci_cross_platform": {
            "tc_2409_case_sensitive_upper_matches": False,
            "tc_2409_case_insensitive_upper_matches": True,
            "at_4656_deck_hashes": deck_hashes,
        },
    }
    target = HERE / "examples.json"
    target.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {target} — rotating: {bench['rotating']['baseline_cpu_s']}s -> {bench['rotating']['bitmask_cpu_s']}s")


if __name__ == "__main__":
    main()
