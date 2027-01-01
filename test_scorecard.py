#!/usr/bin/env python3
"""Offline tests for scorecard.py.   Run:  python3 test_scorecard.py"""
import json
import math
import os
import sys
import tempfile

import scorecard as sc

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def player(points, minutes=90, matches=1, **s):
    stats = dict(minutes=minutes, total_points=points, goals_scored=0, assists=0, clean_sheets=0,
                 expected_goals="0", expected_assists="0", expected_goals_conceded="9")
    stats.update(s)
    ex = [dict(stats=[dict(identifier="minutes", points=2), dict(identifier="goals_scored", points=points - 2)])]
    return dict(stats=stats, explain=ex + [dict(stats=[])] * (matches - 1))


def sheet(mult, chip=None):
    return dict(picks=[dict(element=p, multiplier=k) for p, k in mult.items()], active_chip=chip)


def row(points, cost=0, rank=100, event=1):
    return dict(points=points, event_transfers_cost=cost, overall_rank=rank, event=event)


close = lambda a, b: abs(a - b) < 0.06
POS = {1: 1, 2: 2, 3: 3, 4: 4}

print("== luck ==")
check("a goal from no chance is all luck, by position and captain",
      close(sc.luck({4: 2, 3: 1}, {4: player(6, goals_scored=1), 3: player(7, goals_scored=1)}, POS), 2 * 4 + 5))
check("chances missed are bad luck", close(sc.luck({3: 1}, {3: player(2, expected_goals="0.6", expected_assists="0.5")}, POS), -4.5))
cs = {2: player(6, clean_sheets=1, expected_goals_conceded="1.0")}
check("a clean sheet is lucky by what the chances against deserved", close(sc.luck({2: 1}, cs, POS), 4 * (1 - math.exp(-1))))
cs = {2: player(1, minutes=45, expected_goals_conceded="0.0")}
check("under 60 minutes there was no clean sheet to lose", sc.luck({2: 1}, cs, POS) == 0)
cs = {2: player(8, minutes=180, matches=2, clean_sheets=1, expected_goals_conceded="2.0")}
check("two matches are judged one by one", close(sc.luck({2: 1}, cs, POS), 4 * (1 - 2 * math.exp(-1))))
check("a player missing from the gameweek counts for nothing", sc.luck({9: 1}, {}, POS) == 0)

print("\n== the comparison group ==")
h = lambda rank, gws=(1, 2, 3): dict(current=[row(50, rank=rank, event=g) for g in gws])
got = sc.near({"in": h(1000), "low": h(1351), "high": h(699), "late": h(1000, (1, 3)), "gone": None}, 1000, 1, [2, 3])
check("only managers near him before the window who played all of it", set(got) == {"in"}, got)

print("\n== the gap ==")
live = {1: {3: player(10, goals_scored=1, expected_goals="1.0"), 4: player(6), 1: player(3)}}
rows = {"a": {1: row(16, 4)}, "b": {1: row(6)}}
sheets = {("a", 1): sheet({3: 1, 4: 1}), ("b", 1): sheet({4: 1})}
c = sc.compare([1], {1: row(20, 8)}, {1: sheet({3: 2, 4: 0})}, rows, sheets, live, POS)
check("net of hits, against the average", c["points"] == 12 and c["others"] == 9 and c["gap"] == 3, c)
check("the types add up to the gap", close(sum(c["types"].values()), c["gap"]), c["types"])
check("so do the players and the hits", close(sum(c["players"].values()) + c["types"]["Transfer hits"], c["gap"]), c["players"])
check("his hits count against him, theirs in his favour", c["types"]["Transfer hits"] == -8 + 2)
check("luck and selection add up to the gap", close(c["luck"] + c["selection"], c["gap"]))
check("a benched player of his does not count as owned", close(c["players"][4], -6), c["players"])
check("share beaten: a tie is not a win", c["beat_pct"] == 50)

print("\n== what it says ==")
v = lambda gap, luck=0, spread=10: sc.verdict(dict(gap=gap, luck=luck, selection=gap - luck, spread=spread, error=1.5))
check("inside the spread is not called a cause", "not evidence" in v(-9) and "mostly" not in v(-9))
check("outside it, the bigger part is named", "mostly luck" in v(-20, -15) and "mostly selection" in v(-20, -5))
check("luck against the gap is never the cause", "mostly selection" in v(20, -30))
check("a gap the sample cannot tell from nil is called level", v(-2.9).startswith("level") and "behind" in v(-3.1))
best, worst = sc.top({1: 9, 2: 0.4, 3: -7}, {1: "A", 2: "B", 3: "C"})
check("players under a point are left out", best == [["A", 9]] and worst == [["C", -7]])

check("the margin of error is the spread over the root of the sample", close(c["error"], c["spread"] / math.sqrt(2)))

print("\n== one whole run, offline ==")
boot = dict(events=[dict(id=g, finished=True, data_checked=g < 8) for g in range(1, 9)],
            elements=[dict(id=i, element_type=t, web_name=f"P{i}") for i, t in POS.items()])
check("bonus not final yet: that gameweek waits", sc.finished(boot) == 7)
ME = sc.sp.ENTRY
CALLS = []


def fake(path):
    CALLS.append(path)
    part = path.strip("/").split("/")
    if part[0] == "bootstrap-static":
        return boot
    if part[0] == "leagues-classic":
        page = int(path.split("=")[1])
        return dict(standings=dict(results=[dict(entry=900000000 + page * 1000 + i) for i in range(50)]))
    if part[0] == "event":
        return dict(elements=[dict(id=3, **player(10, minutes=50)), dict(id=4, **player(6)), dict(id=1, **player(2, minutes=0))])
    if part[2] == "history":
        mine = int(part[1]) == ME
        return dict(chips=[dict(name="3xc", event=5)], current=[row(20 if mine else 12 + int(part[1]) % 3, event=g) for g in range(1, 8)])
    return sheet({3: 2, 1: 0} if int(part[1]) == ME else {4: 2})


with tempfile.TemporaryDirectory() as tmp:
    sc.bt.get, sc.OUT, sc.PAGE = fake, os.path.join(tmp, "s.json"), os.path.join(tmp, "s.md")
    sc.bt.fetch, sc.bt.daily_log = (lambda: (boot, [], {})), (lambda: {})
    sc.changes = lambda g, s, d: None if g == 3 else dict(points=-4, benched=[["X", 9]], started=[["Y", 5]], captain=["Y", 5],
                                                          model_captain=["X", 9])
    json.dump({"gw": 6, "history": {"5": dict(points=1, others=2, gap=-1, luck=0, changes=7)}}, open(sc.OUT, "w"))
    sys.argv, keep = ["scorecard.py"], sys.stdout
    sys.stdout = open(os.devnull, "w")
    sc.main()
    n = len(CALLS)
    sc.main()
    sys.stdout = keep
    out, page = json.load(open(sc.OUT)), open(sc.PAGE).read()
    check("scores the last final gameweek over five", out["gw"] == 7 and out["from_gw"] == 3)
    check("a second run stops after one request", len(CALLS) == n + 1)
    check("a past week keeps its score, gaps are filled", out["history"]["5"]["points"] == 1 and set(out["history"]) == set("34567"))
    ids = {int(c.split("/")[1]) for c in CALLS if c.startswith("entry/")} - {ME}
    check("the sample is large and he is not in it", out["sample"] >= 500, out["sample"])
    pages = [int(c.split("=")[1]) for c in CALLS if "standings" in c]
    check("one manager from each page: page-mates are near-copies", len(set(pages)) == len(pages) == len(ids) == sc.PAGES)
    check("a benched player is not listed as coming off early", out["week"]["short"] == [["P3", 50]], out["week"]["short"])
    check("no other manager's ID is written", not any(str(i) in page + json.dumps(out) for i in ids))
    check("the page shows the gap, his changes and who came off early",
          all(s in page for s in ("| Gap (give or take) |", "Y 5 (model: X 9)", "| 3 | not scored", "P3 (50)", "3xc in GW5", "Total: -16 points over 4")), page)
    before = open(sc.OUT).read()
    sc.get = lambda path: None if "leagues-classic" in path else fake(path)
    sys.argv = ["scorecard.py", "--force"]
    try:
        sc.main()
        stopped = False
    except SystemExit as e:
        stopped = "similar managers" in str(e)
    check("too small a sample: it says so and the last scorecard stands", stopped and open(sc.OUT).read() == before)

print(f"\n{len(FAILS)} failure(s)" if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
