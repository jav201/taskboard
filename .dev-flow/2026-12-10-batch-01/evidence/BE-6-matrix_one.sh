#!/bin/sh
# one pinned day: the HEAD (old) tests and the fixed tests, each line one verdict
d="$1"; cd /home/javierg/github/taskboard
P=.dev-flow/2026-12-10-batch-01/evidence
run() { TB_TODAY=$d PYTHONPATH=$P PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -q -p no:cacheprovider -p pin_today_plugin "$@" 2>&1 | tail -1; }
old=$(run tests/test_app_base_tmp.py tests/test_cascade_app_base_tmp.py tests/test_chainmap_app_base_tmp.py -k "due_bump or cascade or AT_60 or TC_63 or AT_802")
new=$(run tests/test_app.py tests/test_cascade_app.py tests/test_chainmap_app.py -k "due_bump or cascade or AT_60 or TC_63 or AT_802")
printf '%s %s | old tests: %s | fixed tests: %s\n' "$d" "$(date -d $d +%a)" "$old" "$new"
