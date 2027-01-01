#!/usr/bin/env python3
"""Offline tests for score_misses.py.   Run:  python3 test_score_misses.py"""
import sys

import score_misses as sm

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


print("== why he did not start ==")
check("a later flag wins over minutes", sm.reason(20, ["a", "i"]) == "flagged later")
check("no flag, played: came on", sm.reason(20, ["a"]) == "came on")
check("no flag, no minutes: did not play", sm.reason(0, []) == "did not play")

DL = {1: "2026-09-05T10:00:00Z", 2: "2026-09-12T10:00:00Z"}
snap = lambda s: {"7": {"status": s}}
days = {"2026-09-05": snap("d"), "2026-09-06": snap("a"), "2026-09-12": snap("i"), "2026-09-13": snap("s")}
check("deadline day itself and days past the next one are left out",
      sm.later_statuses("7", 1, DL, days) == ["a", "i"])
check("the last gameweek has no next deadline", sm.later_statuses("7", 2, DL, days) == ["s"])
check("a player missing from the log has none", sm.later_statuses("8", 1, DL, days) == [])

boot = {"teams": [{"id": 1, "short_name": "ARS"}, {"id": 2, "short_name": "BOU"}, {"id": 3, "short_name": "CHE"}]}
check("a club with no match is not playing",
      sm.playing(1, boot, [{"event": 1, "team_h": 1, "team_a": 2}, {"event": 2, "team_h": 3, "team_a": 1}])
      == {"ARS", "BOU"})

print("\n== counting ==")
row = lambda stp, started, why="came on", mine=False, known=None, gw=18: dict(
    gw=gw, stp=stp, started=started, reason=why, mine=mine, known=known)
rows = [row(.9, 1), row(.8, 0), row(.6, 0), row(.75, 0, "flagged later", True, True, 19),
        row(.95, 0, "did not play", True, False, 19)]
c = sm.count(rows)
check("only sure starters count", (c["sure_starters"], c["missed"]) == (4, 3), c)
check("predicted misses are summed from the start rates", c["predicted_misses"] == 0.6, c)
check("each miss has one reason", sum(c["by_reason"].values()) == c["missed"], c)
check("news is judged only where it was running", (c["news_checked"], c["news_caught"]) == (2, 1), c)
s = sm.summary(rows)
check("his own players are counted apart", s["mine"]["missed"] == 2, s["mine"])
check("calibration covers the less sure too", sum(b["n"] for b in s["calibration"]) == 5)
check("nothing replayed gives zeros, not an error", sm.summary([])["everyone"]["missed"] == 0)

print(f"\n{len(FAILS)} FAILED: {FAILS}" if FAILS else "\nall passed")
sys.exit(bool(FAILS))
