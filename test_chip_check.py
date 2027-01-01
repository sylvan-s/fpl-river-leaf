#!/usr/bin/env python3
"""Offline tests for chip_check.py.   Run:  python3 test_chip_check.py"""
import sys
from types import SimpleNamespace

import chip_check as cc
import optimise_squad as opt

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


W = [dict(name=n, number=1, start_event=a, stop_event=b)
     for n in ("wildcard", "freehit", "bboost", "3xc") for a, b in ((2, 19), (20, 38))]
DL = {19: "2027-01-01T18:30:00Z", 38: "2027-05-30T13:30:00Z"}
PLAYED = [dict(name="bboost", event=8), dict(name="wildcard", event=14), dict(name="3xc", event=16)]
left = lambda played, gw: cc.chips_left(W, played, gw, DL)

print("== chips left ==")
now = left(PLAYED, 19)
check("first set: only the Free Hit, and it is listed first with its deadline",
      [c["chip"] for c in now if c["last_gw"] == 19] == ["freehit"] and now[0]["expires_utc"] == DL[19])
check("the second set is listed but not open yet", sum(not c["usable_now"] for c in now) == 4 and len(now) == 5)
check("an unused chip disappears once its window closes", all(c["last_gw"] == 38 for c in left(PLAYED, 20)))
fh = PLAYED + [dict(name="freehit", event=19)]
nxt = [c for c in left(fh, 20) if c["chip"] == "freehit"][0]
check("no Free Hit straight after a Free Hit", not nxt["usable_now"] and "GW21" in nxt["why_not"])
check("open again a gameweek later", [c for c in left(fh, 21) if c["chip"] == "freehit"][0]["usable_now"])
check("a chip from the second set is used up separately",
      "3xc" not in [c["chip"] for c in left(PLAYED + [dict(name="3xc", event=25)], 26)])

print("\n== free transfers ==")
hist = lambda moves, chips=(): dict(chips=[dict(event=e, name=n) for e, n in chips],
                                    current=[dict(event=i, event_transfers=m) for i, m in enumerate(moves, 1)])
check("one for GW2, then one a week", [cc.free_transfers(hist([0] * n)) for n in (1, 2, 3)] == [1, 2, 3])
check("never more than five", cc.free_transfers(hist([0] * 12)) == 5)
check("using them, and a hit, leaves one", cc.free_transfers(hist([0, 1])) == 1 and cc.free_transfers(hist([0, 4])) == 1)
check("a Free Hit keeps the number", cc.free_transfers(hist([0, 0, 0, 9], [(4, "freehit")])) == 3)

print("\n== one gameweek's fixtures ==")
T = "FIXTURE RUNS, GW25-25  (sorted by attack)\nARS   1.20  0.80    2  DGW GW25\nBHA   0.90  1.10    1\n"
fx = cc.one_week(T, 25)
check("a double counts two matches", fx == {"ARS": (1.2, 0.8, 2), "BHA": (0.9, 1.1, 1)}, fx)


def refused(table, gw):
    try:
        cc.one_week(table, gw)
    except ValueError:
        return True
    return False


check("another gameweek, a longer run or an error message is refused",
      refused(T, 26) and refused(T.replace("25-25", "25-28"), 25) and refused("No upcoming gameweek.", 25)
      and refused("FIXTURE RUNS, GW25-25\n", 25))
real = cc.fa.adjust
try:
    cc.fa.adjust = lambda pool, fixtures=None, **k: [r.update(xp_adj=4.0) for r in pool]
    rows = cc.price([dict(team=t, stp=0.5) for t in ("ARS", "BHA", "FUL")], fx)
finally:
    cc.fa.adjust = real
check("double scores twice, blank scores nothing", [r["score"] for r in rows] == [4.0, 2.0, 0.0], rows)

print("\n== bans and doubts are read for one gameweek ==")
saved = opt.bs.load, opt.bs.GATE_XI, opt.bs._window_spec
try:
    opt.bs.load = lambda **k: opt.bs._window_spec()
    spec = cc.load_one_week(19)
    check("the window is that gameweek alone", spec == (19, 1, (1.0,)), spec)
    check("the start gate is the weekly optimiser's", opt.bs.GATE_XI == opt.START_WEIGHTED_XI_FLOOR)
finally:
    opt.bs.load, opt.bs.GATE_XI, opt.bs._window_spec = saved
from datetime import date
ban = lambda h, w: opt.bs.suspension_cover(date(2027, 1, 5), "BOU", 19, h, w,
                                           {("BOU", 19 + i): [date(2027, 1, 2 + 7 * i)] for i in range(4)})
check("a one-match ban is out for the week, not 60% available",
      ban(1, (1.0,)) == ([19], 0.0) and ban(4, (.4, .3, .2, .1))[1] == 0.6, (ban(1, (1.0,)), ban(4, (.4, .3, .2, .1))))

print("\n== the comparison ==")
pool = []
for pos, n, clubs in (("GKP", 2, "AB"), ("DEF", 5, "ABCDE"), ("MID", 5, "ABCDE"), ("FWD", 3, "CDE")):
    for i in range(n):
        for kind, pts in (("own", 3.0), ("new", 4.0)):
            pool.append(dict(name=f"{kind}{pos}{i}", team=(clubs[i] * 3 if kind == "own" else clubs[i] + "XX"), pos=pos,
                             price=5.0, ok=True, stp=0.9, games=1, score=pts + i * .01))
state = SimpleNamespace(bank=0.0, players=[dict(name=r["name"], team=r["team"], price=5.0, bought_for=5.0)
                                           for r in pool if r["name"].startswith("own")])
gate = opt.bs.GATE_XI
opt.bs.GATE_XI = 0.5
try:
    res = cc.compare(pool, state, 2)
finally:
    opt.bs.GATE_XI = gate
check("holding buys nobody and two transfers buy two",
      "bought" not in res["hold"] and len(res["transfers"]["bought"]) == 2, res["transfers"])
check("a Free Hit may change everyone within the budget",
      len(res["free_hit"]["bought"]) >= 11 and res["budget"] == 75.0)
check("hold < transfers < Free Hit, and the gains add up",
      res["hold"]["points"] < res["transfers"]["points"] < res["free_hit"]["points"]
      and abs(res["gain_over_hold"] - (res["free_hit"]["points"] - res["hold"]["points"])) < .011)
check("eleven and four, captain counted twice",
      len(res["hold"]["xi"]) == 11 and len(res["hold"]["bench"]) == 4
      and abs(res["hold"]["points"] - sum(r["points"] for r in res["hold"]["xi"])
              - max(r["points"] for r in res["hold"]["xi"])) < .1)

print("\n== the sentence ==")
adv = lambda h, t, last: cc.advice(dict(last_gw=last), dict(gain_over_hold=h, gain_over_transfers=t), 19)
check("no real gain: not worth playing", adv(0.3, 0.3, 19).startswith("Not worth"))
check("free transfers do as well: says so", "free transfers reach" in adv(3, 0, 19) and "lost if unused" in adv(3, 0, 19))
check("expiring and better: use it or lose it", "expires at this deadline" in adv(3, 2, 19))
check("not expiring: waiting is normal", "GW38" in adv(3, 2, 38) and "not by itself a reason" in adv(3, 2, 38))
out = cc.text(dict(gw=20, chips=left(fh, 20)))
check("nothing is compared when it cannot be played", "not available" in out and "two gameweeks running" in out)

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
sys.exit(1 if FAILS else 0)
