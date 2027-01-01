#!/usr/bin/env python3
"""Offline tests for chip_plan.py.   Run:  python3 test_chip_plan.py"""
import json
import sys
from types import SimpleNamespace

import chip_check as cc
import chip_plan as cp

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def wk(**special):
    """GW20-38, all alike except the gameweeks given as g30={...}."""
    base = lambda g: dict(bench=10.0, captain=["Cap", "CAP"], captain_points=6.0, captain_mine=True, captain_twice=False,
                          double=[], blank=[], missing=[], maybe_double=False, maybe_blank=False)
    return {g: {**base(g), **special.get(f"g{g}", {})} for g in range(20, 39)}


ALL = {c: 20 for c in cp.ORDER}
CUPS = dict(g30=dict(maybe_blank=True), g33=dict(maybe_blank=True), g32=dict(maybe_double=True),
            g35=dict(maybe_double=True), g36=dict(maybe_double=True, captain_points=7.0))
CLUBS = list("ABCDEF")
target = lambda p: {c: x["target"] for c, x in p.items()}

print("== the plan ==")
p = cp.plan(ALL, wk(**CUPS), 20)
check("before anything is confirmed it follows the cup calendar",
      target(p) == {"wildcard": 31, "bboost": 32, "freehit": 33, "3xc": 36}, target(p))
check("use-by dates differ and are never before the target",
      len({x["use_by"] for x in p.values()}) == 4 and all(x["use_by"] >= x["target"] for x in p.values()), p)
check("the Wildcard's use-by leaves time to set up the Bench Boost", p["wildcard"]["use_by"] < p["bboost"]["use_by"], p)
small = cp.plan(ALL, wk(**CUPS, g26=dict(double=["A", "B"], captain_twice=True, captain_points=13.0)), 20)
check("a small confirmed double draws the Triple Captain, not the Bench Boost",
      small["3xc"]["target"] == 26 and small["bboost"]["target"] == 32, small)
large = cp.plan(ALL, wk(**CUPS, g26=dict(double=CLUBS)), 20)
check("a big confirmed one draws the Bench Boost, with the Wildcard just before",
      (large["bboost"]["target"], large["wildcard"]["target"]) == (26, 25), large)
few = cp.plan(ALL, wk(**{**CUPS, "g30": dict(missing=["x"] * 3)}), 20)
many = cp.plan(ALL, wk(**{**CUPS, "g30": dict(missing=["x"] * 4)}), 20)
check("the Free Hit takes a blank that costs him four, not three",
      (few["freehit"]["target"], many["freehit"]["target"]) == (33, 30), (few["freehit"], many["freehit"]))
bare = cp.plan(ALL, wk(g37=dict(bench=12.0), g25=dict(captain_points=8.0)), 20)
check("no doubles at all: best ordinary gameweeks, all different",
      bare["bboost"]["target"] == 37 and bare["3xc"]["target"] == 25 and len(set(target(bare).values())) == 4, target(bare))
check("a Wildcard keeps four gameweeks to pay", bare["wildcard"]["target"] == 35 and bare["wildcard"]["use_by"] == 35, bare)
check("only unused chips are planned", list(cp.plan({"3xc": 20}, wk(**CUPS), 20)) == ["3xc"])
check("nothing is planned before its chip opens",
      min(target(cp.plan(ALL, {19: wk()[20], **wk(g20=dict(captain_points=5.0))}, 19)).values()) >= 20)
late = {g: w for g, w in wk().items() if g >= 37}
check("more chips than gameweeks left: no crash, no gameweek used twice",
      sorted(target(cp.plan(ALL, late, 37)).values()) == [37, 38])

print("\n== what each gameweek offers ==")
spec = [("GKP", 2), ("DEF", 5), ("MID", 5), ("FWD", 3)]
pool = [dict(name=f"{p}{i}", team=f"{p[0]}{i}X", pos=p, stp=1.0, ok=True, pid=i, pts=6.0 - i) for p, n in spec for i in range(n)]
pool.append(dict(name="Buy", team="BUY", pos="MID", stp=1.0, ok=True, pid=99, pts=5.9))
mine = {(r["name"], r["team"]) for r in pool if r["name"] != "Buy"}
teams = {r["team"] for r in pool}


def price(rows, fx):
    for r in rows:
        r["score"] = r["pts"] * fx.get(r["team"], (1, 1, 0))[2]
    return rows


cc.price = price
one = {t: (1.0, 1.0, 1) for t in teams}
fx = {20: one, 21: {t: v for t, v in one.items() if t != "M0X"}, 22: {**one, "BUY": (1, 1, 2)}, 23: one, 24: one}
cal = dict(expected=[dict(gw=22, kind="double", why="w"), dict(gw=23, kind="double", why="cup"), dict(gw=21, kind="blank", why="w"),
                     dict(gw=21, kind="double", why="w")])
w = cp.weeks(pool, mine, fx, 20, cal)
check("a club with no match, and his player in it, are found", w[21]["blank"] == ["M0X"] and w[21]["missing"] == ["MID0"], w[21])
check("a double counts twice, for a captain he does not own too",
      w[22]["captain"] == ["Buy", "BUY"] and w[22]["captain_twice"] and not w[22]["captain_mine"] and w[22]["captain_points"] == 11.8)
check("the bench is the four outside the best eleven", w[20]["bench"] == 12.0, w[20]["bench"])
check("an expected double still two gameweeks off is dropped, one further off stays",
      not w[21]["maybe_double"] and w[23]["maybe_double"])
check("the shared pool is not changed", "score" not in pool[0])

print("\n== in words ==")
res = dict(gw=20, plan=p, weeks=wk(**CUPS), rebuild=dict(gain=1.5, changed=3, extra=2, early=False),
           calendar=dict(expected=[dict(gw=33, kind="blank", why="semi-finals")]))
out = "\n".join(cp.lines(res))
check("says what is not confirmed and why", "not confirmed (semi-finals)" in out and "GW33, use by GW33" in out, out)
check("a Wildcard below its bar waits", "Wait: free transfers can" in out and "DUE" not in out)
check("one above it says so", "WORTH PLAYING EARLY" in "\n".join(cp.lines({**res, "rebuild": dict(gain=3.5, changed=7, extra=6, early=True)})))
check("a chip due now is said first", cp.lines({**res, "gw": 31})[0].startswith("DUE THIS GAMEWEEK: Wildcard"))
chips = [dict(chip="freehit", from_gw=2, last_gw=19, usable_now=True)] + [
    dict(chip=c, from_gw=20, last_gw=38, usable_now=False) for c in cp.ORDER]
cp.rebuild = lambda *a: 1 / 0
got = cp.build(chips, pool, pool, mine, None, {}, .5, 20, fx, cal)
check("the first set's chips are not planned, and no rebuild is priced before the Wildcard opens",
      got["rebuild"] is None and all(x["target"] >= 20 for x in got["plan"].values()))

print("\n== the calendar file ==")
c = json.load(open(cp.CALENDAR, encoding="utf-8"))
check("every entry has a gameweek, a kind and a reason",
      c["checked"] and all(20 <= e["gw"] <= 38 and e["kind"] in ("blank", "double") and e["why"] for e in c["expected"]))

print(f"\n{len(FAILS)} failure(s)" if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
