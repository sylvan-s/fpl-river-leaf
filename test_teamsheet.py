#!/usr/bin/env python3
"""Offline tests for teamsheet.py.   Run:  python3 test_teamsheet.py"""
import sys
from types import SimpleNamespace

import teamsheet as ts
import vm_runner as vr

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def row(name, pos, score, team=None, price=5.0, **k):
    return {"name": name, "team": team or name[:3].upper(), "pos": pos, "score": score, "price": price,
            "stp": 0.9, "status": "a", "chance": None, "ok": True, "pid": abs(hash(name)) % 10**6, "games": 1, **k}


def pool():
    """Fifteen of his, each at a different club, and two he could buy."""
    spec = [("GKP", 2), ("DEF", 5), ("MID", 5), ("FWD", 3)]
    out = [row(f"{chr(65 + i)}{p.lower()}{i}", p, (6 if p == "FWD" else 5) - i * .5, team=f"{p[0]}{chr(65 + i)}X") for p, n in spec for i in range(n)]
    return out + [row("Star", "MID", 7.0, "STA"), row("Spare", "DEF", 1.0, "SPA")]


P = pool()
MINE = [r for r in P if r["name"] not in ("Star", "Spare")]
STATE = SimpleNamespace(players=[dict(name=r["name"], team=r["team"], bought_for=5.0) for r in MINE], bank=0.0)
K = {r["name"]: ts.key(r) for r in P}

print("== the eleven ==")
xi, bench = ts.best_eleven(MINE)
count = lambda rs, p: sum(r["pos"] == p for r in rs)
check("eleven and four, one keeper, legal formation",
      (len(xi), len(bench), count(xi, "GKP")) == (11, 4, 1) and count(xi, "DEF") >= 3 and count(xi, "FWD") >= 1)
check("reserve keeper first on the bench, then by points",
      bench[0]["pos"] == "GKP" and [r["score"] for r in bench[1:]] == sorted((r["score"] for r in bench[1:]), reverse=True))
hurt = [dict(r, ok=r["name"] != "Afwd0") for r in MINE]
s = ts.sheet(hurt, {ts.key(r) for r in MINE})
check("someone who is out is benched and not captain",
      K["Afwd0"] in s["bench"] and s["captain"] != K["Afwd0"] and s["captain"] != s["vice"])

print("\n== transfers ==")
mv = ts.moves(P, STATE, 1)
check("a clear gain is recommended", mv["in"] == [K["Star"]] and len(mv["out"]) == 1 and mv["gain"] > 0.5, mv)
check("never more moves than are free", len(ts.moves(P, STATE, 5)["options"]) == ts.MAX_MOVES
      and ts.moves(P, STATE, 0)["in"] == [])
weak = ts.moves([dict(r, score=3.8 if r["name"] == "Star" else r["score"]) for r in P], STATE, 1)
check("a real gain inside the model's error is priced but still a hold",
      weak["in"] == [] and weak["options"][0]["gain"] == 0.3, weak)
two = ts.moves(P, STATE, 2)
check("a second move must earn its own half point", len(two["in"]) == 1, two["in"])

print("\n== what the news changed ==")
now = ts.recommend((P, P), STATE, 0)
same = ts.news_lines(now, now, P, P)
check("no news about his players: nothing to report", same == [], same)
flag = [dict(r, status="d", chance=75, stp=.54, score=r["score"] * .6) if r["name"] == "Afwd0" else r for r in P]
after = ts.recommend((flag, flag), STATE, 0)
lines = ts.news_lines(now, after, flag, P)
check("a flag that moves the armband says so, with the reason and both start rates",
      any("captain" in x for x in lines) and any("75%" in x and "90% -> 54%" in x for x in lines), lines)
gone = [dict(r, status="i", ok=False) if r["name"] == "Star" else r for r in P]
lines = ts.news_lines(ts.recommend((P, P), STATE, 1), ts.recommend((gone, gone), STATE, 1), gone, P)
check("a signing the news ruled out is named", any("Star (STA) is not bought: injured" in x for x in lines), lines)
a, b = dict(now, moves=dict(now["moves"], **{"in": [K["Star"]], "out": [K["Emid4"]], "gain": 0.9})), None
b = dict(a, moves=dict(a["moves"], gain=1.9))
check("the same move worth less without news is reported", "+0.90 without the news, not +1.90" in ts.news_lines(a, b, P, P)[0])
undone = ts.without_news([dict(row("X", "MID", 1), status="d", stp=.5, stp_pre_doubt=.9, ok=True),
                          dict(row("Y", "MID", 1), status="s", stp=0, stp_pre_susp=.8, ok=False),
                          dict(row("Z", "MID", 1), status="u", stp=.9, ok=False)])
check("the no-news run restores doubts and bans but not players who left",
      [(r["stp"], r["ok"]) for r in undone] == [(.9, True), (.8, True), (.9, False)], undone)

print("\n== undecided rows ==")
tq, ia = ts.opt._load_tq(), ts.bs.ia
item = lambda t, done=False: dict(id=t, name=t, complete=done)
card = lambda name, *items: dict(name=name, url="u/" + name[:3],
                                 checklists=[dict(name="Decisions — tick to approve", items=list(items))] if items else [])
R = "{} | {} | stp | set → 20% | GWs {}-{}".format
board = dict(lists=[dict(name="Quarantined decisions", cards=[
    card("one", item(R("Afwd0", "FAX", 19, 19)), item("Decline — no change")),
    card("two", item(R("Bfwd1", "FBX", 18, 18))),
    card("three", item(R("Cfwd2", "FCX", 19, 19), True)),
    card("four", item(R("Amid0", "MAX", 19, 19)), item("Decline — no change", True)),
    card("five", item("(note) nothing"), item("free text"))]),
    dict(name="Backlog", cards=[card("six", item(R("Bmid1", "MBX", 19, 19)))])])
found = ts.undecided(board, tq, ia, 19)
check("only open rows for this gameweek: not lapsed, ticked, declined, notes or other lists",
      [e["player"] for e in found] == ["Afwd0"], [e["player"] for e in found])
E = lambda n, **k: dict(player=n, team=K.get(n, (n, "ZZZ"))[1], field="stp", op="set", value=.2, action="set",
                        card_url="u", resolved=n in K, **k)
tried = []


def rerun(e):
    tried.append(e["player"])
    w = [dict(r, score=r["score"] * .2) if r["name"] == e["player"] else r for r in P]
    return ts.recommend((w, w), STATE, 0), w


notes, tally = ts.try_rows([E("Afwd0"), E("Spare"), E("Nobody")], now, P, rerun)
check("one that would change the team says how", len(notes) == 1 and "if true" in notes[0] and "captain" in notes[0], notes)
check("one that would not is only counted", tally["no_effect"] == [K["Spare"]], tally)
check("an unmatched name is reported, never dropped", tally["unmatched"] == [("Nobody", "ZZZ")], tally)
tried.clear()
_, tally = ts.try_rows([E("Afwd0")], after, flag, rerun)
check("news FPL already flags is not tried again", tally["counted"] == [K["Afwd0"]] and not tried)
_, tally = ts.try_rows([E("Spare")] * (ts.MAX_TRIES + 2), now, P, rerun)
check("the limit is reported", len(tally["not_tried"]) == 2, tally)

print("\n== cards and predicted line-ups ==")
T = lambda n, l="Wait for more evidence": dict(lists=[dict(name=l, cards=[card(n)])])
sq = {("Tavernier", "BOU"), ("Groß", "BHA"), ("Mitchell", "CRY")}
got = ts.card_notes(T("Tavernier (BOU) — benched; starts v Villa (GW19); not owned; row lapsed, Decline branch"), sq, 19)
check("his player's card is shown without the board talk", got and got[0]["text"] == "benched; starts v Villa (GW19)", got)
check("an accent or ß still matches", ts.card_notes(T("De Cuyper + Gross (BHA) — start (GW19)"), sq, 19) != [])
check("another gameweek, another club or a guess at who is owned is left out",
      not ts.card_notes(T("Tavernier (BOU) — x (GW18)"), sq, 19) and not ts.card_notes(T("Tavernier (NEW) — x (GW19)"), sq, 19)
      and not ts.card_notes(T("Chilwell (CRY) — out (GW19); owned bench DEF 204 looks like Mitchell"), sq, 19))
pid = {r["name"]: r["pid"] for r in P}
reads = {"ffs": {"clubs": {"FAX": [1]}}, "rotowire": {"clubs": {"FAX": [pid["Afwd0"]], "MAX": [pid["Amid0"]]}}}
ln = ts.lineup_notes(reads, now, P)
check("only the starter a site leaves out, with both sites and the replacement",
      len(ln) == 1 and ln[0].startswith("Afwd0") and "named by RotoWire" in ln[0] and "comes in" in ln[0], ln)

print("\n== the answer ==")
res = dict(gw=19, deadline="2027-01-01 18:30", free_transfers=5, bank=0.0, now=now, chip="none", changed=[], what_if=[],
           lineups=[], cards=[], sites_read=[], tally=tally, warnings=["x"])
out = ts.text(res, P)
check("says hold, that nothing waits on him, and keeps warnings",
      "hold" in out and "Nothing here waits on Trello" in out and "WARNING: x" in out and "No predicted line-ups" in out)
bad = vr.teamsheet_reply("H", dict(returncode=1, stdout="DO THIS", stderr="NO TEAMSHEET: why"))
print("\n== what good managers do ==")
pid = lambda n: str(next(r["pid"] for r in P if r["name"] == n))
own = {str(r["pid"]): 40.0 for r in MINE}
own.update({pid("Star"): 80.0, pid("Spare"): 49.0, pid("Afwd0"): 4.0, "999": 60.0})
panel = dict(top=100000, verdict="unproven: 0 of 10 gameweeks scored",
             weeks={"19": dict(managers=300, owned=own, names={"999": ["Ghost", "GHO"]})})
hold = ts.recommend((P, P), STATE, 0)
m = ts.manager_notes(panel, 19, hold, P)
low = min(r["score"] for r in P if ts.key(r) in hold["xi"] and r["pos"] == "MID")
check("a player most of them own and he does not, beside his weakest starter there",
      m["lines"][0].startswith("80% own Star (STA), you do not. The model gives him 7.0") and f", {low:.1f}." in m["lines"][0], m["lines"])
check("under half of them is not worth a line", not any("Spare" in x for x in m["lines"]))
check("one the model does not know is still named", any("Ghost (GHO)" in x and "too little data" in x for x in m["lines"]))
check("his starters few of them own", m["lines"][-1] == "Starting for you, but few of them own: Afwd0 4%", m["lines"])
buy = ts.recommend((P, P), STATE, 1)
m2 = ts.manager_notes(panel, 19, buy, P)
check("a suggested signing is measured, not listed as missing", "in Star 80%" in m2["lines"][0] and not any("80% own" in x for x in m2["lines"]), m2["lines"])
hurt2 = [dict(r, ok=r["name"] != "Star") for r in P]
check("one the model counts as out says so", "counts him as out" in ts.manager_notes(panel, 19, hold, hurt2)["lines"][0])
check("another gameweek's sample is never used", ts.manager_notes(panel, 20, hold, P) is None and ts.manager_notes({}, 19, hold, P) is None)
check("a missing file never stops a teamsheet", ts.read_panel("/nonexistent/x.json") == {})
page = ts.text(dict(res, managers=m), P)
check("the page says it changes nothing and gives the verdict", "changes nothing above" in page and "unproven: 0 of 10" in page)
check("the page says when there is no sample", "No sample stored" in ts.text(dict(res, managers=None), P))

one_buy = ts.moves(P, STATE, 1)
was = ts.chip_plan.rebuild(P, STATE, dict(gain=0.0, **{"in": []}), .5)
now_ = ts.chip_plan.rebuild(P, STATE, one_buy, .5)
check("a Wildcard is measured against his free transfers, and bench swaps do not count",
      was == dict(gain=round(one_buy["gain"], 1), changed=1, extra=1, early=False) and (now_["gain"], now_["extra"]) == (0, 0), (was, now_))
many_buys = P + [row(f"New{i}", "MID" if i < 4 else "DEF", 9.0, f"N{i}X") for i in range(8)]
big = ts.chip_plan.rebuild(many_buys, STATE, dict(gain=0.0, **{"in": []}), .5)
check("five or more better starters beyond his transfers is worth a Wildcard, unless each adds little",
      big["early"] and big["extra"] > 4 and not ts.chip_plan.rebuild(many_buys, STATE, dict(gain=0.0, **{"in": []}), 9)["early"], big)
keep, ts.chip_plan.factors = ts.chip_plan.factors, lambda: {}["x"]
none = ts.plan_lines([], P, P, hold, STATE, 19)
ts.chip_plan.factors = keep
check("a chip plan that fails is one line, never a lost teamsheet", none == ["No plan this time (KeyError)."], none)
check("the chip plan is printed", "CHIP PLAN" in ts.text(dict(res, chip_plan=["x"]), P) and "CHIP PLAN" not in page)
check("a failed run gives the reason and no advice", "why" in bad and "DO THIS" not in bad)
check("stale live data is an error at the top",
      "Do not act" in vr.teamsheet_reply("H", dict(returncode=0, stdout="DO THIS", stderr="  LIVE FETCH: x")).split("DO THIS")[0])

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
sys.exit(1 if FAILS else 0)
