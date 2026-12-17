# Validation — incD1, images and URLs in the pad (batch 2026-12-11-batch-02)

**Verdict: validated.** No BLOCKER or MAJOR is open.
- E3: 1 BLOCKER and 5 MAJOR, fixed in the design (`../00-e3-rulings.md`).
- E5: 1 MAJOR, fixed test first (R-E5-1). The fix found a real defect: the store's `_shape`
  never wrote the optional `urls` to disk.
- Batch end: R-BE-5. A long title used to push the link and image counts past the rail's cut;
  now the title is cut and the counts stay whole (TC-5734).

## Runs

| run | tree | result | evidence |
|---|---|---|---|
| E4 RED on base | `c58f5bc`-based tree + the incD1 tests | 18 failed for their reason; 17 passed (the Windows and macOS branches already held); 2 skipped | `evidence/e4-tester-handback.md` |
| E4 GREEN, integrated | `38d9026` | 37 incD1 tests passed | `evidence/e4-implementer-handback.md` |
| E4 full suite | `38d9026` | 4712 passed, 5 pre-existing failures | `evidence/full-suite-integrated.txt` |
| E4 mutants | scratch copies, 32 E1 negative controls | 31 killed; NC-5505.1 survived its TC and was killed by AT-5501 in the ruled re-run: 32/32 | `evidence/e4-incD1-mutants.txt` |
| E5 fix RED → GREEN | R-E5-1's tests (TC-5727 models a pre-incD1 record, TC-5733 hostile urls) | RED, then GREEN; capture suites 346 passed | `steps.log` |
| R-BE-5 RED → GREEN | `b659e30` + TC-5734, then `05c60e8` | RED 1; GREEN, capture family 327 passed | `../evidence/batch-end-fixes.md` |
| captures | real app, `../evidence/capture_batch4.py`, 196x62 and 194x29 | note 2's `↗ 2 links` beside its cut title; the pad's URLs underlined | `../evidence/captures/pad-*.png` |
| batch-end full suite | the final tree | see the batch end | `../evidence/full-suite-final.txt` |

Mutant score: 32/32.

## Windows

The owner chose "tests plus your review". The Win32 clipboard path is unchanged and covered by
tests that fake each platform. A real Windows run is the owner's manual checklist on the review
page: paste text, a URL and an image in the pad.

## Not run

- A real Windows or macOS clipboard: platform-faked tests only, as the owner decided.
- A PNG of a real terminal window: the captures are headless SVG through rsvg-convert.
