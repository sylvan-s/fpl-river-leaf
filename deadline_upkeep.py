#!/usr/bin/env python3
"""The Friday brief's housekeeping, done before every deadline (1 Jan 2027).

Two jobs the Mac used to do on Fridays:
  - rebuild fixture_window.json for the next gameweek;
  - log predictions for the squad, so score_calibration() has something to score.
    A missed week cannot be filled in later: GW17 has none.

GitHub starts scheduled jobs hours late, so this acts from WITHIN_HOURS before the
deadline, each time something is missing. FPL already stops a second prediction for
the same player and gameweek (log_predictions).

Run:  python3 deadline_upkeep.py --due    print what is missing (needs no packages)
      python3 deadline_upkeep.py          do it
"""
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
BOOT = "https://fantasy.premierleague.com/api/bootstrap-static/"
WITHIN_HOURS = 30


def _json(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as fh:
        return json.load(fh)


def loggable(squad, boot):
    """({element id: search text}, [names skipped]).

    log_predictions() takes names and picks the most-used player whose name
    CONTAINS the text, so "Hill" can find someone else. Only send a name that
    finds the right man.
    """
    clubs = {t["id"]: t["short_name"] for t in boot["teams"]}
    found, skipped = {}, []
    for p in squad:
        text = p["name"].split(" (")[0]
        hits = [e for e in boot["elements"] if text.lower() in e["web_name"].lower()]
        best = max(hits, key=lambda e: e.get("minutes", 0), default=None)
        if best and best["web_name"] == text and clubs[best["team"]] == p["team"]:
            found[best["id"]] = text
        else:
            skipped.append(p["name"])
    return found, skipped


def due(boot, squad, logged, window_gw, now):
    """What is missing for the next deadline: {gw, window, names, skipped}, or None."""
    ev = next((e for e in boot["events"] if e["is_next"]), None)
    if ev is None:
        return None
    deadline = datetime.fromisoformat(ev["deadline_time"].replace("Z", "+00:00"))
    hours = (deadline - now).total_seconds() / 3600
    if not 0 < hours <= WITHIN_HOURS:
        return None
    found, skipped = loggable(squad, boot)
    names = [n for i, n in found.items() if (ev["id"], i) not in logged]
    window = window_gw != ev["id"]
    return dict(gw=ev["id"], window=window, names=names, skipped=skipped) if window or names else None


def check():
    req = urllib.request.Request(BOOT, headers={"User-Agent": "fpl-deadline-upkeep/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        boot = json.loads(resp.read().decode("utf-8"))
    with open(os.path.join(HERE, "fpl_calibration_log.jsonl"), encoding="utf-8") as fh:
        logged = {(r["gw"], r["id"]) for r in map(json.loads, filter(str.strip, fh))}
    return due(boot, _json("squad.json")["squad"], logged,
               _json("fixture_window.json").get("generated_for_gw"), datetime.now(timezone.utc))


def main():
    todo = check()
    if todo is None:
        print("nothing due")
        return
    print(f"due GW{todo['gw']}: fixtures {'stale' if todo['window'] else 'fine'}, "
          f"{len(todo['names'])} prediction(s) to log")
    if todo["skipped"]:
        print(f"not logged, the name finds another player: {', '.join(todo['skipped'])}")
    if "--due" in sys.argv:
        return
    if todo["window"]:
        import fixture_adjust as fa
        fa.bs.load(intel=False)                 # finds the live gameweek
        if not fa.refresh_if_stale():
            print("::warning::the fixture window could not be refreshed")
    if todo["names"]:
        import fpl_research_mcp as m
        print(m.log_predictions(",".join(todo["names"]), todo["gw"]))


if __name__ == "__main__":
    main()
