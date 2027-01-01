#!/usr/bin/env python3
"""Offline tests for squad_sync.py.   Run:  python3 test_squad_sync.py"""
import sys

import squad_state as ss
import squad_sync as sy

FAILS = []


def check(label, cond, detail=""):
    print(f"  {'PASS' if cond else 'FAIL'}  {label}" + ("" if cond else f"  {detail}"))
    if not cond:
        FAILS.append(label)


def refuses(fn):
    try:
        fn()
    except ss.SquadError:
        return True
    return False


# ids 1-15 are his fifteen, in the order he set them; 21-35 are others, same positions
CLUB = ["ARS", "BHA", "CHE", "FUL", "LIV", "MCI", "NEW", "TOT"]
SHAPE = [1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 1, 2, 3, 2]
els = [dict(id=i + k, web_name=f"{w}{i}", element_type=t, team=(i - 1) % 8 + 1, now_cost=50 + k // 20)
       for k, w in ((0, "P"), (20, "N")) for i, t in enumerate(SHAPE, 1)]
BOOT = dict(elements=els, teams=[dict(id=i, short_name=CLUB[i - 1]) for i in range(1, 9)],
            events=[dict(id=g, deadline_time=f"2027-01-{g - 17:02}T18:30:00Z") for g in range(18, 23)])


def picks(ids, bank=3, cap=0, vice=1, subs=()):
    return dict(picks=[dict(element=e, position=n, is_captain=n - 1 == cap, is_vice_captain=n - 1 == vice)
                       for n, e in enumerate(ids, 1)],
                automatic_subs=[dict(element_in=a, element_out=b) for a, b in subs], entry_history=dict(bank=bank))


def squad(**kw):
    rows, k = [], 0
    for i, t in enumerate(SHAPE, 1):
        k += i > 11 and t != 1
        rows.append(dict(name=f"P{i}", pos=sy.POS[t], team=CLUB[(i - 1) % 8], price=4.5, bought_for=4.5,
                         role="XI" if i <= 11 else "BENCH", bench_order=None if i <= 11 else 0 if t == 1 else k,
                         selected_on=f"reason {i}"))
    raw = dict(updated_utc="2026-12-26T09:00:00Z", gameweek=18, formation="3-4-3", bank=0.3, captain="P1",
               vice="P2", squad_value=67.5, squad=rows,
               chips={s: dict(wildcard="available", freehit="available", benchboost="available",
                              triplecaptain="available") for s in ("set1", "set2")})
    raw.update(kw)
    return raw


def move(i, o, gw, paid=50, sold=47):
    return dict(element_in=i, element_out=o, element_in_cost=paid, element_out_cost=sold, event=gw,
                time=f"2027-01-{gw - 17:02}T{10 + i % 10}:00:00Z")


ids = list(range(1, 16))
swap = lambda *pairs: [dict(pairs).get(i, i) for i in ids]
run = lambda raw, p, tr=(), ch=(), gw=19, names=lambda s: {}: sy.plan(raw, BOOT, gw, p, list(tr), list(ch), names)
by = lambda raw: {p["name"]: p for p in raw["squad"]}

print("== nothing to do ==")
new, ch, _ = run(squad(), picks(ids))
check("a matching squad is only stamped as synced", ch == [] and {k: v for k, v in new.items() if k != "synced_gw"} == squad())
check("each gameweek is synced once", run(dict(squad(), synced_gw=19), picks(swap((5, 25))))[0] is None)

print("\n== his own logging is never overwritten ==")
check("squad.json already set for the next gameweek", run(squad(gameweek=20), picks(ids))[0] is None)
late = squad(updated_utc="2027-01-03T09:00:00Z")
new, ch, note = run(late, picks(swap((5, 25))))
check("an edit after the deadline that does not match is left, and said", new is None and ch and "left alone" in note)
check("an edit after the deadline that matches is fine", run(late, picks(ids))[0]["synced_gw"] == 19)

print("\n== a transfer he did not log ==")
before = squad()
new, ch, _ = run(before, picks(swap((5, 25)), bank=12, cap=4), [move(25, 5, 19, 61, 47)])
got = by(new)
check("the new player is in with the price paid, the old one out",
      "P5" not in got and got["N5"]["bought_for"] == 6.1 and len(got) == 15)
check("bank, captain and total follow", (new["bank"], new["captain"], new["squad_value"]) == (1.2, "N5", 69.1))
check("the reason is not invented", "Reason not recorded" in got["N5"]["selected_on"])
check("players he kept keep their reasons and prices", got["P3"] == by(before)["P3"])
check("the change says who replaced whom, and both prices", "P5 -> N5 (GW19), bought £6.1m, sold £4.7m" in ch, ch)
check("the input is not modified", before == squad())
new, ch, _ = run(squad(), picks(swap((5, 27))), [move(26, 5, 18), move(27, 26, 19)])
check("a chain of moves is traced to the player who left", ch[0].startswith("P5 -> N7"), ch)
check("a move for a later gameweek is ignored",
      run(squad(), picks(ids), [move(1, 21, 20, 99)])[1] == [])
new, _, _ = run(squad(), picks(swap((5, 25))), [move(25, 5, 19)], names=lambda s: {25: "N5 (LIV)"})
check("the optimiser's name is used for a shared surname", "N5 (LIV)" in by(new))
new["updated_utc"] = "2026-12-26T09:00:00Z"
check("and matched again the next gameweek", run(new, picks(swap((5, 25))), [move(25, 5, 19)], gw=20)[1] == [])

print("\n== line-up ==")
subbed = [1, 2, 3, 4, 13, 6, 7, 8, 9, 10, 11, 12, 5, 14, 15]
new, ch, _ = run(squad(), picks(subbed, subs=[(13, 5)]))
check("automatic substitutions are undone", ch == [], ch)
new, ch, _ = run(squad(), picks([1, 2, 3, 4, 14, 6, 7, 8, 9, 10, 11, 12, 15, 5, 13]))
check("a changed line-up and bench order are read", by(new)["P14"]["role"] == "XI"
      and [p["name"] for p in ss.SquadState(new).bench] == ["P12", "P15", "P5", "P13"]
      and "Line-up 3-4-3: P14 in, P5 to the bench" in ch, ch)
check("a bench reshuffle alone is noted", run(squad(), picks(ids[:12] + [14, 13, 15]))[1] == ["Bench order changed"])

print("\n== chips ==")
chips = [dict(name="bboost", event=18), dict(name="freehit", event=19)]
new, ch, _ = run(squad(), picks(ids), [move(25, 5, 19)], chips)
check("chips played are marked in the right set", new["chips"]["set1"]["benchboost"] == "played GW18"
      and new["chips"]["set1"]["freehit"] == "played GW19" and new["chips"]["set2"]["freehit"] == "available")
check("Free Hit transfers leave the squad alone", "P5" in by(new) and by(new)["P5"]["price"] == 4.5)
new, _, _ = run(squad(), picks(ids), [], [dict(name="wildcard", event=21)], gw=21)
check("second-set chip", new["chips"]["set2"]["wildcard"] == "played GW21")
bought_then_fh = [move(25, 5, 19, 61), move(25, 5, 20, 70)]
new, _, _ = run(squad(), picks(swap((5, 25))), bought_then_fh, [dict(name="freehit", event=20)], gw=20)
check("a Free Hit price never replaces the real one", by(new)["N5"]["bought_for"] == 6.1)

print("\n== safety and the log ==")
bad = picks(ids)
bad["entry_history"]["bank"] = -5
check("an illegal result is refused, not written", refuses(lambda: run(squad(), bad)))
new, ch, _ = run(squad(), picks(swap((5, 25))), [move(25, 5, 19)])
entry = sy.log_entry(new, ch, 19, False, "Fri 1 Jan 2027")
text = sy.add_to_log("# Log\nintro\n\n## CURRENT STATE — as at Sat (GW17)\nold body\n\n## CURRENT STATE — as at Fri (GW14, superseded above)\nolder\n", entry)
heads = [l for l in text.splitlines() if l.startswith("## ")]
check("new entry on top, the last one marked superseded, nothing lost",
      heads[0].startswith("## CURRENT STATE — as at Fri 1 Jan 2027 (GW19") and heads[1].endswith("(GW17; superseded above)")
      and heads[2].count("superseded") == 1 and "old body" in text and text.startswith("# Log\nintro"), heads)
check("the entry names the move and the line-up", "- P5 -> N5" in entry and "**Bench:** P12" in entry)
check("a Free Hit is explained", "came back" in sy.log_entry(new, ch, 19, True, "x"))

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
sys.exit(1 if FAILS else 0)
