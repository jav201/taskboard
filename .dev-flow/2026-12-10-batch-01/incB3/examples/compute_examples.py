"""Compute the working-day examples quoted in incB3/01-requirements.md (stdlib only).

A reference restatement of the rules R-E1-6..9 (Monday to Friday, no holidays yet), so
the thresholds are computed, never typed.
"""
import json
from datetime import date, timedelta

def work(d):
    return d.weekday() < 5

def add_wd(d, n):
    step = 1 if n > 0 else -1
    while n:
        d += timedelta(step)
        if work(d):
            n -= step
    return d

def wd_between(a, b):
    """Working days in (a, b]; negative, mirrored, when b < a."""
    if b < a:
        return -wd_between(b, a)
    return sum(1 for i in range(1, (b - a).days + 1) if work(a + timedelta(i)))

def back(d):
    while not work(d):
        d -= timedelta(1)
    return d

def first_after(d):
    return add_wd(d, 1)

def gap(end, due):
    n = wd_between(back(end), back(due))
    return f"{n} wd spare" if n > 0 else (f"▲{-n} wd over" if n < 0 else "on the due")

def ov(ws, pdue):
    """The push amount in working days: from the start to the first working day after the
    predecessor's due, when the start is on or before that due."""
    return wd_between(ws, first_after(pdue)) if ws <= pdue else 0

D = date.fromisoformat
o = {"today": "2026-12-09 (Wednesday)"}
o["is_workday"] = {x: work(D(x)) for x in ("2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14")}
o["plus"] = {x: add_wd(D(x), 1).isoformat() for x in ("2026-12-11", "2026-12-09", "2026-12-12")}
o["minus"] = {x: add_wd(D(x), -1).isoformat() for x in ("2026-12-11", "2026-12-14", "2026-12-13")}
o["plus_undated_today_sat"] = add_wd(D("2026-12-12"), 1).isoformat()
o["gap"] = {f"{e} vs {d}": gap(D(e), D(d)) for e, d in (
    ("2026-12-11", "2026-12-14"), ("2026-12-14", "2026-12-11"), ("2026-12-11", "2026-12-13"),
    ("2026-12-09", "2026-12-16"), ("2026-12-12", "2026-12-11"))}
# push: predecessor due Thu 12-10 moved + to Fri 12-11; waiter Fri 12-11 .. Mon 12-14
ws, wdue, p_old, p_new = D("2026-12-11"), D("2026-12-14"), D("2026-12-10"), add_wd(D("2026-12-10"), 1)
k = ov(ws, p_new) - ov(ws, p_old)
o["push_weekend"] = {"pred_due_new": p_new.isoformat(), "k_wd": k,
                     "waiter_after": [add_wd(ws, k).isoformat(), add_wd(wdue, k).isoformat()],
                     "calendar_days_would_give": [(ws + timedelta(1)).isoformat(), (wdue + timedelta(1)).isoformat()]}
# push: predecessor due Fri 12-11 moved + to Mon 12-14; waiter Mon 12-14 .. Wed 12-16
ws, wdue, p_old, p_new = D("2026-12-14"), D("2026-12-16"), D("2026-12-11"), D("2026-12-14")
k = ov(ws, p_new) - ov(ws, p_old)
o["push_plain"] = {"k_wd": k, "waiter_after": [add_wd(ws, k).isoformat(), add_wd(wdue, k).isoformat()]}
# push: waiter with no start, due Fri 12-11; predecessor due moved to Mon 12-14
p_new = D("2026-12-14"); wdue = D("2026-12-11")
k = wd_between(wdue, p_new) if wdue < p_new else 0
o["push_due_only"] = {"k_wd": k, "waiter_due_after": add_wd(wdue, k).isoformat()}
# together: moved due Fri 12-11 -> Mon 12-14 (1 wd); downstream Mon 12-14..Tue 12-15 and Fri 12-18
n = wd_between(D("2026-12-11"), D("2026-12-14"))
o["together"] = {"n_wd": n, "down1": [add_wd(D("2026-12-14"), n).isoformat(), add_wd(D("2026-12-15"), n).isoformat()],
                 "down2_due": add_wd(D("2026-12-18"), n).isoformat()}
# past the project's due: project due Fri 12-11, the task's new due Mon 12-14
o["past_due"] = wd_between(back(D("2026-12-11")), back(D("2026-12-14")))

# no-start dependent, predecessor due typed as Saturday 12-12: first working day on or after P
def on_or_after(d):
    while not work(d):
        d += timedelta(1)
    return d
wdue = D("2026-12-11"); P = on_or_after(D("2026-12-12"))
k = wd_between(wdue, P) if wdue < P else 0
o.update({"push_due_only_saturday_pred": {"k_wd": k, "waiter_due_after": add_wd(wdue, k).isoformat()},
                  "fixture_F_portal": gap(D("2026-01-12"), D("2026-01-15")),
                  "fixture_F_signals": gap(D("2026-01-11"), D("2026-01-08"))})
# AT-5122: project due 12-11; chain A (due 12-10) -> B (12-11..12-14) -> C (12-15..12-16); `+` on A
pd = D("2026-12-11")
A_old, A_new = D("2026-12-10"), add_wd(D("2026-12-10"), 1)
B = (D("2026-12-11"), D("2026-12-14")); C = (D("2026-12-15"), D("2026-12-16"))
kB = ov(B[0], A_new) - ov(B[0], A_old)
B2 = (add_wd(B[0], kB), add_wd(B[1], kB))
kC = ov(C[0], B2[1]) - ov(C[0], B[1])
C2 = (add_wd(C[0], kC), add_wd(C[1], kC))
def over(dues):
    return max([wd_between(back(pd), back(x)) for x in dues if x > pd] or [0])
o["at_5122_chain"] = {"A": A_new.isoformat(), "B": [d.isoformat() for d in B2], "C": [d.isoformat() for d in C2],
                      "shift_B_wd": kB, "shift_C_wd": kC, "lead_wd": wd_between(A_old, A_new),
                      "over_before": over([A_old, B[1], C[1]]), "over_after": over([A_new, B2[1], C2[1]])}
# E3-B3-5: no-start dependent due Sat 12-12 equal to its predecessor's due Sat 12-12 -> not earlier -> 0
o["no_start_equal_weekend_due"] = 0 if not D("2026-12-12") < D("2026-12-12") else None
print(json.dumps(o, indent=1, ensure_ascii=False))
