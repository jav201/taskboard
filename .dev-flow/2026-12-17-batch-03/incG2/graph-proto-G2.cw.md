# Code-Wire prototype — incG2 (entries.py NEW, strip.py, app.py, keymap.py) — the entry log on `E`

Only the differences from `graph-baseline-G2.cw.md`. TODAY Thursday 2026-12-17; every computed
date, label, parsed field, stored row, hostile row, echo, plan, outcome, undo text, cut string
and hint is read from `incG2/examples/examples.json` (regenerated after R-E1-1, R-E1-3 and
R-E1-4). The rulings applied are R-E1-1 (`people.py` and the email are incG1's; `keymap.py` with
the `E` row is in this slice), R-E1-3 (`Roadblock` carries `entry: Entry`) and R-E1-4 (the
unknown-name refusal ends ` — add them in People (@)`). The pinned interfaces I-G1-1, I-G2-1 and
I-G2-2 are honoured as written; no interface change is proposed. `people.Person.email` is read
as incG1 pins it and never written or sent.

## Nodes

entries.project_entries
req: HLR-5711, LLR-5711.2, LLR-5711.3, LLR-5711.4, LLR-5717.3
in: object project
out: tuple[Entry, ...] entries
func: NEW: the only reader — returns the project's stored `extra["entries"]` as `Entry` values in stored order with the ten I-G2-1 fields; total on any stored value: a non-list, more than 1,000 items, a non-object item, an empty/duplicate id, a kind outside `entry_kinds` or an unreadable ISO `at` is ignored (past a bad item it skips it; over the cap or non-list reads `()`); field coercion cleans controls/collapses whitespace/caps at 200, empty optional strings read `None`, `next` only when ISO, stakeholders non-strings skipped, cleaned, first-kept deduped and capped at 20; never raises
module: taskboard/entries.py
examples: (TC-6342) fixture project at TODAY → 12 entries in stored order `e1`, `e2`, `e3`, `f1`, `r1`, `e4`, `f2`, `f3`, `e5`, `e6`, `f4`, `e7`
examples: (TC-6342) stored roadblock `e4` → id `e4`, stage `s3`, kind `roadblock`, at `2026-12-09`, text `El proveedor no entrega la API de pagos`, owner `maria`, next `2026-12-15`, stakeholders `["jlopez"]`, parent `None`, task_id `None` (`open_roadblocks.e4.entry`)
examples: (TC-6342) ownerless roadblock `e-new-rb2` → owner `None`, next `2026-12-21` (`stored.with_no_owner`)
examples: (TC-6343) stored value `7`, `[7, "x", None]`, bad kind `bogus`, bad at `nope`, item without id → each reads `[]` (`hostile_read.not_a_list`, `.non_dicts`, `.bad_kind`, `.bad_at`, `.no_id`)
examples: (TC-6343) duplicate id items `a|one` and `a|two` → keeps only `a|one` (`hostile_read.duplicate_id`); 1,001 items → `0` (`over_max_len`); 1,000 items → `1000` (`at_max_len`); project `None` → `0` (`none_project_len`)
examples: (TC-6344) hostile fields row → id `e1`, stage `s3`, text length `200`, owner `None`, parent `None`, task_id `None`, next `None`, stakeholders `["laura", "jlo"]` (`hostile_read.hostile_fields`, `hostile_fields_text_len`)

entries.open_roadblocks
req: HLR-5712, HLR-5716, LLR-5712.1, LLR-5712.2, LLR-5716.1, LLR-5716.2
in: object project; date today
out: tuple[Roadblock, ...] roadblocks
func: NEW: one `Roadblock` per roadblock entry with no `resolved` child, in stored order, each with `entry` (the roadblock `Entry`), `opened` its `at`, `last_note` the latest `at` among it and its `followup` children, `next` the `next` of the latest follow-up carrying one else the roadblock's own, `owner` its owner, and `silent_days` `(today - next).days` when `next` is readable and earlier than `today` and `last_note` is earlier than `next`, else `None`; follow-up and resolution children are read by `parent`
module: taskboard/entries.py
examples: (TC-6345) fixture at TODAY → `e4` then `e6`: `e4` entry id `e4` text `El proveedor no entrega la API de pagos` owner `maria` stakeholders `["jlopez"]`, opened `2026-12-09`, last_note `2026-12-14`, next `2026-12-15`, silent_days `2`; `e6` entry id `e6` owner `luis`, opened `2026-12-15`, last_note `2026-12-16`, next `2026-12-18`, silent_days `None`; resolved `e3` absent (`open_roadblocks.e4`, `.e6`)
examples: (TC-6346) silent_by_today → `e4` `None`/`None`/`1`/`2` at `2026-12-14`/`2026-12-15`/`2026-12-16`/`2026-12-17`; `e6` `None`/`None`/`1` at `2026-12-17`/`2026-12-18`/`2026-12-19` (`silent_by_today`)
examples: (TC-6346) a follow-up written on the passed due date → silent_days `None` (`silent_after_due_followed`)
examples: (TC-6361) after a commit of `plans.followup` (parent `e4`, next `2026-12-18`) → `e4` next `2026-12-18`, silent_days `None`; after a no-next follow-up on `e4` → next stays `2026-12-15`, silent_days `None`
examples: (TC-6362) after a resolved commit on `e6` (parent `e6`) → open roadblocks hold only `e4`

entries.stage_blocked
req: HLR-5712, LLR-5712.3, LLR-5716.2
in: object project; str? stage_id; date today
out: bool blocked
func: NEW: True exactly when an open roadblock has that stage id; False for `None`, an unknown stage id or no open roadblock; never raises
module: taskboard/entries.py
examples: (TC-6347) stages `s1`, `s2`, `s3`, `s4`, `sx`, `None` at TODAY → `False`, `False`, `True`, `False`, `False`, `False` (`stage_blocked.*`)
examples: (TC-6362) after resolving `e6` while `e4` is open → `stage_blocked(project, "s3", TODAY)` `True`

entries.day_label
req: LLR-5715.3, LLR-5717.5
in: date d
out: str label
func: NEW: `<Weekday> <Mon D>` from the fixed English weekday table `Mon..Sun` (never `strftime`) and `entries.mon_d`
module: taskboard/entries.py
examples: (TC-6360) `2026-12-17` → `Thu Dec 17` (`day_label["2026-12-17"]`, `today_label`); `2026-12-21` → `Mon Dec 21` (`default_follow.from_today_label`); `2026-12-22` → `Tue Dec 22` (`default_follow.with_holiday_label`)
examples: (TC-6368) roadblock default and text echoes use `Mon Dec 21` and `Fri Dec 18` (`echo.roadblock_no_owner_default`, `echo.task_with_due`)

entries.mon_d
req: LLR-5717.5
in: date d
out: str label
func: NEW: `<Mon D>` from the locale-free `views.GRID_MONTHS` table and the day without a zero
module: taskboard/entries.py
examples: (TC-6368) `2026-12-17` → `Dec 17` (`labels["2026-12-17"].mon_d`); `2026-12-21` → `Dec 21` (`labels["2026-12-21"].mon_d`)

entries.parse_entry
req: HLR-5714, HLR-5715, LLR-5713.5, LLR-5714.1, LLR-5714.2, LLR-5714.3, LLR-5714.4, LLR-5715.1, LLR-5715.2
in: str text; object people; date today
out: dict parsed
func: NEW: cleans through `strip.clean_line` (cap 200) and parses one entry line — kind from a leading word holding `:` whose folded head is a non-empty prefix of `block`/`bloqueo`, `note`/`nota`, `task`/`tarea`, `resolved`/`resuelto`/`resolve` (else `note`, unknown prefix kept in text); one `@owner` resolved by folded unique prefix of handle/name/name-word with the one-owner refusal; zero or more `+stakeholder` tokens resolved/deduped/capped at 20; `next <day>` (two words then one through `dates.read_date_word`); for `task` a trailing date word (two words then one, only with a word before it) as due; unreadable date words and `DateWordError` stay in the text; text is the remaining words with first character upper-cased when a letter; exact refusal messages from `MESSAGES`
module: taskboard/entries.py
examples: (TC-6354) `b: api caída @maria next fri +jlo` → kind `roadblock`, text `Api caída`, owner `maria`, stakeholders `["jlopez"]`, next `2026-12-18`, due `None` (`parse`)
examples: (TC-6354) `bloqueo: api caída @maria` → roadblock; `nota: acme pide facturación` → note; `tarea: revisar contrato` → task; `resuelto: servidor de QA reinstalado` → resolved; `resolve: servidor de QA reinstalado` → resolved text `Servidor de QA reinstalado`; `B: mayúscula` → roadblock text `Mayúscula`; `x: no es tipo` → note text `X: no es tipo`; `el proveedor no entrega la API` → note text `El proveedor no entrega la API` (`parse`)
examples: (TC-6355) `t: probar pagos en sandbox fri +jlopez` → due `2026-12-18`, text `Probar pagos en sandbox`, stakeholders `["jlopez"]`; `t: llamar jan 11` → due `2027-01-11`, text `Llamar`; `t: revisar contrato` → due `None`; `n: ácido` → text `Ácido` (`parse`)
examples: (TC-6356) `b: con next no fecha @maria` → text `Con next no fecha`, next `None`; `n: texto next` → text `Texto next`; `t: mañana` → text `Mañana`, due `None`; `t: llamar 9999-12-31` → text `Llamar 9999-12-31`, due `None` (`parse`)
examples: (TC-6357) `b: @maria next fri` → text `""`; `r:` → kind `resolved`, text `""` (`parse["r:"]`)
examples: (TC-6358) `b: algo @nadie` → `@nadie is not in the people directory — add them in People (@).`; `b: algo @ma` → `@ma matches more than one person — type more of the name.`; `b: algo @maria @luis` → `One owner per entry — keep one @name.` (`echo.unknown_owner`, `.ambiguous_owner`, `.many_owners`)
examples: (TC-6359) `n: algo +nadie` → `+nadie is not in the people directory — add them in People (@).`; `n: algo +ma` → `+ma matches more than one person — type more of the name.`; `+laura +laura` → `["laura"]` once; 21 distinct stakeholders → `Too many stakeholders — an entry takes at most 20.` (`echo.unknown_stake`, `.ambiguous_stake`, `messages.stake_many`)
examples: (TC-6352) raw `b: api\r\ncaída @maria` → cleaned `b: api caída @maria`; `n: hola\x07 mundo` → `n: hola mundo`; `n:\tuno\tdos` → `n: uno dos`; `t: mañana ñ` → `t: mañana ñ`; 250-character line → length `200`, tail `xxxx` (`clean.crlf`, `.control`, `.tabs`, `.unicode`, `.long_len`, `.long_tail`)

entries.current_stage
req: HLR-5717, LLR-5717.1
in: object project; date today
out: Stage? stage
func: NEW: the current-stage rule — among `models.project_stages(project)` in stored order the last whose readable `start` is on or before today and whose `end` is unreadable or on or after today; else the first whose readable `start` is after today; else the last stage; `None` when the project has no stages
module: taskboard/entries.py
examples: (TC-6364) project stages at `2026-11-01`/`2026-11-20` → `s1`; `2026-12-05` → `s2`; `2026-12-17` → `s3`; `2026-12-31`/`2027-02-01` → `s4` (`current_stage`)

entries.entry_target
req: HLR-5717, LLR-5717.1, LLR-5717.2
in: object board; tuple? selection; date today
out: tuple(object project, Stage stage, Entry? entry)? target
func: NEW: resolves the landing target from the selection in order — selected entry's project and its entry `stage`, selected stage's project and stage, selected task's project and `models.task_stage(task)`, focused project's `current_stage`, else the board's single non-archived project's `current_stage`; `None` when any has no readable stage, an unknown stage id, a task with no stage, or no selection on a multi-project board
module: taskboard/entries.py
examples: (TC-6364) selection project → project `p-portal`, stage `s3`; stage `s2` → stage `s2`; entry `e5` → stage `s2`; entry `e4` → stage `s3`; task `t-sso` → stage `s3`; unknown stage → `None`; none → `None` (`targets.project`, `.stage_s2`, `.entry_e5`, `.entry_e4`, `.task_t_sso`, `.unknown_stage`, `.none`)
examples: (TC-6365) a multi-project board with no selection, an unknown stage id or a selected task whose stage is `None` → no target, echo `select a stage, a task or a roadblock first` (`echo.no_target`)

strip.echo_entry
req: HLR-5714, HLR-5715, HLR-5716, HLR-5717, LLR-5713.3, LLR-5714.1, LLR-5714.2, LLR-5714.3, LLR-5714.4, LLR-5715.1, LLR-5715.2, LLR-5715.3, LLR-5716.1, LLR-5716.2, LLR-5716.3, LLR-5717.2, LLR-5717.3, LLR-5717.4, LLR-5717.5
in: object board; tuple? selection; str text; date today
out: Echo echo
func: NEW: pure preview and plan for the entry strip — resolves the target through `entries.entry_target` (no target → `messages.no_target`, ok false, no plan); parses through `entries.parse_entry`; empty text with kind other than `resolved` → `messages.cue`, ok false; first parse error → ok false; refuses `r:` without a selected open roadblock → `messages.resolve_needs_roadblock`; a note line on a selected open roadblock becomes a `followup` plan (parent roadblock id, next from the line or `None`, echo carries `clears «no follow-up»` when silent_days is not null); `r:` becomes a `resolved` plan with the exact `resolves «…» · open N days` / stays-blocked-or-back-on-track / stakeholder echo; a new roadblock without a readable next defaults to two working days on the project calendar (`dates.add_workdays` with `models.project_calendar`) and echoes `(2 wd, default)`, accepts no owner as `sin responsable`; note and task echoes/plans per LLR-5717.5; never writes the board or a file
module: taskboard/strip.py
examples: (TC-6368) `b: el proveedor no entrega los certificados @maria next mon +jlo` on stage `s3` → `roadblock «El proveedor no entrega los certificados» · in Integración (Portal Acme) · owner María Torres · follow-up Mon Dec 21 · stakeholder Jorge López <jlopez@pagosya.mx> · the stage turns blocked` (`echo.roadblock_owner_mail`)
examples: (TC-6360) `b: ambiente de QA caído` on stage `s3` → `roadblock «Ambiente de QA caído» · in Integración (Portal Acme) · sin responsable · follow-up Mon Dec 21 (2 wd, default) · the stage turns blocked` (`echo.roadblock_no_owner_default`); with Monday 2026-12-21 a holiday → `follow-up Tue Dec 22 (2 wd, default)` (`echo.roadblock_default_with_holiday`, `default_follow.with_holiday_monday`, `.with_holiday_label`)
examples: (TC-6368) `nota: acme pide facturación +laura` → `note «Acme pide facturación» · in Integración (Portal Acme) · Thu Dec 17 · stakeholder Laura Méndez <laura.mendez@acme.com>` (`echo.note`); `nota: avisar al soporte +pedro` → `note «Avisar al soporte» · in Integración (Portal Acme) · Thu Dec 17 · stakeholder Pedro Ruiz` (`echo.note_no_email_stakeholder`)
examples: (TC-6368) `t: probar pagos en sandbox fri +jlopez` → `new task «Probar pagos en sandbox» · in Integración (Portal Acme) · due Fri Dec 18 · stakeholder Jorge López <jlopez@pagosya.mx>` (`echo.task_with_due`); `t: revisar contrato` → `new task «Revisar contrato» · in Integración (Portal Acme) · no due` (`echo.task_no_due`)
examples: (TC-6361) `n: llamada al proveedor next fri` on entry `e4` → `follow-up on «El proveedor no entrega la API de pagos» · «Llamada al proveedor» · next follow-up Fri Dec 18 · clears «no follow-up»` (`echo.followup_next`); `n: sin fecha` → `follow-up on «El proveedor no entrega la API de pagos» · «Sin fecha» · no new date (add next <day>) · clears «no follow-up»` (`echo.followup_no_next`); on `e6` `n: revisado con luis next mon` → `follow-up on «Ambiente de QA caído» · «Revisado con luis» · next follow-up Mon Dec 21` (`echo.followup_followed`)
examples: (TC-6362) `r: servidor de QA reinstalado` on entry `e6` → `resolves «Ambiente de QA caído» · open 2 days · «Servidor de QA reinstalado» · Integración stays blocked (1 more)` (`echo.resolve_stays_blocked`); `r:` → `resolves «Ambiente de QA caído» · open 2 days · Integración stays blocked (1 more)` (`echo.resolve_blank_stays_blocked`); lone roadblock `r:` → `resolves «Ambiente de QA caído» · open 2 days · Integración back on track` (`echo.resolve_back_on_track`); `r: listo +laura` → `resolves «Ambiente de QA caído» · open 2 days · «Listo» · Integración stays blocked (1 more) · stakeholder Laura Méndez <laura.mendez@acme.com>` (`echo.resolve_with_stake`)
examples: (TC-6363) `r: listo` with selection stage `s3`, resolved entry `e3`, note entry `e5` or `None` → `r resolves the SELECTED roadblock: select it first`, ok `False`, no plan (`echo.resolve_no_roadblock`)
examples: (TC-6365) no target on a multi-project board → `select a stage, a task or a roadblock first`, ok `False`, no plan (`echo.no_target`)
examples: (TC-6357) empty line and `b: @maria next fri` → `b roadblock · n note · t task · r resolve — then what happened; @owner +stakeholder next <day>`, ok `False`, no plan (`echo.state_only_cue`, `echo.partial_cue`); `r:` on open roadblock `e6` → ok `True`, plan text `""` (`plans.resolved_blank.text`)
examples: (TC-6358) `b: algo @nadie` / `b: algo @ma` / `b: algo @maria @luis` → `@nadie is not in the people directory — add them in People (@).` / `@ma matches more than one person — type more of the name.` / `One owner per entry — keep one @name.` (`echo.unknown_owner`, `echo.ambiguous_owner`, `echo.many_owners`)
examples: (TC-6359) `n: algo +nadie` / `n: algo +ma` → `+nadie is not in the people directory — add them in People (@).` / `+ma matches more than one person — type more of the name.` (`echo.unknown_stake`, `echo.ambiguous_stake`)
examples: (TC-6366) `n: diseño entregado a desarrollo` with selection entry `e5` → plan kind `note`, project `p-portal`, stage `s2`, at `2026-12-17`, text `Diseño entregado a desarrollo`, owner `None`, next `None`, stakeholders `[]`, parent `None`, task_id `None` (`plans.note_s2`)
examples: (TC-6367) `t: probar pagos en sandbox fri +jlopez` → plan due `2026-12-18`, stakeholders `["jlopez"]`, stage `s3`; task fields `title Probar pagos en sandbox`, `project_id p-portal`, `phase Backlog`, `start_date 2026-12-17`, `due_date 2026-12-18`, `extra {"stage": "s3", "people": ["jlopez"]}` (`plans.task`, `plans.task_fields`)
examples: (TC-6361) `n: llamada al proveedor next fri` on `e4` → plan kind `followup`, parent `e4`, stage `s3`, at `2026-12-17`, text `Llamada al proveedor`, next `2026-12-18` (`plans.followup`); `n: sin fecha` → next `None` (`plans.followup_no_next`)
examples: (TC-6362) `r: servidor de QA reinstalado` on `e6` → plan kind `resolved`, parent `e6`, text `Servidor de QA reinstalado` (`plans.resolved`); `r:` → text `""` (`plans.resolved_blank`)
examples: (TC-6360) `b: el proveedor no entrega los certificados @maria next mon +jlo` → plan next `2026-12-21`, owner `maria`, stakeholders `["jlopez"]` (`plans.roadblock_owner`); `b: ambiente de QA caído` → owner `None`, next `2026-12-21` (`plans.roadblock_no_owner`)
examples: (TC-6350) long roadblock echo at 194 columns → `roadblock «El proveedor no entrega los certificados de la API de pagos ni la documentación técnica del servicio» · in Integración (Portal Acme) · owner María Torres · follow-up Mon Dec 21 · sta…` (`echo_cut.cut_194`, `echo_cut.cut_194_len` = 194 cells)

strip.WhenStrip.__init__
req: LLR-5713.2, LLR-5713.3, LLR-5713.6
in: WhenStrip self; object app = None; object task = None; Echo? echo = None; str kind = "due"
out: None
func: CHANGED: accepts `kind="entry"` besides due/add — placeholder `ENTRY_PLACEHOLDER` (`messages.placeholder`), three rows (height 3, hint row created), `WhenStripInput`, echo row and hint row; due and add behavior stays
module: taskboard/strip.py
examples: (AT-5713) kind `entry` → placeholder `b: el proveedor no entrega la API @maria next fri` (`placeholder`), height `3`, hint row present; kind `due` keeps height `2` and placeholder `""`
examples: (TC-6353) kind `entry` → `WhenStripInput` focused; key names `colon`, `at`, `plus`, `b`, `space` insert `:`, `@`, `+`, `b` as text and run no seat action

strip.WhenStrip.add_hint
req: LLR-5713.3
in: WhenStrip self
out: str plain
func: CHANGED: for kind `entry`, `keymap.key_line` of the pairs `b: roadblock · n: note · t: task · r: resolve · @ owner · + stakeholder · next <day> · ↵ log it · esc close` (no `⇥ form`) at the content width; add/due hints stay
module: taskboard/strip.py
examples: (TC-6350) entry hint at 194 and 118 columns → `b: roadblock   n: note   t: task   r: resolve   @ owner   + stakeholder   next <day>   ↵ log it   esc close` (`hint.plain_194`, `hint.plain_118`)

strip.WhenStrip.on_mount
req: LLR-5713.2, LLR-5713.3, LLR-5713.4, LLR-5713.6
in: WhenStrip self
out: None
func: CHANGED: for kind `entry` calls `app._on_entry_changed` with the input value (else paints the echo), paints the entry hint, puts the cursor at the end and focuses the input; add/due paths stay
module: taskboard/strip.py
examples: (AT-5713) `E` opens the entry strip → focus on `WhenStripInput`, `when_input.value` `""`, echo row `b roadblock · n note · t task · r resolve — then what happened; @owner +stakeholder next <day>` (`messages.cue`), hint row `hint.plain_194`
examples: (TC-6353) entry input focused on Windows Terminal, keys `colon`, `at`, `plus`, `b`, `space` → line holds `:`, `@`, `+`, `b`; focus stays on the input and no `edit`/`add_task`/`focus_cycle` runs

strip.WhenStrip.on_resize
req: LLR-5713.3
in: WhenStrip self; object event
out: None
func: CHANGED: for kind `entry` recomputes the pure echo through `app._on_entry_changed(self.when_input.value)` and repaints the hint at the new width; add/due paths stay
module: taskboard/strip.py
examples: (TC-6350) entry strip resized to 194 columns → echo cut to 194 cells ending `…` (`echo_cut.cut_194_len`), hint equals `hint.plain_194`

strip.WhenStrip.on_input_changed
req: LLR-5713.3, HLR-5714, HLR-5715
in: WhenStrip self; Input.Changed event
out: None
func: CHANGED: for kind `entry` calls `app._on_entry_changed(event.value)`; due calls `_on_when_changed`, add `_on_add_changed`; writes nothing
module: taskboard/strip.py
examples: (AT-5714) typing in the entry strip → the app recomputes `strip.echo_entry`; empty input shows `messages.cue`, `b: @maria next fri` shows `messages.cue` (`echo.state_only_cue`, `echo.partial_cue`)

strip.WhenStrip.on_input_submitted
req: LLR-5713.4, LLR-5719.1
in: WhenStrip self; Input.Submitted event
out: None
func: CHANGED: stops the event; for kind `entry` calls `app._commit_entry(event.value)` (recomputing the echo there); add/due paths stay
module: taskboard/strip.py
examples: (AT-5719) `enter` in the entry strip → `_commit_entry` runs once; a refused line leaves the strip open and focused

strip.WhenStrip.action_submit
req: LLR-5713.4, LLR-5719.1
in: WhenStrip self
out: None
func: CHANGED: for kind `entry` calls `app._commit_entry(self.when_input.value)`; `enter` and `ctrl+m` reach the same commit; add/due paths stay
module: taskboard/strip.py
examples: (TC-6351) `enter` and `ctrl+m` in the entry strip → each commits one entry through `_commit_entry`; no `TaskDetails` modal opens

strip.WhenStrip.action_close
req: LLR-5713.4
in: WhenStrip self
out: None
func: CHANGED: for kind `entry`, `esc` closes unchanged through `app._on_entry_cancelled` (which clears via `_close_when_strip`); due/add paths stay
module: taskboard/strip.py
examples: (TC-6351) `E`, typed `n: algo`, `esc` → strip closed, no board write, selection and focus unchanged

strip.WhenStrip._paint_echo
req: LLR-5713.3
in: WhenStrip self
out: None
func: CHANGED: the entry echo uses the same markup-inert Rich `Text` and `_cut` to the strip's content width (`…` as last cell when wider); due/add stay
module: taskboard/strip.py
examples: (TC-6350) long roadblock echo at 194 columns → the 194-cell line ending `…` (`echo_cut.cut_194`, `echo_cut.cut_194_len`)

TaskboardApp.action_entry_strip
req: HLR-5713, LLR-5713.2
in: TaskboardApp self
out: None
func: NEW: `E` — returns when a modal, `BoardsHome`, capture view, `AddedList`, another strip (`_when_strip` set) or a non-main screen is open; on the main screen builds `strip.echo_entry(self.board, self._entry_selection(), "", date.today())` and mounts one `strip.WhenStrip(self, None, echo=echo, kind="entry")` after `#viewport`; never a modal and never a second strip
module: taskboard/app.py
examples: (AT-5713) `E` on gantt and kanban → one `WhenStrip` of kind `entry`, input value `""`, focus on its input, placeholder `b: el proveedor no entrega la API @maria next fri` (`placeholder`), no modal; `E` again or while the due/add strip is open leaves one strip
examples: (AT-5713) `E` on the home, a modal, the capture view or the Added list → no strip opens

TaskboardApp._entry_selection
req: HLR-5717, LLR-5717.1
in: TaskboardApp self
out: tuple? selection
func: NEW: builds the pure selection tuple in the fixed order — `("entry", project_id, selected_entry_id)` when the id names an entry on the board, `("stage", project_id, selected_stage_id)` when the id names a stage on the board, `("task", selected_task_id)` for the selected task, `("project", focused_project_id)` for the focused project, else `None`
module: taskboard/app.py
examples: (AT-5717) `selected_entry_id` `e5` on `p-portal` → `("entry", "p-portal", "e5")`, target stage `s2` (`targets.entry_e5`); `selected_stage_id` `s2` → `("stage", "p-portal", "s2")`, target stage `s2` (`targets.stage_s2`); focused project `p-portal` → target stage `s3` (`targets.project`); no selection on the multi-project board → `None` (`targets.none`)

TaskboardApp.__init__
req: LLR-5717.1
in: TaskboardApp self; object board_path = None; float team_sync_interval = 1800.0; object registry = None
out: None
func: CHANGED: also initialises `self.selected_entry_id = None` and `self.selected_stage_id = None` (the selection seam incG3's log will set); every other session field stays
module: taskboard/app.py
examples: (AT-5717) a fresh app → `selected_entry_id` `None`, `selected_stage_id` `None`; `selected_task_id` `None`

TaskboardApp.switch_board
req: LLR-5717.1
in: TaskboardApp self; str bid
out: None
func: CHANGED: also resets `selected_entry_id` and `selected_stage_id` to `None` on a board switch; other resets stay
module: taskboard/app.py
examples: (AT-5717) `selected_entry_id` `e4` and `selected_stage_id` `s3` set, then `switch_board` to board B → both `None`

TaskboardApp._on_entry_changed
req: HLR-5714, HLR-5715, LLR-5713.3
in: TaskboardApp self; str text
out: None
func: NEW: reads the open entry strip, recomputes `strip.echo_entry(self.board, self._entry_selection(), text, date.today())`, paints it through `widget.paint_echo(echo)` and writes nothing
module: taskboard/app.py
examples: (AT-5713) text `b: @maria next fri` → echo `b roadblock · n note · t task · r resolve — then what happened; @owner +stakeholder next <day>` with ok `False` (`echo.partial_cue`)
examples: (AT-5715) text `b: el proveedor no entrega los certificados @maria next mon +jlo` with `s3` selected → echo `roadblock «El proveedor no entrega los certificados» · in Integración (Portal Acme) · owner María Torres · follow-up Mon Dec 21 · stakeholder Jorge López <jlopez@pagosya.mx> · the stage turns blocked` (`echo.roadblock_owner_mail`)

TaskboardApp._on_when_changed
req: LLR-5713.3, HLR-5714, HLR-5715
in: TaskboardApp self; str text
out: None
func: CHANGED: dispatches on the mounted strip's kind — kind `entry` calls `_on_entry_changed(text)`; due keeps `strip.echo_due`; add stays `_on_add_changed`
module: taskboard/app.py
examples: (AT-5713) typing in the entry strip → `_on_entry_changed` paints the entry echo; the due echo is not computed

TaskboardApp._commit_entry
req: HLR-5711, HLR-5716, HLR-5717, HLR-5719, LLR-5711.1, LLR-5716.1, LLR-5716.2, LLR-5717.3, LLR-5717.4, LLR-5719.1, LLR-5719.2, LLR-5719.4
in: TaskboardApp self; str text
out: None
func: NEW: recomputes `strip.echo_entry`; a not-`ok` echo changes nothing and keeps the strip open and focused; on `ok` applies the `EntryPlan` to the target project — appends one entry to `project.extra["entries"]` with the ten `constants.entry_keys` in order (stage, at today, non-empty unique id, kind, text, owner, next, stakeholders, parent, task_id), for kind `task` appends the entry then creates the task through `Board.add_task` (title the text, project_id, board's first phase, start_date today, due_date the trailing date or null, `extra["stage"]` the target stage, `extra["people"]` the stakeholders when any, `created` stamp) and records its id as the entry's `task_id`; saves the board once; pushes one `"entry"` undo record; closes the strip through `_close_when_strip`; refreshes the view; passes the exact outcome to `_outcome(outcome, undo=True)`; on `OSError`/`PermissionError` restores the board in memory (removes the appended entry and any task), leaves the undo stack as before Enter, keeps the strip open and focused, warns `Could not save the board: <reason>` with severity warning and markup off, and never raises
module: taskboard/app.py
examples: (AT-5711) `b: el proveedor no entrega los certificados @maria next mon +jlo` on `s3` → `project.extra["entries"]` gains one object with keys `id stage kind at text owner next stakeholders parent task_id` equal `stored.roadblock` except its generated id; a project with no entries gains no `entries` key
examples: (AT-5717) `nota: acme pide facturación +laura` on `s3` → entry equals `stored.note` with a unique non-empty id; note on selected entry `e5` lands stage `s2`, at `2026-12-17`, text `Diseño entregado a desarrollo`, owner/next/parent/task_id `None`, stakeholders `[]` (`plans.note_s2`); two commits get distinct non-empty ids
examples: (AT-5717) `t: probar pagos en sandbox fri +jlopez` → task equals `plans.task_fields` (`title Probar pagos en sandbox`, `project_id p-portal`, `phase Backlog`, `start_date 2026-12-17`, `due_date 2026-12-18`, `extra {stage: s3, people: [jlopez]}`) with a `created` stamp, entry equals `stored.task` except id and `task_id` with `task_id` == task.id
examples: (AT-5716) `n: llamada al proveedor next fri` on selected open `e4` → follow-up plan parent `e4`, stage `s3`, at `2026-12-17`, text `Llamada al proveedor`, next `2026-12-18` (`plans.followup`); `n: sin fecha` → next `None` (`plans.followup_no_next`); `r: servidor de QA reinstalado` on `e6` → resolved plan parent `e6`, text `Servidor de QA reinstalado` (`plans.resolved`); `r:` → text `""` (`plans.resolved_blank`)
examples: (AT-5719) roadblock/no-owner/note/follow-up/resolved/task commits → outcomes `Logged roadblock «El proveedor no entrega los certificados» · Integración is blocked`, `Logged roadblock «Ambiente de QA caído» · Integración is blocked · sin responsable`, `Noted «Diseño entregado a desarrollo» · Diseño`, `Follow-up on «El proveedor no entrega la API de pagos» · next Fri Dec 18`, `Follow-up on «El proveedor no entrega la API de pagos»`, `Resolved «Ambiente de QA caído»`, `Added task «Probar pagos en sandbox» · Integración` (`outcomes.*`); status lines append ` · u undo` (`outcomes.status_line.roadblock_owner`, `.task`); one undo record each, no toast
examples: (AT-5719) a cue/`no_target`/`resolve_no_roadblock` refusal on `enter` → board bytes, entries and undo stack unchanged, strip open and focused
examples: (AT-5719) `Board.save`/`save_atomic` raises `PermissionError` on a note commit and a `t:` commit → in-memory entries/tasks and undo stack identical to before Enter, strip open and focused, one warning notice starting `Could not save the board: ` (`messages.save_failure_prefix`), no exception raises

TaskboardApp._on_when_submitted
req: LLR-5713.4, LLR-5719.1
in: TaskboardApp self; str text
out: None
func: CHANGED: when the mounted strip is kind `entry` calls `_commit_entry(text)`; due keeps the echo_due/commit_when/close-or-refocus path; add stays
module: taskboard/app.py
examples: (AT-5719) `enter` in the entry strip → `_commit_entry` runs once; on a refused echo the strip stays open and focused and no board write happens

TaskboardApp.action_undo
req: HLR-5719, LLR-5719.3, LLR-5719.5
in: TaskboardApp self
out: None
func: CHANGED: adds the `"entry"` record branch before the task fall-through — removes exactly the recorded entry (for `task` also removes the task it created, clearing `selected_task_id` when it named that task), saves the board, pops the record, refreshes and calls `_outcome(text, undo=False)` with `Undone — the entry left <stage>.` or `Undone — the task and its entry left <stage>.`; a stale record whose project/entry is gone is skipped with no write, continuing down the stack; on `OSError`/`PermissionError` restores the board in memory (entry and any task back at original positions), re-pushes the record, warns `Could not save the board: <reason>` warning/markup off and never raises; shipped branches stay
module: taskboard/app.py
examples: (AT-5719) after roadblock, note, follow-up or resolved commit, one `u` → removes only that entry; status line `Undone — the entry left Integración.` (`undo.roadblock`, `undo.resolved`), no ` · u undo`; a resolved roadblock is open again and a followed roadblock's next/silence reverts
examples: (AT-5719) after a task commit, one `u` → removes the task and its entry; status line `Undone — the task and its entry left Integración.` (`undo.task`), no ` · u undo`
examples: (AT-5719) a record whose entry was removed by hand → skipped with no write, continuing down the stack
examples: (AT-5719) save raises `PermissionError` on `u` after a note commit and after a `t:` commit → entry/task back in memory at original positions, undo stack still holds the record, one warning notice `Could not save the board: ` (`messages.save_failure_prefix`), no raise; a second `u` after the save is fixed removes it

KEYMAP
req: LLR-5713.1
in: none
out: tuple[Key, ...] rows
func: CHANGED: adds one row after `add_task` — `Key("E", "E", "entry_strip", "Entry", primary=True, group="task")`, live in every view (`views=None`), shown on the primary key bar after `a Add`; no other row changes (`e` stays Edit)
module: taskboard/keymap.py
examples: (TC-6348) row for `E` → keys `E`, show `E`, action `entry_strip`, label `Entry`, universal `False`, priority `False`, views `None`, primary `True`, group `task`, bar `True` (`key_row`); primary bar token `E Entry` (`key_token`)

## Entities

[Data: project.extra entries]
in: list[dict]
desc: each project's stored entries under `project.extra["entries"]` — JSON objects with the ten `constants.entry_keys` in order, written only when at least one entry exists, read only through `entries.project_entries`
sequence:
  entryCommit: TaskboardApp._commit_entry wins → entries.project_entries
  entryUndo: TaskboardApp.action_undo wins → entries.project_entries

[Data: strip.EntryPlan]
in: dict
desc: the commit payload carried in `Echo.plan` when the entry echo is ok — `kind`, `project_id`, `stage`, `at`, `text`, `owner`, `next`, `stakeholders`, `parent`, `task_id`, plus `due` for a task; fields match `plans.*` in `examples.json`

[Data: TaskboardApp.selected_entry_id]
in: str?
desc: selected entry id for the landing selection; `None` in incG2 (initialised in `__init__` and reset on board switch), set by incG3's drawn log, read by `_entry_selection`

[Data: TaskboardApp.selected_stage_id]
in: str?
desc: selected stage id for the landing selection; `None` in incG2 (initialised in `__init__` and reset on board switch), set by incG3's drawn log, read by `_entry_selection`

[Data: TaskboardApp._undo_stack]
in: list[dict]
desc: session LIFO; now also holds one `"entry"` record per committed entry carrying the project, entry id and any created task id, reversed by `TaskboardApp.action_undo`

[Interface: KEYMAP]
desc: the one key seat; gains the `E` row after `add_task` (`E Entry`, primary, group task, every view); `E` is free on the snapshot and the batch-5 tree, lowercase `e` remains Edit; Windows fallback `Y` recorded in §8
offers: (TC-6348) "E Entry" → TaskboardApp.action_entry_strip

## Edges

entries.open_roadblocks ──▶ entries.project_entries
entries.stage_blocked ──▶ entries.open_roadblocks
entries.parse_entry ──▶ strip.clean_line
entries.day_label ──▶ entries.mon_d
entries.current_stage ──▶ [Interface: I-G1-1 project_stages]
entries.entry_target ──▶ entries.current_stage
entries.entry_target ──▶ entries.project_entries
strip.echo_entry ──▶ entries.entry_target
strip.echo_entry ──▶ entries.parse_entry
strip.echo_entry ──▶ entries.open_roadblocks
strip.echo_entry ──▶ entries.stage_blocked
strip.echo_entry ──▶ entries.day_label
strip.WhenStrip.__init__ ──▶ strip.ENTRY_PLACEHOLDER
strip.WhenStrip.add_hint ──▶ keymap.key_line
strip.WhenStrip.on_mount ──▶ TaskboardApp._on_entry_changed
strip.WhenStrip.on_mount ──▶ strip.WhenStrip._paint_echo
strip.WhenStrip.on_resize ──▶ TaskboardApp._on_entry_changed
strip.WhenStrip.on_resize ──▶ strip.WhenStrip._paint_echo
strip.WhenStrip.on_input_changed ──▶ TaskboardApp._on_entry_changed
strip.WhenStrip.on_input_submitted ──▶ TaskboardApp._commit_entry
strip.WhenStrip.action_submit ──▶ TaskboardApp._commit_entry
strip.WhenStrip.action_close ──▶ TaskboardApp._close_when_strip
strip.WhenStrip._paint_echo ──▶ strip._cut
TaskboardApp.action_entry_strip ──▶ strip.echo_entry
TaskboardApp.action_entry_strip ──▶ strip.WhenStrip
TaskboardApp._entry_selection ──▶ [Data: TaskboardApp.selected_entry_id]
TaskboardApp._entry_selection ──▶ [Data: TaskboardApp.selected_stage_id]
TaskboardApp.switch_board ──▶ [Data: TaskboardApp.selected_entry_id]
TaskboardApp.switch_board ──▶ [Data: TaskboardApp.selected_stage_id]
TaskboardApp._on_when_changed ──▶ TaskboardApp._on_entry_changed
TaskboardApp._on_entry_changed ──▶ strip.echo_entry
TaskboardApp._on_entry_changed ──▶ strip.WhenStrip._paint_echo
TaskboardApp._on_when_submitted ──▶ TaskboardApp._commit_entry
TaskboardApp._commit_entry ──▶ strip.echo_entry
TaskboardApp._commit_entry ──▶ [Data: project.extra entries]
TaskboardApp._commit_entry ──▶ [Data: strip.EntryPlan]
TaskboardApp._commit_entry ──▶ TaskboardApp._close_when_strip
TaskboardApp._commit_entry ──▶ TaskboardApp._outcome
TaskboardApp._commit_entry ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.action_undo ──▶ [Data: project.extra entries]
TaskboardApp.action_undo ──▶ [Data: TaskboardApp._undo_stack]
TaskboardApp.action_undo ──▶ TaskboardApp._outcome
TaskboardApp.action_undo ──▶ entries.open_roadblocks
[Interface: KEYMAP] ──▶ TaskboardApp.action_entry_strip
[Data: project.extra entries] ──▶ entries.project_entries

### Requirement coverage
> HLR-5711 → entries.project_entries, TaskboardApp._commit_entry
> HLR-5712 → entries.open_roadblocks, entries.stage_blocked
> HLR-5713 → TaskboardApp.action_entry_strip, strip.WhenStrip.__init__, strip.WhenStrip.on_mount, strip.WhenStrip.add_hint, strip.WhenStrip._paint_echo, KEYMAP
> HLR-5714 → entries.parse_entry, strip.echo_entry, TaskboardApp._on_entry_changed, TaskboardApp._on_when_changed
> HLR-5715 → entries.parse_entry, strip.echo_entry, entries.day_label, TaskboardApp._on_entry_changed
> HLR-5716 → entries.open_roadblocks, entries.stage_blocked, strip.echo_entry, TaskboardApp._commit_entry
> HLR-5717 → entries.current_stage, entries.entry_target, TaskboardApp._entry_selection, TaskboardApp._commit_entry, strip.echo_entry
> HLR-5719 → TaskboardApp._commit_entry, TaskboardApp.action_undo, TaskboardApp._outcome
> LLR-5711.1 → TaskboardApp._commit_entry
> LLR-5711.2 → entries.project_entries
> LLR-5711.3 → entries.project_entries
> LLR-5711.4 → entries.project_entries
> LLR-5712.1 → entries.open_roadblocks
> LLR-5712.2 → entries.open_roadblocks
> LLR-5712.3 → entries.stage_blocked
> LLR-5713.1 → KEYMAP
> LLR-5713.2 → TaskboardApp.action_entry_strip, strip.WhenStrip.__init__, strip.WhenStrip.on_mount
> LLR-5713.3 → strip.echo_entry, strip.WhenStrip.add_hint, strip.WhenStrip._paint_echo, strip.WhenStrip.on_input_changed, strip.WhenStrip.on_resize, TaskboardApp._on_entry_changed, TaskboardApp._on_when_changed
> LLR-5713.4 → strip.WhenStrip.on_input_submitted, strip.WhenStrip.action_submit, strip.WhenStrip.action_close, strip.WhenStrip.on_mount, TaskboardApp._on_when_submitted
> LLR-5713.5 → entries.parse_entry, strip.clean_line
> LLR-5713.6 → strip.WhenStrip.__init__, strip.WhenStrip.on_mount, strip.WhenStripInput._on_key
> LLR-5714.1 → entries.parse_entry, strip.echo_entry
> LLR-5714.2 → entries.parse_entry, strip.echo_entry
> LLR-5714.3 → entries.parse_entry, strip.echo_entry
> LLR-5714.4 → entries.parse_entry, strip.echo_entry, TaskboardApp._commit_entry
> LLR-5715.1 → entries.parse_entry, strip.echo_entry
> LLR-5715.2 → entries.parse_entry, strip.echo_entry
> LLR-5715.3 → entries.day_label, strip.echo_entry
> LLR-5716.1 → strip.echo_entry, TaskboardApp._commit_entry, entries.open_roadblocks
> LLR-5716.2 → strip.echo_entry, TaskboardApp._commit_entry, entries.open_roadblocks, entries.stage_blocked
> LLR-5716.3 → strip.echo_entry
> LLR-5717.1 → entries.current_stage, entries.entry_target, TaskboardApp._entry_selection, TaskboardApp.__init__, TaskboardApp.switch_board
> LLR-5717.2 → entries.entry_target, strip.echo_entry
> LLR-5717.3 → entries.project_entries, TaskboardApp._commit_entry, strip.echo_entry
> LLR-5717.4 → strip.echo_entry, TaskboardApp._commit_entry
> LLR-5717.5 → entries.day_label, entries.mon_d, strip.echo_entry
> LLR-5719.1 → strip.WhenStrip.on_input_submitted, strip.WhenStrip.action_submit, TaskboardApp._commit_entry, TaskboardApp._on_when_submitted
> LLR-5719.2 → TaskboardApp._commit_entry, TaskboardApp._outcome
> LLR-5719.3 → TaskboardApp.action_undo, TaskboardApp._outcome
> LLR-5719.4 → TaskboardApp._commit_entry
> LLR-5719.5 → TaskboardApp.action_undo
