# Rulings, inc14a

E3 builder: gemini-pro

E5 builder: gemini-pro

Conductor: gemini-pro

E3 reviewer: design-security-gemini (gemini-pro)

E3 reviewer: design-security-qwen (qwen3.5-9b-16k)

E5 reviewer: code-security-gemini (gemini-pro)

E5 reviewer: code-security-qwen (qwen3.5-9b-16k)

| Id | Stage | Severity | Ruling | Where |
|---|---|---|---|---|
| F-1 | E3 | BLOCKER | fixed | `inc14a/01-requirements.md` LLR-6401.1 and `inc14a/graph.md` render_swimlanes, _grid_render, render_view |
| F-2 | E3 | BLOCKER | fixed | `inc14a/01-requirements.md` LLR-6401.1 and `inc14a/graph.md` render_focus and all six focus helpers |
| F-3 | E3 | BLOCKER | fixed | `inc14a/01-requirements.md` LLR-6401.1, LLR-6401.4 and `inc14a/graph.md` render_setup, TaskboardApp._board_click |
| F-4 | E3 | BLOCKER | fixed | `inc14a/01-requirements.md` LLR-6402.2 and `inc14a/graph.md` KeyBar.on_click |
| F-5 | E3 | BLOCKER | fixed | `inc14a/01-requirements.md` LLR-6401.3..6 and `inc14a/graph.md` TaskboardApp._board_click, _board_wheel |
| F-6 | E3 | MAJOR | fixed | `inc14a/01-requirements.md` LLR-6401.1 and `inc14a/graph.md` _shift_hit_map, _gantt_frame, stage_gantt, _kanban_grouped, _kanban_lanes |
| F-7 | E3 | MAJOR | fixed | `inc14a/graph.md` TaskboardApp.__init__, TaskboardApp.refresh_view |
| F-8 | E3 | MAJOR | fixed | `inc14a/graph.md` _kanban_grouped, _gantt_frame |
| F-9 | E3 | MINOR | fixed | `inc14a/01-requirements.md` LLR-6401.2 and `inc14a/graph.md` hit_at |
| F-10 | E3 | MINOR | fixed | `inc14a/01-requirements.md` Slice and `inc14a/graph.md` render_gantt, render_kanban, render_chainmap |
| F-11 | E5 | MAJOR | fixed | `taskboard/views.py` _focus_inspector actual left-pane width measurement (`vis(_strip(lpart))`) |
| F-12 | E5 | MAJOR | fixed | `taskboard/views.py` _focus_review and _focus_tiles actual rendered cell width tracking |
| F-13 | E5 | MAJOR | fixed | `tests/test_batch14_inc14a.py` test_tc_8204 compact 118x18 Setup recentering, edit row TextPrompt, and Stage Gantt entry double-click |
| F-14 | E5 | MAJOR | fixed | `tests/test_batch14_inc14a.py` test_tc_8201, test_tc_8203, test_tc_8205, test_tc_8208 full coverage against LLR clauses |
| F-15 | E5 | MINOR | fixed | `taskboard/views.py` _shift_hit_map negative-delta clamping and `taskboard/app.py` _board_click setup target tuple validation |
