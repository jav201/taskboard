"""Probe: the gantt emptiness metric with the gap unit written as on base (`Nd`), to see
whether the two extra cells of ` wd` explain the 29.51 > 29.5."""
import importlib, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "tests"))
import test_gantt as tg
from taskboard import views

def test_probe(monkeypatch, tmp_path):
    real = views.plan_finish_text
    monkeypatch.setattr(views, "plan_finish_text",
                        lambda end, due, cal: real(end, due, cal).replace(" wd ", "d "))
    tg.test_emptiness_is_bounded_where_the_content_could_actually_fill_the_screen(tmp_path)
    tg.test_more_data_no_longer_produces_less_screen(tmp_path)
