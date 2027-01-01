#!/usr/bin/env python3
"""Offline tests for lineup_log.py. Made-up pages, no requests.
Run:  python3 test_lineup_log.py"""
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

import lineup_log as ll

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def man(i, team, first, second, web=None):
    return {"id": i, "code": 1000 + i, "team": team, "first_name": first, "second_name": second, "web_name": web or second}


WORDS = "Alpha Bravo Carlo Delta Echo Foxo Golfo Hotel India Juliet Kilo Lima".split()
squad = lambda team, base: [man(base + i, team, f"{w}first", f"{w}{team}") for i, w in enumerate(WORDS)]
boot = {"teams": [{"id": 1, "short_name": "ARS", "name": "Arsenal"}, {"id": 2, "short_name": "MUN", "name": "Man Utd"},
                  {"id": 3, "short_name": "NFO", "name": "Nott'm Forest"}, {"id": 4, "short_name": "BHA", "name": "Brighton"}],
        "elements": squad(1, 100) + squad(2, 200) + squad(3, 300) + squad(4, 400),
        "events": [{"id": 5, "is_next": True, "deadline_time": "2027-01-10T12:00:00Z"}]}
fixtures = [{"event": 5, "team_h": 1, "team_a": 2}, {"event": 5, "team_h": 3, "team_a": 4}]

print("== reading the pages ==")
li = lambda e, cls="": f'<li {cls} title="{e["second_name"]} ({e["first_name"]})">\n <img src="https://x/110x140/{e["code"]}.png?v=1">'
ffs = ('<li class="team-news-item" data-team-code="ars"><strong>Next Match:</strong> Manchester United (H)</div>'
       '<div class="scout-picks scout-picks-pitch">' + "".join(li(e) for e in squad(1, 100)[:11])
       + li(squad(1, 100)[11], 'class="reserve"'))
got = ll.parse_ffs(ffs)
check("FFS: eleven starters, reserves left out", len(got) == 1 and len(got[0][2]) == 11, got)
check("FFS: club and opponent", got[0][:2] == ("ARS", "Manchester United"), got[0][:2])
a = lambda e: f'<a title="{e["first_name"]} {e["second_name"]}" href="/x">x</a>'
side = lambda team, base: ('<ul class="lineup__list is-home">' + "".join(a(e) for e in squad(team, base)[:11])
                           + '<li class="lineup__title is-middle">Injuries</li>' + a(squad(team, base)[11]))
rw = lambda x, y, s1, s2: (f'<div class="lineup is-soccer"><div class="lineup__abbr">{x}</div>'
                           f'<div class="lineup__abbr">{y}</div>{s1}{s2}')
page = rw("NOT", "BHA", side(3, 300), side(4, 400)) + rw("ARS", "NOT", side(1, 100), side(3, 300))
check("RotoWire: injuries are not starters", [len(m) for _, _, m in ll.parse_rotowire(page)] == [11] * 4)
check("a changed page gives nothing, not an error", ll.parse_ffs("<p>") == [] == ll.parse_rotowire("<p>"))

print("\n== which clubs count ==")
good, bad = ll.resolve(got, boot, fixtures, 5)
check("full club names are understood", good == {"ARS": list(range(100, 111))}, (good, bad))
good, bad = ll.resolve(ll.parse_rotowire(page), boot, fixtures, 5)
check("RotoWire's NOT is NFO; next week's match is ignored", set(good) == {"NFO", "BHA"} and set(bad) == {"ARS"}, (good, bad))
check("a double gameweek is skipped", not ll.resolve(got, boot, fixtures + [{"event": 5, "team_h": 1, "team_a": 4}], 5)[0])
odd = [("ARS", "MUN", got[0][2][:10] + [("Nobody Known", 9)])]
check("one unknown name drops the club", ll.resolve(odd, boot, fixtures, 5)[1] == {"ARS": "1 unmatched"})

print("\n== names ==")
men = [man(1, 1, "Martin", "Ødegaard"), man(2, 1, "Gabriel", "dos Santos Magalhães", "Gabriel"),
       man(3, 1, "Gabriel", "Martinelli Silva", "Martinelli"), man(4, 1, "Ben", "White"), man(5, 1, "Ethan", "White")]
check("accents", ll.find("Martin Odegaard", None, men) == 1)
check("all words must fit", ll.find("Gabriel Magalhaes", None, men) == 2)
check("one word that is exactly his FPL name", ll.find("Gabriel", None, men) == 2)
check("a nickname falls back to a lone surname", ll.find("Gabi Martinelli", None, men) == 3)
check("a shared surname is not guessed", ll.find("Benjamin White", None, men) is None)

print("\n== when to read ==")
at = lambda day, h: datetime(2027, 1, day, h, tzinfo=timezone.utc)
both = list(ll.SITES)
check("early window", ll.due(boot, [], at(10, 2)) == (5, "early", both))
check("late window", ll.due(boot, [], at(10, 11)) == (5, "late", both))
check("nothing between windows, or days before", ll.due(boot, [], at(10, 9)) is None is ll.due(boot, [], at(7, 9)))
check("never after the deadline", ll.due(boot, [], at(10, 12)) is None)
row = lambda site, window="early", **k: dict(gw=5, site=site, window=window, **k)
check("one good read is enough", ll.due(boot, [row(both[0], clubs={})], at(10, 2))[2] == [both[1]])
check("a refusal ends the gameweek", ll.due(boot, [row(both[0], refused=True)], at(10, 11))[2] == [both[1]])
fails = [row(s, error="x") for s in both for _ in range(ll.MAX_TRIES)]
check("it stops after a few failures", ll.due(boot, fails, at(10, 2)) is None)
check("but tries again in the next window", ll.due(boot, fails, at(10, 11)) is not None)

print("\n== scoring ==")
model = {"100": .9, "101": .8, "111": .95, "102": .5, "200": .9}
log = [row("RotoWire", clubs={"ARS": [1]}, model=model),
       row("RotoWire", "late", clubs={"ARS": list(range(100, 111))}, model=model), row("RotoWire", "late", error="x")]
check("the last good read is the one scored", ll.final_reads(log, 5)["RotoWire"]["window"] == "late")
s = ll.score(log, boot, {5: {"100", "102"}})["sites"]["RotoWire"]
check("other clubs' players are not judged", s["sure_starters"] == 3, s)
check("left out and did not start", (s["left_out_by_site"], s["left_out_and_did_not_start"]) == (1, 1), s)
check("misses it did not see are counted too", s["did_not_start"] == 2, s)
check("no early verdict", s["verdict"].startswith("too early"))
c = dict(left_out_by_site=40, left_out_and_did_not_start=30)
check("a verdict needs it right more often than not", ll.verdict(c).startswith("useful")
      and ll.verdict(dict(c, left_out_and_did_not_start=20)).startswith("not useful"))

print("\n== what becomes public ==")
path = os.path.join(tempfile.mkdtemp(), "s.json")
leaky = {"lineup_scores": {"sites": {"RotoWire": dict(s, clubs={"ARS": [1]}, verdict="Saka is out"), "Other": {}}}}
check("counts are stored", ll.store(leaky, path) is not None)
text = open(path, encoding="utf-8").read()
check("line-ups and stray text never are", "clubs" not in text and "Saka" not in text and "Other" not in text, text)
check("no change, no rewrite", ll.store(leaky, path) is None)
check("no scores yet is fine", ll.store({"lineup_scores": None}, path) is None and ll.store({}, path) is None)
r = ll.last_reads(log + [row("Fantasy Football Scout", error="HTTP 403", refused=True)])
check("the latest read is reported, as counts", r["RotoWire"] == dict(gw=5, window="late", clubs=0, result="failed"), r)
check("a block is called refused", r["Fantasy Football Scout"]["result"] == "refused")
check("status is stored before any scores exist",
      ll.store({"lineup_scores": {"sites": {}, "last_read": r}}, path) is not None
      and json.load(open(path))["last_read"]["Fantasy Football Scout"]["result"] == "refused")
ll.store({"lineup_scores": {"sites": {}, "last_read": {"RotoWire": dict(gw=5, window="Saka", clubs=3, result="Saka")}}}, path)
check("status cannot carry stray text either", "Saka" not in open(path).read())
check("the log lives outside the repo", not os.path.abspath(ll.LOG).startswith(ll.HERE + os.sep))

print(f"\n{len(FAILS)} FAILED: {FAILS}" if FAILS else "\nall passed")
sys.exit(bool(FAILS))
