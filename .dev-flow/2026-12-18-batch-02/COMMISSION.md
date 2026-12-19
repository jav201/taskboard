# Commission — batch 2026-12-18-batch-02 (variant A, batch 9: the action log and the project postmortem)

**Status:** approved by the owner on 2026-12-18.
- The increments: «Aprobado: R0 → R1 → R2 → R3».
- Where the postmortem shows: «Una vista en la app» and «En el reporte HTML (H)».

## Sources

- **PLAN-A** §"project postmortem metrics, as batch 9". The owner: «también podrías perfilar un
  compilado de métricas al final de cada proyecto, cada acción cuenta así cada postmortem tiene
  datos para revisarse.» His choice: «Todo junto en un lote 9».
- **Batch 8's verdict** (`2026-12-18-batch-01/evidence/owner-verdict.json`):
  - the 80×24 notes, «corrígelo en el lote 9»:
    - a 2-day stage draws a lone `┫`;
    - the deadline chip reads `deadli…`;
    - the help's Legend column is cut;
  - the standing rule, verbatim: «Recuerda siempre actualizar las leyendas (con binding ?) y también
    la paleta que aparecen con control+p ... me ha ayudado mucho a buscar comandos cuando los
    necesito, sólo que revisa bien como escribirlos o manejarlos porque tenemos bindings que
    aplican según la vista.»
- **Today's log:** `taskboard/history.py` (`history.jsonl`, phase moves only). The stages and the
  entry log are batch 7's (`entries.py`, `models.Stage`).

## Stories

- **US-5901, R0 — commands I can find.** As the owner, every key batch 8 added or moved (`p` Plan,
  `Q` New project, `y` Notices) shows in the `?` legend of each view where it acts, and in the
  `ctrl+p` palette under a name I can search.
  - Invoking it from the palette works in the views where it applies.
  - In other views it says plainly why it does not apply.
  - The three 80×24 flaws are fixed.
- **US-5902, R1 — every action counts.** As the owner, every change I make to a task, a stage or an
  entry is recorded in the board's history with its day and what changed:
  - date changes;
  - blocked on and off;
  - log entries and their follow-ups;
  - reassignments of project, stage and board;
  - stage changes;
  - phase moves, as today.
- **US-5903, R1 — the log is safe.** The history never loses or corrupts the board. It stays
  readable when it is large or partly damaged, and nothing is ever sent anywhere.
- **US-5904, R2 — the numbers of a closed project.** When a project closes, I get its compilation:
  - planned against actual, per stage;
  - roadblocks: count, days open, days without follow-up, by owner;
  - entries by kind over time;
  - tasks added after the start (the unforeseen);
  - date slips (how many times, how many days);
  - phase lead times.
- **US-5905, R2 — it feeds the Plan.** Finished stages, with their real working days, feed the
  Plan's sizing ladder as they do today. The compilation and the ladder agree on every stage's
  days.
- **US-5906, R3 — the postmortem in the app.** As the owner, I open a closed project's postmortem
  in a view of the app.
- **US-5907, R3 — the postmortem in the HTML report.** The `H` report carries the same
  compilation as a section.

## Increments (R0 → R1 → R2 → R3)

| Inc | Scope | Source files (≤ 4) |
|---|---|---|
| **R0: palette, legends and 80×24** | Audit `p`/`Q`/`y` in the `?` legends and the `ctrl+p` palette, view by view; the 80×24 fixes | `keymap.py`, `app.py` (palette provider, legend), `views.py` (lone `┫`, `deadli…`), `modals.py` (help Legend column) |
| **R1: the action log** | The record kinds, where each is recorded, the file's bounds and its reader | `history.py`, `app.py`, `entries.py`, `models.py` if a hook is needed |
| **R2: the metrics engine** | A pure compilation from the board, its history and its stages | `postmortem.py` (new, pure) |
| **R3: the postmortem view and the H section** | The screen, its key and the palette entry; the HTML section | `postmortem_view.py` (new), `app.py`, `keymap.py`, `report_html.py` |

R3 gets a prototype round first: a short one with 2 variants of the view, shown to the owner before
its E1.

## Rules carried from batches 5–8

- Test only the touched suites and the law guards. The full battery runs once, at the batch end.
- **Windows first.** The CI on windows-latest is the check, and the owner's manual Windows pass
  happens at the end.
- `HOME` is a temp folder for every process that imports taskboard. The real `~/.taskboard` and the
  clipboard are never touched.
- Every new or moved key updates the `?` legends and the `ctrl+p` palette, and is checked per view.
  This is the owner's standing rule.
- Review pages show real-terminal evidence next to the SVG captures.
- Workers are Claude subagents. Workers never commit; the conductor commits each stage.

## Branch and base

`feat/ux-a-batch9-postmortem`, opened at `main` 6c7221d (batch 8 merged).

Ids:
- **R0:** US-5901, HLR-5901..5909, TC-7001..7099.
- **R1:** US-5902..5903, HLR-5910..5929, TC-7100..7199.
- **R2:** US-5904..5905, HLR-5930..5949, TC-7200..7299.
- **R3:** US-5906..5907, HLR-5950..5969, TC-7300..7399.
- **AT ids:** follow each increment's HLR numbers.
