# incC3 — E4 deviations and integration rulings

The implementer and tester are DeepSeek v4 Pro (Hermes), each in its own worktree from
`bb3a9e5`. Integration is by git merge of their branches (`bfb2a06`, `a91532e`), and the
integrator is Opus 5.5.

## The implementer's deviation (`evidence/e4-implementer-handback.md`)

- `ProjectModal(..., board_hint: str | None = None)`: the graph pinned it required.
  **Accepted:** `test_modal_keys.py` builds `ProjectModal()` with no arguments, and both product
  callers pass the hint (I-C3-2), so the default is only for that test.

## Integration rulings

- **R-E4-4 — the code slot goes after the row's indent, before the title.** The implementer put it
  before the indent (`IN   Alpha`). The approved mock P2-A and the graph say "before its title"
  (`   IN Build API`), so it is now `  IN Alpha`, and on a milestone row ` ◆ IN Launch`. TC-5641,
  TC-5645 and AT-5423 found it.
- **The tester's AT-5423 helper `_bg` could never match.** It looked for `#1a1d22` in
  `str(style)`, which rich spells `rgb(26,29,34)`, so it would have read "no shading" on any frame.
  It now compares the painted background colour. With that fix the test asserts the exact column
  sets: India's row {5, 6, 8}, and B's row and the ruler {0, 5, 6}.

## Result

`tests/test_team_country.py` and `tests/test_team_country_app.py`: 31 passed. The RED on base is in
`evidence/e4-tester-handback.md` (24 failed, for the right reasons).
