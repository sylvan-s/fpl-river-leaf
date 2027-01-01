#!/usr/bin/env python3
"""Offline tests for the newcomer pool (1 Jan 2027) - no network.

Gate 1 read last season's minutes only, so 83 of this season's 192 regulars
could never be picked. These run the real load() against bootstrap-static and
/fixtures/ stubbed from the committed snapshot, and the real optimiser.

Run:  python3 test_newcomers.py
"""
import contextlib
import io
import json
import sys

import build_squad as bs
import optimise_squad as opt
import scoring

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


snap = json.load(open(bs.SNAP, encoding="utf-8"))
teams = {int(k): v for k, v in snap["teams"].items()}
code = {v: k for k, v in teams.items()}
STAT = ("minutes", "starts", "goals_scored", "assists", "clean_sheets", "saves", "bonus", "bps",
        "clearances_blocks_interceptions", "tackles", "recoveries", "expected_goals",
        "expected_assists", "expected_goal_involvements", "expected_goals_conceded")


def live():
    """Everyone repeats half of last season at his snapshot club."""
    out = {}
    for pid, p in snap["players"].items():
        el = {k: float(p.get(k) or 0) / 2 for k in STAT}
        el.update(id=int(pid), web_name=p["web_name"], element_type=p["element_type"],
                  team=p["team"], now_cost=p["now_cost"], status="a", news="")
        out[pid] = el
    return out


def player(pid, name, team, pos=3, minutes=900, **kw):
    el = {k: 0.0 for k in STAT}
    el.update(id=int(pid), web_name=name, element_type=pos, team=code[team], now_cost=60,
              status="a", news="", minutes=minutes, starts=minutes / 90)
    el.update(kw)
    return {pid: el}


def load(elements, contam=None, games=19, **kw):
    keep = (bs._fetch_current_season, bs._fetch_team_games, bs._contaminated,
            bs._current_cache, bs._live_clubs_cache)
    bs._fetch_current_season = lambda: elements
    bs._fetch_team_games = lambda: {t: games for t in teams.values()}
    bs._contaminated = lambda: dict(contam or {})
    bs._current_cache = elements
    bs._live_clubs_cache = {pid: teams[e["team"]] for pid, e in elements.items()}
    kw.setdefault("estimator", "shrunk")
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            pool = bs.load(intel=False, **kw)
    finally:
        (bs._fetch_current_season, bs._fetch_team_games, bs._contaminated,
         bs._current_cache, bs._live_clubs_cache) = keep
    return {r["pid"]: r for r in pool}, err.getvalue()


NEW = "90001"
xg = dict(expected_goals=6.0, expected_goal_involvements=6.0)

print("== who gets in ==")
base = live()
# Snapshot players short of 900 minutes last season would be newcomers too;
# hold them under the line so each case below tests one player.
for pid, p in snap["players"].items():
    if (p.get("minutes") or 0) < bs.MIN_MINUTES:
        base[pid]["minutes"] = 0
off, _ = load(base, newcomers=False)
none, err = load(base)
check("no newcomers live -> pool and numbers identical, nothing printed",
      none == off and "NEWCOMERS" not in err)
pool, err = load({**base, **player(NEW, "Newman", "ARS", **xg)})
check("a signing with no 2025/26 record is admitted and reported",
      pool.get(NEW, {}).get("newcomer") == "no 2025/26 record" and "NEWCOMERS — 1" in err, err[-300:])
check("--no-newcomers / newcomers=False leaves him out",
      NEW not in load({**base, **player(NEW, "Newman", "ARS")}, newcomers=False)[0])
floor = bs.NEWCOMER_MIN_MINUTES
check("the floor is this season's minutes: one short is out, exactly on it is in",
      NEW not in load({**base, **player(NEW, "N", "ARS", minutes=floor - 1)})[0]
      and NEW in load({**base, **player(NEW, "N", "ARS", minutes=floor)})[0])
check("left the league ('u') or loaned out ('n') stays out",
      all(NEW not in load({**base, **player(NEW, "N", "ARS", status=s)})[0] for s in "un"))
check("injured newcomer is listed but not selectable",
      load({**base, **player(NEW, "N", "ARS", status="i")})[0][NEW]["ok"] is False)
short = next(p for p, v in snap["players"].items() if 0 < (v.get("minutes") or 0) < bs.MIN_MINUTES)
back = {**base, short: dict(base[short], minutes=1000.0)}
check("someone under 900 minutes last season gets in on this season's",
      short not in off and load(back)[0].get(short, {}).get("newcomer"))

print("\n== his numbers ==")
mids = [r for r in load(base, estimator="prior")[0].values() if r["pos"] == "MID"]
mean = sum(r["xg90"] for r in mids) / len(mids)
check("xg90 sits between the position average and his own live rate (0.6)",
      mean < pool[NEW]["xg90"] < 0.6, (mean, pool[NEW]["xg90"]))
more = load({**base, **player(NEW, "Newman", "ARS", minutes=1800, expected_goals=12.0)})[0][NEW]["xg90"]
check("the same rate over more minutes moves him closer to it", pool[NEW]["xg90"] < more < 0.6, more)
check("start rate follows starts per team match",
      load({**base, **player(NEW, "N", "ARS", starts=19)})[0][NEW]["stp"]
      > load({**base, **player(NEW, "N", "ARS", starts=6)})[0][NEW]["stp"])
wild = player(NEW, "Newman", "ARS", expected_goals=30.0, bonus=40.0, starts=1)
for est in ("raw", "shrunk", "positional"):
    a, b = load(base, estimator=est)[0], load({**base, **wild}, estimator=est)[0]
    check(f"{est}: an extreme newcomer changes nobody else's numbers",
          all(a[p] == b[p] for p in a) and len(b) == len(a) + 1)

print("\n== club movers ==")
star = max((r for r in off.values() if r["pos"] == "MID"), key=lambda r: r["score"])
old_team = teams[snap["players"][star["pid"]]["team"]]
dest = next(t for t in sorted(code) if t != old_team)
moved = {**base, star["pid"]: dict(base[star["pid"]], team=code[dest])}
fence = {star["name"]: dest}
out, err = load(moved, fence, newcomers=False)
check("old behaviour: a fenced mover is excluded", star["pid"] not in out and "CONTAMINATED" in err)
row = load(moved, fence)[0].get(star["pid"], {})
check("now he is in, unflagged, at his new club",
      row.get("newcomer") == "moved club" and row["team"] == dest and row["contaminated"] is False, row)
twin = player(NEW, "X", dest, **{k: base[star["pid"]][k] for k in STAT})
both = load({**moved, **twin}, fence)[0]            # same pool, so same averages and k
row, fresh_mid = both[star["pid"]], both[NEW]
check("old-club record is discarded: same numbers as an unknown with his live stats",
      all(abs(row[m] - fresh_mid[m]) < 1e-9 for m in bs.NEWCOMER_RATES + ("stp", "xbonus90", "score")))
check("nor is his old defensive hit-rate record looked up", scoring.dc_key(row) is None
      and scoring.dc_key(star) is not None)
benched = {**moved, star["pid"]: dict(moved[star["pid"]], minutes=float(floor - 1))}
check("a mover without enough minutes yet stays excluded", star["pid"] not in load(benched, fence)[0])

print("\n== prior estimator, and shared surnames ==")
els = {**base, **player(NEW, "Newman", "ARS")}
check("prior: none by default, there are no live rates to score them on",
      NEW not in load(els, estimator="prior")[0])
check("prior: newcomers=True still finds an owned one", NEW in load(els, estimator="prior", newcomers=True)[0])
owned = opt._STATE.players[0]
pool, _ = load({**base, **player(NEW, owned["name"], next(t for t in code if t != owned["team"]), **xg)})
check("a namesake of an owned player is renamed, so he does not read as owned",
      pool[NEW]["name"] not in opt.CURRENT_SQUAD and pool[NEW]["name"].startswith(owned["name"] + " ("),
      pool[NEW]["name"])
check("...and the owned player keeps his own name",
      sum(r["name"] == owned["name"] for r in pool.values()) == 1)

print("\n== the optimiser can pick one ==")
pool = list(load({**base, **player(NEW, "Newman", "ARS", minutes=1710, now_cost=45, expected_goals=15.0,
                                   expected_goal_involvements=15.0)})[0].values())
opt.start_weight(pool)
gate, bs.GATE_XI = bs.GATE_XI, opt.START_WEIGHTED_XI_FLOOR
try:
    xi, _, _ = opt.optimise(pool, verbose=False)
finally:
    bs.GATE_XI = gate
check("a cheap, prolific newcomer makes the XI", any(r["pid"] == NEW for r in xi))
check("--json rows say he is a newcomer", any(opt._pj(r)["newcomer"] for r in xi))

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
sys.exit(1 if FAILS else 0)
