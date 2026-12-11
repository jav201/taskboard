"""Compute the date examples quoted in incB2/01-requirements.md (stdlib only)."""
import calendar, json
from datetime import date, timedelta

T = date(2026, 12, 9)
out = {"today": T.isoformat(), "today_weekday": T.strftime("%A")}
wd = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
for w in ("fri", "wed", "mon"):
    n = (wd.index(w) - T.weekday()) % 7 or 7
    out[w] = (T + timedelta(n)).isoformat()
for n in (3, 0, 999):
    out[f"+{n}d"] = (T + timedelta(n)).isoformat()
for n in (2, 1):
    out[f"+{n}w"] = (T + timedelta(7 * n)).isoformat()
def nearest(m, d, t):
    c = []
    for y in (t.year - 1, t.year, t.year + 1, t.year + 2):
        try:
            c.append(date(y, m, d))
        except ValueError:
            pass
    return min(c, key=lambda x: (abs((x - t).days), -x.toordinal())) if c else None
for label, m, d in (("jan 11", 1, 11), ("dec 1", 12, 1), ("jun 9", 6, 9), ("feb 29", 2, 29)):
    r = nearest(m, d, T)
    out[label] = r.isoformat()
    out[label + " distances"] = sorted({abs((date(y, m, d) - T).days) for y in (2026, 2027) if calendar.isleap(y) or (m, d) != (2, 29)})
out["eom"] = date(T.year, T.month, calendar.monthrange(T.year, T.month)[1]).isoformat()
T2 = date(2027, 2, 10)
out["eom@2027-02-10"] = date(T2.year, T2.month, calendar.monthrange(T2.year, T2.month)[1]).isoformat()
out["2028 leap"] = calendar.isleap(2028)
print(json.dumps(out, indent=1))

# the tie case: 2027-06-01 .. 2028-06-01 spans 2028-02-29 (366 days), so 2027-12-01 is 183 days from each
T3 = date(2027, 12, 1)
print(json.dumps({"today": T3.isoformat(), "jun 1": nearest(6, 1, T3).isoformat(),
                  "back": (T3 - date(2027, 6, 1)).days, "ahead": (date(2028, 6, 1) - T3).days}))
