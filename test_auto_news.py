#!/usr/bin/env python3
"""Offline tests for automatic team news (auto_news.py, 1 Jan 2027).

Run:  python3 test_auto_news.py
"""
import contextlib
import io
import json
import os
import sys
import tempfile

import auto_news as an
import build_squad as bs
import score_intel_rules as sir

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def text(player="Rice", team="ARS", kind="out", gw=19, source="Arsenal.com", url="https://a.com/x"):
    return f"{player} | {team} | {kind} | GW {gw} | {source} | {url}"


def board(*items, name="Auto news — tick to veto", lst="Live in model"):
    return {"lists": [{"name": lst, "cards": [{"name": "News", "url": "u", "checklists": [
        {"name": name, "items": [i if isinstance(i, dict) else {"name": i, "complete": False}
                                 for i in items]}]}]}]}


print("== what a row may say ==")
row, why = an.parse_item(text() + " | said on 1 Jan")
check("a full row parses", row == dict(gw=19, player="Rice", team="ARS", kind="out",
                                       source="Arsenal.com", url="https://a.com/x"), why)
check("a link Trello turned into markdown still parses",
      an.parse_item(text(url="[https://a.com/x](https://a.com/x)"))[0]["url"] == "https://a.com/x")
for label, bad in [("a percentage of its own", text(kind="set → 90%")), ("'starting'", text(kind="starting")),
                   ("a range of gameweeks", text().replace("GW 19", "GWs 19-22")),
                   ("no link", text(url="club site")), ("an http link", text(url="http://a.com")),
                   ("no source", text(source="")), ("a link as its source", text(source="https://a.com")),
                   ("no club", text(team="Arsenal")), ("too few parts", "Rice | ARS | out")]:
    check(f"refused: {label}", an.parse_item(bad)[0] is None)
rows, warns = an.parse_board(board(text(), "(a note)", "nonsense"))
check("notes are skipped, a bad row is refused out loud", len(rows) == 1 and len(warns) == 1)
check("other checklists and lists are not read",
      not an.parse_board(board(text(), name="Decisions — tick to approve"))[0]
      and not an.parse_board(board(text(), lst="Wait for more evidence"))[0])
check("the Trello overlay does not read this checklist, even ticked",
      an.tq.parse_board(board({"name": text(), "complete": True}), {"xg90"}, {"stp"}) == ([], []))

print("\n== which rows apply ==")
POOL = [{"name": n, "team": "ARS"} for n in ("Rice", "Saka", "Raya", "Gabriel", "Saliba", "White", "Ødegaard")]
pick = lambda *items, gw=19: an.select(an.parse_board(board(*items))[0], POOL, gw)
check("this gameweek's row applies", pick(text())[0][("Rice", "ARS")]["value"] == an.NEWS_STP["out"])
check("an old or later gameweek's row does not", not pick(text(gw=18))[0] and not pick(text(gw=20))[0])
check("a ticked row is vetoed", not pick({"name": text(), "complete": True})[0])
got, w = pick(*[text(player=r["name"]) for r in POOL])
check("five at most, and the rest are named", len(got) == 5 and sum("limit of 5" in x for x in w) == 2, w)
check("old rows do not use up the limit",
      len(pick(*[text(player=r["name"], gw=18) for r in POOL], text())[0]) == 1)
got, w = pick(text(), text(kind="rested"))
check("two different outcomes for one player: neither applies", not got and any("CONFLICT" in x for x in w))
check("an unknown player is dropped with a warning", pick(text(player="Nobody"))[1])

print("\n== load() ==")
snap = json.load(open(bs.SNAP, encoding="utf-8"))
teams = {int(k): v for k, v in snap["teams"].items()}
RICE = next(p for p, v in snap["players"].items() if v["web_name"] == "Rice" and teams.get(v["team"]) == "ARS")
W = (0.4, 0.3, 0.2, 0.1)


def load(*items, status="a", chance=None, fence=(), intel=True, off=None, gw=19):
    els = {p: {"id": int(p), "status": "a", "news": "", "now_cost": v.get("now_cost")}
           for p, v in snap["players"].items()}
    els[RICE].update(status=status, chance_of_playing_next_round=chance)
    stubs = dict(_fetch_current_season=lambda: els, _fetch_team_games=lambda: {}, _current_cache=els,
                 _window_spec=lambda: (gw, 4, W), _club_kickoffs=lambda: {}, _gw_deadlines=lambda: {},
                 _live_clubs_cache={p: teams.get(v.get("team"), "?") for p, v in snap["players"].items()})
    keep = {k: getattr(bs, k) for k in stubs}
    cache, bs.ia._CACHE = bs.ia._CACHE, list(fence)
    real_off, an.switched_off = an.switched_off, lambda: off
    for k, v in stubs.items():
        setattr(bs, k, v)
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            an.install(bs.ia, board(*items))
            pool = bs.load(intel=intel)
    finally:
        an.switched_off, bs.ia._CACHE = real_off, cache
        bs.ia.set_news([], an.select)
        for k, v in keep.items():
            setattr(bs, k, v)
    return {r["pid"]: r for r in pool}, err.getvalue()


fit, _ = load()
full = fit[RICE]["stp"]
near = lambda a, b: abs(a - b) < 1e-9
out, err = load(text())
check("out: next gameweek drops to 5%, later ones untouched", near(out[RICE]["stp"], full * 0.6 + 0.05 * 0.4))
check("only he changes, and not his points per 90",
      all(out[p] == fit[p] for p in fit if p != RICE) and out[RICE]["score"] == fit[RICE]["score"])
check("the run says so, with the source", "NEWS - 1 automatic" in err and "https://a.com/x" in err, err[-400:])
check("the row carries the news for the output", out[RICE]["news"]["kind"] == "out")
check("rested: 25%", near(load(text(kind="rested"))[0][RICE]["stp"], full * 0.6 + 0.25 * 0.4))
check("doubtful as well: replaces this week's cut, keeps the later ones",
      near(load(text(), status="d", chance=50)[0][RICE]["stp"], full * 0.7 * 0.6 + 0.05 * 0.4))
hand = dict(player="Rice", team="ARS", field="stp", op="set", value=0.8, gws=None, gws_raw="ALL",
            confidence="high", date="2027-01-01", why="t", line=1)
r, err = load(text(), fence=[hand])
check("a start rate set by hand wins, and the run says why", r[RICE]["stp"] == 0.8 and "set by hand" in err)
low = dict(hand, field="xg90", op="mult", value=1.1)
check("other intel on him does not block it", "news" in load(text(), fence=[low])[0][RICE])
check("it never raises a start rate",
      bs._apply_news(dict(stp=0.03, status="a", chance=None), dict(value=0.05), (19, 4, W)) is not None)
check("suspended: not counted twice", "news" not in load(text(), status="s")[0][RICE])
check("intel off: no news", load(text(), intel=False)[0][RICE]["stp"] == full)
check("next gameweek unknown: nothing applied, and it says so",
      (lambda x: x[0][RICE]["stp"] == full and "next gameweek unknown" in x[1])(load(text(), gw=None)))
r, err = load(text(), off="worse")
check("switched off by its scoring: nothing applied, and it says so",
      r[RICE]["stp"] == full and "SWITCHED OFF" in err)

print("\n== history ==")
cur = lambda vetoed=False, **kw: dict(an.parse_item(text(**kw))[0], vetoed=vetoed)
with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "log")
    add = lambda rows, now: an.merge({"ok": True, "news": rows}, p, now)
    check("a new row is stored once", add([cur()], "T1") == 1 and add([cur()], "T2") == 0)
    check("a veto and a removal are each stored",
          add([cur(vetoed=True)], "T3") == 1 and add([], "T4") == 1 and add([], "T5") == 0)
    check("Trello unread is not the same as no rows",
          add([cur()], "T6") == 1 and add(None, "T7") == 0 and an.merge({"ok": True}, p) == 0)
    log = an._read_log(p)
    check("the state at any time can be read back",
          [next(iter(an.latest(log, t).values()))["state"] for t in ("T2", "T4", "T5", "T9")]
          == ["active", "vetoed", "withdrawn", "active"])
    try:
        add([dict(cur(), url="javascript:x")], "T8")
        ok = False
    except ValueError:
        ok = True
    check("a bad row from the network is refused and nothing is written", ok and len(an._read_log(p)) == len(log))

print("\n== added before the deadline, logged after it ==")
DEADLINE, LATE = "2027-01-01T18:30:00Z", "2027-01-01T20:00:00Z"
made = lambda t, n=1: f"{int(an.datetime.fromisoformat(t.replace('Z', '+00:00')).timestamp()):08x}{n:016x}"
EARLY = made("2027-01-01T16:40:00Z")
check("the time comes from the item's id", an.added_utc(EARLY) == "2027-01-01T16:40:00Z"
      and an.added_utc(None) is None and an.added_utc("zz") is None)
check("the board's item id reaches the row",
      an.parse_board(board({"id": EARLY, "name": text(), "complete": False}))[0][0]["item"] == EARLY)
with tempfile.TemporaryDirectory() as d:
    def standing(*steps):
        """State at the deadline, after logging each (rows, time) in turn."""
        p = os.path.join(d, "log")
        if os.path.exists(p):
            os.remove(p)
        for rows, now in steps:
            an.merge({"news": rows}, p, now)
        return [(r["kind"], r["state"]) for r in an.latest(an._read_log(p), DEADLINE).values()]
    it = lambda item=EARLY, vetoed=False, **kw: dict(cur(vetoed, **kw), item=item)
    check("added in time, logged late: counts", standing(([it()], LATE)) == [("out", "active")])
    check("added late: does not", standing(([it(made(LATE))], "2027-01-01T21:00:00Z")) == [])
    check("no id, or a bad one: goes by the logged time",
          standing(([it(None)], LATE)) == [] and standing(([it("x" * 24)], LATE)) == [])
    check("an id dated after the log line is not believed", standing(([it(made("2027-01-02T00:00:00Z"))], LATE)) == [])
    check("first seen vetoed: does not count", standing(([it(vetoed=True)], LATE)) == [])
    check("edited after the deadline: the old wording stands, the new does not count",
          standing(([it()], "2027-01-01T17:00:00Z"), ([it(kind="rested")], LATE)) == [("out", "active")])
    check("taken down after the deadline: still counts as it stood",
          standing(([it()], LATE), ([], "2027-01-01T22:00:00Z")) == [("out", "active")])
    check("taken down before it: does not",
          standing(([it()], "2027-01-01T17:00:00Z"), ([], "2027-01-01T17:30:00Z")) == [("out", "withdrawn")])

print("\n== scoring and the switch-off ==")
case = lambda started: dict(gw=19, band="out", model=0.9, rule=0.05, started=started)
good, bad = [case(0)] * 20, [case(1)] * 20
check("19 bad cases: too early to switch off", not sir.score_news(bad[:19])["switched_off"])
check("20 bad cases: off", sir.score_news(bad)["switched_off"])
check("20 good cases: on", sir.score_news(good)["verdict"] == "helping" and not sir.score_news(good)["switched_off"])
off = sir.score_news(bad)
check("stays off afterwards, until the trial is restarted", sir.score_news(good, off)["switched_off"]
      and not sir.score_news(good, dict(off, trial_from_gw=5))["switched_off"])

pool = [dict(name=n, team="ARS", pid=i, ok=ok, status=st, chance=None, stp=0.9)
        for i, (n, ok, st) in enumerate([("Rice", True, "a"), ("Saka", False, "i"), ("Raya", True, "a")])]
keep = sir.bt.as_of, sir.bt.replay
sir.bt.as_of, sir.bt.replay = (lambda *a: "state"), (lambda *a: pool)
try:
    log = [dict(cur(player=n), state=st, logged_utc=t) for n, st, t in
           [("Rice", "active", "2027-01-01T10:00:00Z"), ("Saka", "active", "2027-01-01T10:00:00Z"),
            ("Raya", "active", "2027-01-01T19:00:00Z")]]
    data = ({"events": [{"id": 19, "deadline_time": "2027-01-01T18:30:00Z"}]}, [], {19: {0: {"starts": 0}}}, {})
    got = sir.news_cases(data, log)
    check("scored: in time and the model still had him. Not scored: late, or FPL already ruled him out",
          [c["name"] for c in got] == ["Rice"] and got[0]["model"] == 0.9 and got[0]["started"] == 0, got)
    log.append(dict(cur(player="Rice"), state="vetoed", logged_utc="2027-01-01T12:00:00Z"))
    check("a vetoed row is not scored", sir.news_cases(data, log) == [])
finally:
    sir.bt.as_of, sir.bt.replay = keep

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
sys.exit(1 if FAILS else 0)
