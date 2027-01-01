#!/usr/bin/env python3
"""Offline tests for the doubtful-player start-rate cut and its scoring
(1 Jan 2027) - no network. Runs the real load() on stubbed live data.

Run:  python3 test_doubt_rule.py
"""
import contextlib
import io
import json
import sys

import build_squad as bs
import price_history as ph
import score_intel_rules as sir

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


snap = json.load(open(bs.SNAP, encoding="utf-8"))
teams = {int(k): v for k, v in snap["teams"].items()}
RICE = next(pid for pid, p in snap["players"].items()
            if p["web_name"] == "Rice" and teams.get(p["team"]) == "ARS")
WEIGHTS = (0.4, 0.3, 0.2, 0.1)
CUT = {50: 0.62, None: 0.62, 75: 0.72}     # over the default window


def load(status="a", chance=None, rule=True, intel=()):
    els = {pid: {"id": int(pid), "status": "a", "news": "", "now_cost": p.get("now_cost")}
           for pid, p in snap["players"].items()}
    els[RICE].update(status=status, chance_of_playing_next_round=chance, news="Knock")
    stubs = dict(_fetch_current_season=lambda: els, _fetch_team_games=lambda: {},
                 _window_spec=lambda: (19, 4, WEIGHTS), _current_cache=els, USE_DOUBT_RULE=rule,
                 _live_clubs_cache={pid: teams.get(p.get("team"), "?")
                                    for pid, p in snap["players"].items()})
    keep = {k: getattr(bs, k) for k in stubs}
    fence, bs.ia._CACHE = bs.ia._CACHE, list(intel)
    for k, v in stubs.items():
        setattr(bs, k, v)
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err):
            pool = bs.load(intel=bool(intel))
    finally:
        bs.ia._CACHE = fence
        for k, v in keep.items():
            setattr(bs, k, v)
    return {r["pid"]: r for r in pool}, err.getvalue()


print("== the factor ==")
check("default window: 0.62 of normal at 50% or unstated, a milder 0.72 at 75%",
      all(abs(bs.doubt_factor(c, 4, WEIGHTS) - f) < 1e-9 for c, f in CUT.items()))
check("one-week window is the next-week cut alone",
      bs.doubt_factor(50, 1, (1.0,)) == 0.5 and bs.doubt_factor(75, 1, (1.0,)) == 0.6)
check("weights missing or the wrong length fall back to a plain average",
      abs(bs.doubt_factor(50, 4) - 0.65) < 1e-9 and abs(bs.doubt_factor(50, 4, (1,)) - 0.65) < 1e-9)

print("\n== load() ==")
fit, _ = load()
full = fit[RICE]["stp"]
for chance in (50, 75, None):
    row = load("d", chance)[0][RICE]
    check(f"doubtful, chance {chance}: still selectable, start rate cut",
          row["ok"] and abs(row["stp"] - full * CUT[chance]) < 1e-9 and row["stp_pre_doubt"] == full, row["stp"])
cut, err = load("d", 75)
check("nobody else changes", all(cut[p] == fit[p] for p in fit if p != RICE))
check("expected points per 90 do not change", cut[RICE]["score"] == fit[RICE]["score"])
check("the cut is printed with both numbers",
      f"Rice (ARS, 75%, start rate {full:.0%}->{full * CUT[75]:.0%})" in err, err[-500:])
check("25%: excluded as before, not also cut",
      (lambda r: not r["ok"] and r["stp"] == full)(load("d", 25)[0][RICE]))
check("fit, injured and suspended players are never cut by this rule",
      all("stp_pre_doubt" not in load(s)[0][RICE] for s in "ais"))
check("--no-doubt-rule keeps the full start rate", load("d", 75, rule=False)[0][RICE]["stp"] == full)

row = dict(player="Rice", team="ARS", field="stp", op="set", value=0.8, gws=None, gws_raw="ALL",
           confidence="high", date="2027-01-01", why="test", line=1)
check("a start rate set by hand wins and is not cut again",
      load("d", 75, intel=[row])[0][RICE]["stp"] == 0.8)
mult = dict(row, field="xg90", op="mult", value=1.2)
check("other intel on him does not switch the cut off",
      abs(load("d", 75, intel=[mult])[0][RICE]["stp"] - full * CUT[75]) < 1e-9)

print("\n== logging FPL's percentage ==")
el = {"id": 1, "web_name": "X", "team": 1, "element_type": 3, "now_cost": 50, "status": "d"}
log = lambda **kw: ph.build_rows({"teams": [{"id": 1, "short_name": "ARS"}],
                                  "elements": [dict(el, **kw)]}, "2027-01-01", "t")[0]
check("recorded when given, including 0", log(chance_of_playing_next_round=75)["chance"] == 75
      and log(chance_of_playing_next_round=0)["chance"] == 0)
check("left out when FPL gives none", "chance" not in log(chance_of_playing_next_round=None))

print("\n== scoring ==")
case = lambda gw, started, band="75%": dict(gw=gw, band=band, model=0.8, rule=0.4, started=started)
first = sir.DOUBT_RULE_FROM
s = sir.score([case(first - 1, 0)] * 30 + [case(first, 0)] * 5)
check("weeks used to fit the rule do not count as a test of it",
      s["tested_on"]["n"] == 5 and s["fitted_on"]["n"] == 30 and s["verdict"].startswith("too early"))
check("Brier is the mean squared miss", s["tested_on"]["brier_model"] == 0.64
      and s["tested_on"]["brier_rule"] == 0.16)
check("20 no-starts: helping", sir.score([case(first, 0)] * 20)["verdict"] == "helping")
check("20 starts: says it is not helping", sir.score([case(first, 1)] * 20)["verdict"].startswith("NOT"))
check("bands are reported separately",
      set(sir.score([case(first, 0), case(first, 1, "50%")])["by_band"]) == {"50%", "75%"})
check("no cases at all is not an error", sir.score([])["tested_on"] == {"n": 0})

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
sys.exit(1 if FAILS else 0)
