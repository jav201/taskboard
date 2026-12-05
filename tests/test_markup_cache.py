"""The bounded Rich parse cache must preserve `_strip`'s exact semantics."""

from __future__ import annotations

import pytest
from rich.errors import MarkupError
from rich.text import Text

import kg_board
from taskboard import views


@pytest.fixture(autouse=True)
def _clear_strip_cache():
    views._strip_success.cache_clear()
    yield
    views._strip_success.cache_clear()


def test_repeated_markup_uses_one_actual_rich_parse(monkeypatch):
    real_from_markup = views.Text.from_markup
    calls = []

    def counted_from_markup(markup, **kwargs):
        calls.append((markup, kwargs))
        return real_from_markup(markup, **kwargs)

    monkeypatch.setattr(views.Text, "from_markup", counted_from_markup)
    markup = "[bold red]cached[/bold red]"

    assert views._strip(markup) == "cached"
    assert views._strip(markup) == "cached"
    assert calls == [(markup, {"emoji": False})]
    info = views._strip_success.cache_info()
    assert (info.hits, info.misses, info.currsize) == (1, 1, 1)


@pytest.mark.parametrize(("markup", "expected"), [
    ("[bold red]Hello[/bold red]", "Hello"),
    (r"\[bold]literal\[/bold]", "[bold]literal[/bold]"),
    ("[dim]e\u0301tape \U0001F468\u200D\U0001F692 :bug:[/dim]",
     "e\u0301tape \U0001F468\u200D\U0001F692 :bug:"),
    ("[bold]unfinished", "unfinished"),
    ("unfinished [bold", "unfinished [bold"),
])
def test_cached_output_matches_rich_parsing(markup, expected):
    assert Text.from_markup(markup, emoji=False).plain == expected
    assert views._strip(markup) == expected
    assert views._strip(markup) == expected


@pytest.mark.parametrize("raw", [
    "[bold]literal[/bold]",
    "literal [brackets] and [?]",
    "\\[bold]",
    "\\\\[bold]",
    "\\\\\\[bold]",
    "\\[not a tag",
    "\\\\[not a tag",
    "tail\\",
    "tail\\\\",
])
def test_literal_markup_round_trips_exact_raw_output(raw):
    markup = views._literal(raw)
    assert Text.from_markup(markup, emoji=False).plain == raw
    assert views._strip(markup) == raw


@pytest.mark.parametrize("markup", ["a]b[/]", "[bold]x[/italic]"])
def test_malformed_markup_returns_the_original_without_caching_the_fallback(markup):
    with pytest.raises(MarkupError):
        Text.from_markup(markup, emoji=False)

    assert views._strip(markup) == markup
    assert views._strip(markup) == markup
    info = views._strip_success.cache_info()
    assert (info.hits, info.misses, info.currsize) == (0, 2, 0)


def test_transient_parser_failure_is_retried_then_success_is_cached(monkeypatch):
    real_from_markup = views.Text.from_markup
    calls = []

    def fail_once(markup, **kwargs):
        calls.append((markup, kwargs))
        if len(calls) == 1:
            raise RuntimeError("transient parser failure")
        return real_from_markup(markup, **kwargs)

    monkeypatch.setattr(views.Text, "from_markup", fail_once)
    markup = "[bold]eventual success[/bold]"

    assert views._strip(markup) == markup
    failed = views._strip_success.cache_info()
    assert (failed.hits, failed.misses, failed.currsize) == (0, 1, 0)

    assert views._strip(markup) == "eventual success"
    succeeded = views._strip_success.cache_info()
    assert (succeeded.hits, succeeded.misses, succeeded.currsize) == (0, 2, 1)

    assert views._strip(markup) == "eventual success"
    cached = views._strip_success.cache_info()
    assert (cached.hits, cached.misses, cached.currsize) == (1, 2, 1)
    assert calls == [(markup, {"emoji": False})] * 2


def test_cache_is_a_precise_256_entry_lru():
    maxsize = views._strip_success.cache_info().maxsize
    assert maxsize == 256
    rows = [f"[dim]row-{index}[/]" for index in range(maxsize + 1)]

    for index, markup in enumerate(rows[:maxsize]):
        assert views._strip(markup) == f"row-{index}"
    filled = views._strip_success.cache_info()
    assert (filled.hits, filled.misses, filled.currsize) == (0, maxsize, maxsize)

    assert views._strip(rows[0]) == "row-0"
    promoted = views._strip_success.cache_info()
    assert (promoted.hits - filled.hits, promoted.misses - filled.misses) == (1, 0)

    assert views._strip(rows[maxsize]) == f"row-{maxsize}"
    inserted = views._strip_success.cache_info()
    assert (inserted.hits - promoted.hits, inserted.misses - promoted.misses) == (0, 1)
    assert inserted.currsize == maxsize

    assert views._strip(rows[0]) == "row-0"
    retained = views._strip_success.cache_info()
    assert (retained.hits - inserted.hits, retained.misses - inserted.misses) == (1, 0)

    assert views._strip(rows[1]) == "row-1"
    evicted = views._strip_success.cache_info()
    assert (evicted.hits - retained.hits, evicted.misses - retained.misses) == (0, 1)

    assert views._strip(rows[maxsize]) == f"row-{maxsize}"
    final = views._strip_success.cache_info()
    assert (final.hits - evicted.hits, final.misses - evicted.misses) == (1, 0)
    assert final.currsize == maxsize


def test_gantt_trace_fits_cache_and_identical_second_pass_adds_no_misses(tmp_path):
    board = kg_board.build(tmp_path / "board.json")

    def trace():
        return [views.render_gantt(board, False, "tw3", kg_board.TODAY,
                                   width=118, height=40, line_map={}, tick=tick)
                for tick in range(100)]

    cold_frames = trace()
    cold = views._strip_success.cache_info()
    assert 128 < cold.misses <= 256
    assert cold.currsize == cold.misses
    assert cold.hits > 0

    warm_frames = trace()
    warm = views._strip_success.cache_info()
    assert warm.misses == cold.misses
    assert warm.hits > cold.hits
    assert warm.currsize == cold.currsize
    assert warm_frames == cold_frames
