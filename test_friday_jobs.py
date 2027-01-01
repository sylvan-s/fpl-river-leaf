#!/usr/bin/env python3
"""Offline tests for fence_sync.py and deadline_upkeep.py (1 Jan 2027).

Run:  python3 test_friday_jobs.py
"""
import contextlib
import io
import json
import os
import sys
import tempfile
from datetime import datetime, timedelta, timezone

import deadline_upkeep as du
import fence_sync as fs
import intel_adjust as ia
import trello_quarantine as tq

FAILS = []
URL = "https://trello.com/c/AbC123xy"
HAND = "Saka | ARS | xg90 | mult | 1.1 | ALL | medium | 2026-12-01 | typed by hand"


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def row(raw="Marcus Tavernier | BOU | stp | set → 60% | GWs 19-20", player="Tavernier", url=URL):
    return {"raw": raw, "player": player, "card_url": url}


def doc(*lines):
    return "before\n```adjustments\n" + "".join(l + "\n" for l in lines) + "```\nafter ```other\nx\n```\n"


def refused(fn):
    try:
        fn()
    except (ValueError, SystemExit):
        return True
    return False


print("== ticked rows into ROLE_INTEL.md ==")
text, ch = fs.sync(doc(HAND), [row()], 19, "2027-01-01")
got = ia.parse_fence(text)
check("a ticked row is added and the model can read it",
      len(got) == 2 and (got[1]["player"], got[1]["field"], got[1]["value"], got[1]["gws"])
      == ("Tavernier", "stp", 0.6, (19, 20)) and ch[0].startswith("added"), (got, ch))
check("everything outside the block is untouched",
      text.startswith("before\n") and text.endswith("after ```other\nx\n```\n") and HAND in text)
check("running it again changes nothing, even on a later day",
      fs.sync(text, [row()], 20, "2027-01-05") == (text, []))
new, ch = fs.sync(text, [row("Marcus Tavernier | BOU | stp | set → 40% | GWs 19-20")], 19, "2027-01-02")
check("a changed tick replaces the row, never stacks",
      [e["value"] for e in ia.parse_fence(new)] == [1.1, 0.4] and ch[0].startswith("changed"), ch)
check("unticking removes it", fs.sync(text, [], 19, "d")[0] == doc(HAND))
check("so does its last gameweek passing", fs.sync(text, [row()], 21, "d")[0] == doc(HAND))
check("a row for a later gameweek waits", fs.sync(doc(), [row()], 18, "d") == (doc(), []))
kept, ch = fs.sync(doc(HAND), [row("Bukayo Saka | ARS | xg90 | ×1.3", "Saka")], 19, "d")
check("a row written by hand is never replaced", kept == doc(HAND) and ch[0].startswith("left alone"), ch)
for label, bad in [("another player's name", row(player="Haaland")), ("a line break in the name", row(player="Tavernier\nx")),
                   ("a link that is not a Trello card", row(url="https://evil.example/c/1")),
                   ("an unknown field", row("Tavernier | BOU | goals | ×1.2")),
                   ("a start rate over 100%", row("Tavernier | BOU | stp | set → 2"))]:
    check(f"refused: {label}", refused(lambda: fs.sync(doc(), [row(), bad], 19, "d")))
check("no block is an error, not a new one", refused(lambda: fs.sync("nothing", [], 19, "d")))

with tempfile.TemporaryDirectory() as d:
    delta, md = os.path.join(d, "delta.json"), os.path.join(d, "r.md")

    def run(payload, gw=19):
        with open(delta, "w") as fh:
            json.dump(payload, fh)
        real, fs.next_gw = fs.next_gw, lambda: gw
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                fs.main(delta, md)
        finally:
            fs.next_gw = real
        with open(md, encoding="utf-8") as fh:
            return fh.read(), out.getvalue()

    with open(md, "w", encoding="utf-8") as fh:
        fh.write(text)
    check("board unread leaves the block alone", run({"decisions": None})[0] == text and run({})[0] == text)
    check("no next gameweek leaves it alone", run({"decisions": {"rows": [], "warnings": []}}, None)[0] == text)
    after, out = run({"decisions": {"rows": [], "warnings": ["bad\n::error::tick"]}})
    check("board read, nothing ticked, clears it", after == doc(HAND))
    check("a warning is shown on one line", out.startswith("::warning::bad ::error::tick\n"), out)

print("\n== the server notices a changed file ==")
with tempfile.TemporaryDirectory() as d:
    real = ia.ROLE_INTEL, ia._CACHE, ia._CACHE_STAMP
    ia.ROLE_INTEL, ia._CACHE, ia._CACHE_STAMP = os.path.join(d, "r.md"), None, None
    try:
        with open(ia.ROLE_INTEL, "w", encoding="utf-8") as fh:
            fh.write(doc())
        first = list(ia.load_adjustments())
        with open(ia.ROLE_INTEL, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.utime(ia.ROLE_INTEL, ns=(1, 1))
        check("rows are re-read after the file changes", first == [] and len(ia.load_adjustments()) == 2)
        check("and not when it has not", ia.load_adjustments() is ia.load_adjustments())
    finally:
        ia.ROLE_INTEL, ia._CACHE, ia._CACHE_STAMP = real

print("\n== what the VM sends ==")


class Pool:
    @staticmethod
    def load(**_k):
        return [{"name": "Tavernier", "team": "BOU"}]


def board(*items, lists=tq.LIST_NAMES):
    return {"lists": [{"name": n, "cards": [{"name": "c", "url": URL, "checklists": [
        {"name": "Rows in model", "items": [{"name": i, "complete": t} for i, t in items] if k == 0 else []}]}]}
        for k, n in enumerate(lists)]}


real = tq.fetch_board
try:
    tq.fetch_board = lambda: board((row()["raw"], True), ("Hill | BOU | stp | set → 10%", False),
                                   ("Nobody | BOU | stp | set → 10%", True))
    sent = tq.current(ia, Pool)
    check("only ticked rows, with the optimiser's name", sent["rows"] == [row()], sent)
    check("a player it cannot place is a warning", len(sent["warnings"]) == 1, sent["warnings"])
    check("what it sends is accepted", len(ia.parse_fence(fs.sync(doc(), sent["rows"], 19, "d")[0])) == 1)
    tq.fetch_board = lambda: board(lists=("Live in model",))
    try:
        tq.current(ia, Pool)
        check("a missing list is unread, not empty", False)
    except tq.QuarantineUnavailable:
        check("a missing list is unread, not empty", True)
finally:
    tq.fetch_board = real

print("\n== before the deadline ==")
NOW = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)


def boot(hours):
    return {"events": [{"id": 19, "is_next": True,
                        "deadline_time": (NOW + timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")}],
            "teams": [{"id": 1, "short_name": "BOU"}, {"id": 2, "short_name": "LEE"}],
            "elements": [{"id": 7, "web_name": "Hill", "team": 1, "minutes": 900},
                         {"id": 8, "web_name": "Phillips", "team": 2, "minutes": 100},
                         {"id": 9, "web_name": "Justin", "team": 2, "minutes": 800}]}


squad = [{"name": "Hill", "team": "BOU"}, {"name": "Justin", "team": "LEE"}]
check("nothing to do days before", du.due(boot(31), squad, set(), 18, NOW) is None)
check("nothing to do after it", du.due(boot(-1), squad, set(), 18, NOW) is None)
check("fixtures and predictions both due", du.due(boot(5), squad, set(), 18, NOW)
      == dict(gw=19, window=True, names=["Hill", "Justin"], skipped=[]))
check("only what is missing", du.due(boot(5), squad, {(19, 7)}, 19, NOW)["names"] == ["Justin"])
check("nothing once it is done", du.due(boot(5), squad, {(19, 7), (19, 9)}, 19, NOW) is None)
b = boot(5)
b["elements"][1]["minutes"] = 2000
check("a name that finds someone else is not logged", du.loggable(squad, b) == ({9: "Justin"}, ["Hill"]))

print(f"\n{len(FAILS)} failure(s)" if FAILS else "\nall passed")
sys.exit(1 if FAILS else 0)
