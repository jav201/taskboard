Survey complete. Below is the full inventory (read-only; no files changed).

## Category A — date arithmetic that moves/derives a date by N days

| file:line | function | expression | what it does |
|---|---|---|---|
| taskboard/models.py:763 | `bump_due` | `task.due_date = (base + timedelta(days=delta)).isoformat()` | moves a task's due by `delta` days (the `+`/`=`/`-` quick keys); milestone start follows |
| taskboard/models.py:1501 | `standup_query` | `week_ago = today - timedelta(days=7)` | lower bound of the 7-day standup window |
| taskboard/models.py:1529 | `seed_data.iso` | `(today + timedelta(days=offset_days)).isoformat()` | demo fixtures anchored to today |
| taskboard/models.py:2179-2180 | `plan_move` | `plan.moved[task_id] = (s + timedelta(days=start_delta) if s else None, d + timedelta(days=due_delta) if d else None)` | the moved task's dates shift by the given deltas |
| taskboard/models.py:2189-2190 | `plan_move.put` | `kk = timedelta(days=k); plan.moved[w.id] = (ws + kk if ws else None, wd + kk if wd else None)` | each cascaded dependent shifts by `k` days |
| taskboard/modals.py:214 | `CalendarPicker.action_move` | `self._sel += timedelta(days=days)` | date-picker calendar navigation (←→ day moves; not board logic) |
| taskboard/views.py:1175-1176 | `_grid_mercury_cell` | `start = (today + timedelta(days=lane.start_in))` / `due = (today + timedelta(days=lane.due_in))` | rehydrates project dates from stored day offsets |
| taskboard/views.py:1563 | `wave_edge` | `day_col(today + timedelta(days=lane.due_in), today, geo)` | project due date from offset (wave edge) |
| taskboard/views.py:1609 | `_off_window` | `dates.append(today + timedelta(days=lane.due_in))` | project due date from offset |
| taskboard/views.py:1786 | `_bank_edge_task` | `edge = today + timedelta(days=lane.due_in)` | bank edge date from offset |
| taskboard/views.py:4864 | `_flow_last_weeks` | `d -= timedelta(weeks=1)` | anchors of the last N ISO weeks (flow view) |
| taskboard/views.py:4938 | `_flow_heatmap` | `d += timedelta(days=1)` | walks every day to accumulate task-days per week |
| taskboard/views.py:9840 | `_added_day_label` | `day == today - timedelta(days=1)` | "YESTERDAY" header |

## Category B — day count between two dates, shown or used in a decision

| file:line | function | expression | shown / decides |
|---|---|---|---|
| taskboard/models.py:888 | `days_in_phase` | `max(0, (today - moved).days)` | age in phase; feeds `·Nd`, `Nd in phase`, `Nd ago`, archive sweep |
| taskboard/models.py:1341 | `Board.auto_archive_sweep` | `days_in_phase(t, today) >= AUTO_ARCHIVE_DAYS` | auto-archive decision (also 1379/1381) |
| taskboard/models.py:2114-2115 | `_cascade_overlap` | `max(0, (pdue - ws).days + 1)` / `max(0, (pdue - wd).days)` | link overlap days; conflict mark / `overlaps Nd` |
| taskboard/models.py:2243 | `plan_move.over` | `(nd - pdue).days` | project days past due after a move (toast) |
| taskboard/models.py:2396 | `link_hint` | `(s - pd).days` | `ok — due Nd before this starts` |
| taskboard/app.py:4709 | `_on_task_edited` | `sd = (n_s - o_s).days` | editor start-date delta → cascade |
| taskboard/app.py:4711 | `_on_task_edited` | `dd = (n_d - o_d).days` | editor due-date delta → cascade |
| taskboard/app.py:4741 | `_on_task_edited` | `dd_eff = (a - b).days` | milestone due delta → cascade |
| taskboard/report.py:108 | `_bucket` | `n = (d - today).days` | horizon bucket (overdue/today/this week/this month/later) |
| taskboard/report.py:204 | `_project_section` | `_due_word((parse_iso(t.due_date) - today).days)` | `in Nd` / `Nd overdue` / `due today` |
| taskboard/report.py:205-206 | `_project_section` | `days_in_phase(t, today)` | `Nd in phase` / `unaged` |
| taskboard/report_html.py:136 | `extract` | `due_in = (due - today).days` | due distance → `due_word` in workspace/deck |
| taskboard/report_html.py:143 | `extract` | `days_in_phase(t, today)` | age in extraction dict |
| taskboard/report_deck.py:359 | `_project_slide` | `(worst {p["worst"]}d)` | worst-late day count |
| taskboard/views.py:454 | `card_title` | `age = days_in_phase(task, today)` | `·Nd` aging token |
| taskboard/views.py:511 | `urgency` | `delta = (d - today).days` | urgency bucket (overdue/today/week/later) |
| taskboard/views.py:548 | `reldue_token` | `delta = (d - today).days` | `-Nd` / `today` / `+Nd` card token |
| taskboard/views.py:5753 | `_card_meta` | `age = days_in_phase(task, today)` | `·Nd` token |
| taskboard/views.py:589-591 | `stale_order.age` | `days_in_phase(t, today)` | stale ordering (Focus) |
| taskboard/views.py:620 | `date_chip` | `delta = (d - today).days` | `{Mon D} -Nd` / `{Mon D} +Nd` / `today` chip |
| taskboard/views.py:959 | `lane_facts` | `due_in = (pd - today).days` | project due distance (`+Nd` / `▲Nd` / `Nd overdue`) |
| taskboard/views.py:961 | `lane_facts` | `start_in = (ps - today).days` | project start distance |
| taskboard/views.py:962 | `lane_facts` | `worst = max((today - parse_iso(t.due_date)).days ...)` | worst late `▲Nd` |
| taskboard/views.py:1026 | `_grid_chip` | `delta = (d - today).days` | grid chip colour (over/soon/mut) |
| taskboard/views.py:1044 | `_grid_c_hub` | `dues = [(parse_iso(t.due_date) - today).days ...]` | next-due `▲{-days}d` hub |
| taskboard/views.py:1229 | `_grid_render` | `(d - today).days <= 0` | "N due" header count |
| taskboard/views.py:1354/1356/1360 | `pressure_chip` | `▲{lane.worst}d` / `▲{-lane.due_in}d` / `+{lane.due_in}d` | lane severity chip |
| taskboard/views.py:1368 | `due_token` | `n = (d - today).days` | `▲Nd` / `today` / `+Nd` |
| taskboard/views.py:1387 | `days_until` | `(d - today).days` | day-count helper (meter input) |
| taskboard/views.py:1687 | `_title_row` | `days = (due - today).days` | feeds `due_meter` (`Nd` / `▲Nd`) |
| taskboard/views.py:1767-1773 | `sitting` | `max(days_in_phase(t, today))` | `Nd in phase` |
| taskboard/views.py:1848-1849 | `lead_band` | `d = (today - parse_iso(worst.due_date)).days` | `▲Nd` late lead token |
| taskboard/views.py:1884 | `absence_line` | `0 <= (d - today).days <= 7` | "N due this week" |
| taskboard/views.py:1999 | `agenda_bucket` | `delta = (d - today).days` | agenda bucket decision |
| taskboard/views.py:2615 | `gantt_due_chip` | `▲{(today - d).days}d` | `▲Nd` chip |
| taskboard/views.py:2677 | `milestone_mark` | `▲{(today - d).days}d` | milestone late chip `▲Nd` |
| taskboard/views.py:2834 | `gantt_milestone_chip` | `▲{(today - d).days}d` | `▲Nd` |
| taskboard/views.py:2838 | `gantt_milestone_chip` | `in {(d - today).days}d` | `in Nd` |
| taskboard/views.py:3108-3112 | `plan_finish_text` | `n = (due - end).days` | `Nd spare` / `▲Nd over` / `on the due` |
| taskboard/views.py:4512 | `_focus_stale` | `(days_in_phase(t, today) or 0) >= 7` | "sitting ≥7d" decision |
| taskboard/views.py:4906 | `_flow_cycle_times` | `days = (end.date() - start.date()).days` | median days per phase (flow view) |
| taskboard/views.py:5846 | `_due_fact` | `n = (d - today).days` | `Nd late` / `due today` / `due +Nd` (project fact) |
| taskboard/views.py:5920 | `band_milestone_facts.piece` | `n = (d - today).days` | `· {-n}d late` / `· in {n}d` |
| taskboard/views.py:5986/5990/5993 | `_rail_cells` | `days_in_phase(...)` | `Nd ago` / `done Nd ago` |
| taskboard/views.py:6509 | `_chainmap_conflict_days` | `(d - s).days` | conflict days (chain-map `◂N` mark) |
| taskboard/views.py:6702 | `_chainmap_tile` | `▲{(today - d).days}d` | tile meta `▲Nd` |
| taskboard/views.py:6738 | `_chainmap_open_tile` | `▲{(today - d).days}d` | tile meta `▲Nd` |
| taskboard/views.py:7186 | `_present_due` | `n = (d - today).days` | `▲Nd` / `today` / `in Nd` |
| taskboard/views.py:8187 | `_agenda_when` | `▲{(today - d).days}d` | `▲Nd` |
| taskboard/views.py:8310 | `board_summary` | `by_day[(d - today).days]` | per-day due counts (home due strip) |
| taskboard/views.py:8334 | `ago` | `mins // (60 * 24)` → `f"{…}d ago"` | "opened Nd ago" |
| taskboard/views.py:8922 | `_legend_board_facts` | `0 < (d - today).days <= 7` | legend "week" |
| taskboard/views.py:8923 | `_legend_board_facts` | `(d - today).days > 7` | legend "later" |
| taskboard/modals.py:3156 | `_conflict` | `f" by {n}d (due …)"` | link overlap chip (`n` from `link_overlap`) |

## Category C — calendar structure (weekend shading, week rules, today rule, day-axis geometry)

| file:line | function | expression | what it draws |
|---|---|---|---|
| taskboard/views.py:174 | `day_col` | `x = geo.today_dc + (d - today).days` | date→dot-column on the lanes field day axis (today pinned at `today_dc`) |
| taskboard/views.py:1085 | `_grid_sediment_rows` | `f = frac_of((d - today).days)` | task studs on the -7..+21 countdown window; today rule `╎` |
| taskboard/views.py:1181 | `_grid_mercury_cell` | `span = (due - start).days` | mercury spine span start→due |
| taskboard/views.py:1184 | `_grid_mercury_cell` | `f_today = 1 - ((today - start).days / span) * sweep` | today marker position |
| taskboard/views.py:1190 | `_grid_mercury_cell` | `ft = 1 - (d - start).days / span` | per-task rail position |
| taskboard/views.py:2070 | `render_agenda.axis_markup` | `delta = (parse_iso(t.due_date) - today).days; col = today_col + delta` | 1-cell-per-day axis with today rule `┃` |
| taskboard/views.py:2336 | `GanttAxis.cell` | `math.floor((d - self.start).days / self.k)` | date→cell mapping |
| taskboard/views.py:2343 | `GanttAxis.day` | `self.start + timedelta(days=math.floor(x * self.k))` | cell→date mapping |
| taskboard/views.py:2347 | `GanttAxis.days_in` | `[a + timedelta(days=i) for i in range(max(1, (self.day(x + 1) - a).days))]` | days of a cell |
| taskboard/views.py:2355 | `GanttAxis.window_days` | `d += timedelta(days=1)` | iterate window days |
| taskboard/views.py:2365 | `GanttAxis.weekends` | `all(d.weekday() >= 5 for d in self.days_in(x))` | weekend cell shading |
| taskboard/views.py:2377 | `GanttAxis.guides` | `d.weekday() == 0` | Monday column guides |
| taskboard/views.py:2390-2398 | `gantt_axis` | `need = (hi - lo).days + 1`; `start = lo - timedelta(days=…)`; `start -= timedelta(days=start.weekday())` | fit window; Monday-aligned week rule |
| taskboard/views.py:2600 | `gantt_window` | `margin = timedelta(days=GANTT_MARGIN)` | window air margin |
| taskboard/views.py:3257 | `GANTT_CADENCES` | `"Mondays": lambda d: d.weekday() == 0` | ruler week rule |
| taskboard/views.py:4855 | `_flow_week_key` | `d.strftime("%G-W%V")` | ISO week bucket key (flow view) |
| taskboard/views.py:7118 | `_present_axis` | `margin = timedelta(days=2)` | present window air margin |
| taskboard/views.py:7860 | `_all_axis` | `m = timedelta(days=GANTT_MARGIN)` | all-boards present window air |
| taskboard/views.py:8156 | `_week_end` | `today + timedelta(days=6 - today.weekday())` | Sunday end-of-week boundary |
| taskboard/views.py:8161 | `agenda_buckets` | `[today + timedelta(days=k) for k in range((_week_end(today) - today).days + 1)]` | day buckets LATE/TODAY/…to Sunday |
| taskboard/views.py:8307 | `board_summary` | `week_end = today + timedelta(days=6 - today.weekday())` | Sunday boundary (week count) |
| taskboard/views.py:8353 | `due_strip` | `d = today + timedelta(days=i)` | due-strip day iteration |
| taskboard/views.py:8356 | `due_strip` | `d.weekday() >= 5` | weekend shading in the due strip |
| taskboard/views.py:8361-8363 | `due_strip` | `(today + timedelta(days=i)).weekday() == 0` | Monday axis labels |
| taskboard/report_deck.py:60 | `_x` | `x0 + (d - lo).days / max(1, (hi - lo).days) * (x1 - x0)` | date→x position |
| taskboard/report_deck.py:66 | `_scale` | `today - timedelta(days=7), today + timedelta(days=7)` | default window |
| taskboard/report_deck.py:68-69 | `_scale` | `pad = max(2, (hi - lo).days // 12)`; `lo/hi ± timedelta(days=pad)` | window padding |
| taskboard/report_deck.py:72 | `_scale` | `(today - timedelta(days=10), hi)` / `(lo, today + timedelta(days=10))` | fallback window |
| taskboard/report_deck.py:76-77 | `_ticks` | `step = … (hi - lo).days // s`; `d = lo + timedelta(days=(step - lo.toordinal() % step) % step)` | tick spacing (toordinal) |
| taskboard/report_deck.py:81 | `_ticks` | `d += timedelta(days=step)` | tick iteration |
| taskboard/report_deck.py:88 | `_frame` | `dw = (x1 - x0) / max(1, (hi - lo).days)` | day width |
| taskboard/report_deck.py:91 | `_frame` | `d.weekday() >= 5` | weekend shading |
| taskboard/report_deck.py:94 | `_frame` | `d += timedelta(days=1)` | day iteration for shading |
| taskboard/report.py:131 | `_curve_svg` | `cols.append((d - today).days)` | due-day offsets for cumulative-load curve (today rule) |
| taskboard/ribbon.py:45 | `update_clock` | `now.isocalendar().week` | ISO week number in the clock (informational only) |

## B grouped by printed text

- `due +Nd` / `+Nd` / `in Nd` (future): views.py:555-556 `reldue_token`, :625 `date_chip`, :1373 `due_token`, :1360 `pressure_chip`, :5851 `_due_fact`, :2838 `gantt_milestone_chip`, :7191 `_present_due`, :5925 `band_milestone_facts.piece`, report.py:97 `_due_word`, report_html.py:136→`due_word`
- `-Nd` / `Nd late` / `▲Nd` / `Nd overdue` (overdue): views.py:551 `reldue_token`, :622 `date_chip`, :1370 `due_token`, :5848 `_due_fact`, :5922 `band_milestone_facts.piece`, :2615 `gantt_due_chip`, :2677 `milestone_mark`, :2834 `gantt_milestone_chip`, :6702 `_chainmap_tile`, :6738 `_chainmap_open_tile`, :7188 `_present_due`, :8187 `_agenda_when`, :1354/:1356 `pressure_chip`, :1849 `lead_band`, :1053 `_grid_c_hub`, report.py:94 `_due_word`, views.py:962 `lane_facts.worst`
- `Nd spare` / `▲Nd over`: views.py:3110-3112 `plan_finish_text`
- `Nd ago` / `done Nd ago`: views.py:5988/:5993 `_rail_cells`, :8334 `ago`
- `·Nd` / `Nd in phase` (age): views.py:459 `card_title`, :5755 `_card_meta`, :1773 `sitting`, report.py:206 `_project_section`, report_html.py:143 `extract.age`
- `overlaps Nd` / `by Nd` / `Nd before this starts` (links): models.py:2395-2396 `link_hint`, models.py:2114-2115 `_cascade_overlap`, views.py:6509 `_chainmap_conflict_days`, modals.py:3156 `_conflict`
- `today` / `due today` / `on the due`: views.py:553 `reldue_token`, :624 `date_chip`, :1372 `due_token`, :5850 `_due_fact`, report.py:96 `_due_word`, views.py:7190 `_present_due`, :3113 `plan_finish_text`
- decision-only (bucket/threshold counts, not `Nd` text): views.py:511 `urgency`, report.py:108 `_bucket`, views.py:1026 `_grid_chip`, :1229 `_grid_render` ("N due"), :1884 `absence_line` ("N due this week"), :1999 `agenda_bucket`, :8922-8923 `_legend_board_facts`, :4512 `_focus_stale` (≥7d), :589-591 `stale_order`, models.py:1341/1379-1381 `auto_archive_sweep`, views.py:8310 `board_summary` (per-day bars), :1387 `days_until`, :1687 `_title_row` (meter), app.py:4709/4711/4741 (cascade deltas), report_deck.py:359 (`worst Nd`)

total: A=13 B=55 C=35
