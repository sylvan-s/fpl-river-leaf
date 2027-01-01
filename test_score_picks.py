#!/usr/bin/env python3
"""Offline tests for score_picks.py.   Run:  python3 test_score_picks.py"""
import sys

import optimise_squad as opt
import score_picks as sp

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


XI = [("g", "GKP")] + [(f"d{i}", "DEF") for i in range(3)] + [(f"m{i}", "MID") for i in range(4)] \
     + [(f"f{i}", "FWD") for i in range(3)]
BENCH = [("m9", "MID"), ("g9", "GKP"), ("d9", "DEF"), ("d8", "DEF")]


def score(out=(), **points):
    live = {1: {p: dict(minutes=0 if p in out else 90, total_points=0 if p in out else points.get(p, 1))
                for p, _ in XI + BENCH}}
    return sp.gw_points(XI, BENCH, ("f0", "m0"), 1, live)


print("== points for a lineup ==")
check("eleven players plus the captain again", score(f0=5) == 10 + 5 + 5)
check("captain out: first sub comes on and the vice doubles", score(out=("f0",), m0=4, m9=3) == 9 + 4 + 3 + 4)
check("captain and vice out: nobody doubles", score(out=("f0", "m0"), m9=3, d9=2) == 9 + 3 + 2)
check("three defenders is the minimum: a midfielder cannot replace one", score(out=("d0",), m9=7, d9=2) == 9 + 2 + 1 + 1)
check("only a goalkeeper replaces a goalkeeper", score(out=("g",), m9=7, g9=3) == 10 + 3 + 1)
check("a sub who did not play is passed over", score(out=("m1", "m9"), d9=2) == 10 + 2 + 1)
check("nobody left to come on", score(out=("g", "g9")) == 11)

print("\n== his picks ==")
ids = {f"{i}": i for i in range(1, 16)}
types = [1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 1, 3, 2, 2]
boot = {"elements": [{"id": i, "element_type": t} for i, t in zip(range(1, 16), types)]}
rows = [dict(element=i, position=i, is_captain=i == 9, is_vice_captain=i == 5) for i in range(1, 16)]
plain = sp.his_lineup(dict(picks=[dict(r) for r in rows]), boot)
rows[6]["position"], rows[12]["position"] = 13, 7                 # 13 came on for 7
after = sp.his_lineup(dict(picks=rows, automatic_subs=[dict(element_in=13, element_out=7)]), boot)
check("FPL's autosubs are undone, so both sides get the same rule", after == plain and len(plain[0]) == 11, after)
check("captain and vice are read", plain[2] == ("9", "5"))

print("\n== the squad handed to the optimiser ==")
pool = [dict(pid="1", name="Silva", team="BOU", pos="DEF", ok=True), dict(pid="2", name="Silva", team="FUL", pos="DEF", ok=True)]
state = ({"3": dict(web_name="Kid", element_type=3, now_cost=45, status="a")}, {"3": "ARS"}, {})
got = sp.squad_pool(pool, {"1", "3"}, state)
check("two players with one name stay apart", len({r["name"] for r in got}) == 3)
check("someone the pool leaves out is added at zero", got[-1]["score"] == 0 and got[-1]["price"] == 4.5 and not got[-1]["ok"])
check("the pool itself is not changed", pool[0]["name"] == "Silva")
check("an owned player no longer in the game: that week is skipped", sp.squad_pool(pool, {"99"}, state) is None)

print("\n== the squad going into a gameweek ==")
wk = {18: dict(active_chip=None, n=18), 19: dict(active_chip="freehit", n=19), 20: dict(active_chip="wildcard", n=20)}
check("normally last gameweek's", sp.squad_before(19, wk)["n"] == 18)
check("after a Free Hit, the one before it", sp.squad_before(20, wk)["n"] == 18)
check("a wildcard squad is kept", sp.squad_before(21, wk)["n"] == 20)
check("no earlier gameweek", sp.squad_before(1, wk) is None and sp.squad_before(2, {1: dict(active_chip="freehit")}) is None)

print("\n== summary ==")
near = lambda a, b: abs(a - b) < 1e-9
check("rank correlation: same, reversed, all tied", near(sp.spearman([(1, 2), (2, 5), (3, 9)]), 1)
      and near(sp.spearman([(1, 9), (2, 5), (3, 2)]), -1) and sp.spearman([(1, 2), (1, 5)]) == 0)
check("a missing value is left out, not counted as zero",
      sp.average([{"a": 3, "b": 1}, {"a": 3, "b": None}, {}], sp.minus("a", "b")) == {"weeks": 1, "mean": 2, "standard_error": None})
v = lambda gains: sp.verdict(sp.summary([{"gain_next": g} for g in gains]))
check("nine weeks: too early", v([5] * 9).startswith("too early"))
check("ten noisy weeks: no clear difference", "no clear" in v([9, -8] * 5))
check("clearly better, clearly worse", v([3, 4] * 5) == "its transfers beat holding" and "WORSE" in v([-3, -4] * 5))
check("no weeks at all does not crash", v([]).startswith("too early"))
check("the replay sets the start gate its solver reads", opt.bs is not sp.bs)

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
sys.exit(1 if FAILS else 0)
