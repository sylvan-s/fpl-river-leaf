#!/usr/bin/env python3
"""Offline tests for manager_panel.py.   Run:  python3 test_manager_panel.py"""
import json
import os
import random
import sys
import tempfile

import manager_panel as mp

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def events(last_done=True, final=(), nxt=6):
    return [dict(id=g, finished=g < nxt - 1 or (g == nxt - 1 and last_done), data_checked=g in final, is_next=g == nxt,
                 deadline_time=f"2027-01-{g:02}T18:00:00Z") for g in range(1, 9)]


BOOT = dict(events=events(), teams=[dict(id=1, short_name="AAA")],
            elements=[dict(id=i, web_name=f"P{i}", team=1) for i in range(1, 6)])

print("== when it collects ==")
check("once the last gameweek is over", mp.due(BOOT, "2027-01-05T09:00:00Z") == 6)
check("not while it is still being played", mp.due(dict(events=events(False)), "2027-01-05T09:00:00Z") is None)
check("not after the deadline: that would be hindsight", mp.due(BOOT, "2027-01-06T18:00:00Z") is None)
check("not when the season is over", mp.due(dict(events=events(nxt=99)), "2027-01-05T09:00:00Z") is None)

print("\n== whose squads ==")
CALLS = []


def fake(path):
    CALLS.append(path)
    part = path.strip("/").split("/")
    if part[0] == "bootstrap-static":
        return BOOT
    if part[0] == "leagues-classic":
        page = int(path.split("=")[1])
        return dict(standings=dict(results=[dict(entry=900000000 + page * 1000 + i) for i in range(50)]))
    who, gw = int(part[1]), int(part[3])
    hit = (who // 1000) % 2 == 0 and gw == 5                      # half played a Free Hit in GW5
    return dict(active_chip="freehit" if hit else None, picks=[dict(element=5 if hit else 1), dict(element=2 if gw == 5 else 3)])


mp.bt.get = fake
got = mp.squads(6)
pages = [int(c.split("=")[1]) for c in CALLS if "standings" in c]
check("one manager from each of SAMPLE different pages of the top", len(got) == mp.SAMPLE == len(set(pages)) and max(pages) * 50 <= mp.TOP)
check("a Free Hit squad is replaced by the one before it", not any(5 in s for s in got) and any(s == {1, 3} for s in got))
week = mp.collect(6, BOOT)
check("shares are percentages, and only well-owned players are named",
      week["owned"]["1"] == 100 and abs(week["owned"]["2"] + week["owned"]["3"] - 100) < .2 and "4" not in week["owned"]
      and week["names"]["1"] == ["P1", "AAA"], week)
check("no manager's ID is stored", "9000" not in json.dumps(week))
keep, mp.get = mp.get, lambda p: None if "picks" in p else fake(p)
check("too few squads is a reason, not a sample", "needed" in mp.collect(6, BOOT))
mp.get = keep

print("\n== is it worth anything? ==")
rng = random.Random(1)
make = lambda a, b: [(pos, s, x, {"DEF": 0, "MID": 9}[pos] + a * s + b * x) for pos in ("DEF", "MID") for _ in range(30)
                     for s in [rng.uniform(2, 6)] for x in [5 * s + rng.uniform(-20, 20)]]
check("points that come with ownership are found", mp.worth(make(1, .03)) == 0.3)
check("points the model already predicted are not credited to ownership", mp.worth(make(2, 0)) == 0)
check("too few players, or no spread: no answer", mp.worth(make(1, 1)[:9]) is None and mp.worth([("MID", 1, 0, 2)] * 40) is None)
v = lambda xs: mp.verdict({str(i): dict(worth=x) for i, x in enumerate(xs)})
check("no verdict before ten gameweeks", v([5] * 9) == "unproven: 9 of 10 gameweeks scored")
check("inside the noise is no clear value", v([1, -1] * 5).startswith("no clear value"))
check("beyond it, useful or misleading", v([.3, .2] * 5).startswith("useful") and v([-.3, -.2] * 5).startswith("misleading"))
check("a gameweek that could not be scored is not counted", "9 of 10" in v([1] * 9 + [None]))

print("\n== a whole run ==")
with tempfile.TemporaryDirectory() as tmp:
    mp.OUT = os.path.join(tmp, "p.json")
    mp.due = lambda boot, now: 6
    scored = []
    mp.bt.fetch, mp.bt.daily_log = (lambda: (BOOT, [], {})), (lambda: {})
    mp.score = lambda g, owned, data: scored.append(g) or 0.4
    BOOT["events"] = events(final=(1, 2, 3, 4))
    json.dump(dict(weeks={"4": dict(owned={}), "3": dict(owned={}, worth=0.1), "5": dict(owned={})}), open(mp.OUT, "w"))
    keep, sys.stdout = sys.stdout, open(os.devnull, "w")
    mp.main()
    first, n = open(mp.OUT).read(), len(CALLS)
    mp.main()
    sys.stdout = keep
    res = json.loads(first)
    check("collects the coming gameweek and scores each final one once", set(res["weeks"]) == set("3456") and scored == [4], scored)
    check("a gameweek whose bonus is not final waits", "worth" not in res["weeks"]["5"])
    check("a second run asks once and writes nothing", len(CALLS) == n + 1 and open(mp.OUT).read() == first)

print(f"\n{len(FAILS)} failure(s)" if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
