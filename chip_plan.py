#!/usr/bin/env python3
"""When to play each chip that is left: a target gameweek and a last sensible one. (1 Jan 2027)

Sylvan's first Free Hit went unused to its last day. This gives every chip a date early
enough to act on, and teamsheet.py prints it each week. It plays and changes nothing.

    Free Hit        a blank in which MISSING or more of his fifteen have no match
    Bench Boost     the first big double
    Wildcard        just before the Bench Boost, to build a bench that plays twice;
                    sooner when he needs more new starters than four weeks of transfers bring
    Triple Captain  the double with the best captain

FPL shows a blank or double only once matches are moved, so chip_calendar.json lists the
ones the cups make likely. What FPL shows always wins, and an expected one that FPL still
does not show two gameweeks ahead is dropped. With none left, chips go to the best
ordinary gameweeks. An expected double listed with fewer than BIG `clubs` gets a line but
no chip: his bench would mostly play once. One with no number is taken as big.

"Use by" is the gameweek to stop waiting: the last likely double or blank, a different one
for each chip because only one can be played a gameweek.

The order is judgement, not measured: one season has too few chips to test it. Points are
his squad as it is now at each player's usual start rate, so far-off ones are only a guide
to the fixtures. They ignore injuries.
"""
import json
import os
import subprocess

import chip_check as cc
import fixture_adjust as fa
import optimise_squad as opt

CALENDAR = os.path.join(fa.HERE, "chip_calendar.json")
ORDER = ("wildcard", "freehit", "bboost", "3xc")
BIG = 6             # clubs playing twice before a double is worth a whole bench
MISSING = 4         # of his fifteen without a match before a Free Hit is worth it
NOTICE = 2          # gameweeks ahead by which FPL must show an expected double or blank
AHEAD = 4           # free transfers that arrive within the weekly objective's four gameweeks
LAST = 38


def factors():
    """{gw: {TEAM: (att, def, matches)}} for every gameweek left, from the research server's code."""
    out = subprocess.run([fa._mcp_python(), os.path.join(fa.HERE, "fpl_research_mcp.py"), "--fixture-factors"],
                         capture_output=True, text=True, timeout=60, check=True).stdout
    return {int(g): {t: tuple(v) for t, v in x.items()} for g, x in json.loads(out).items()}


def weeks(pool, squad, fx, gw, calendar):
    """{gw: what each chip has to work with}, for every gameweek from `gw`."""
    clubs = {t for x in fx.values() for t in x}
    expected = {(e["gw"], e["kind"]): e.get("clubs", BIG) for e in calendar.get("expected", []) if e["gw"] > gw + NOTICE}
    out = {}
    for g in sorted(g for g in fx if g >= gw):
        rows = cc.price([dict(r) for r in pool], fx[g])
        mine = [r for r in rows if (r["name"], r["team"]) in squad]
        _, bench = cc.best_eleven(mine)
        top = max((r for r in rows if r["ok"]), key=lambda r: r["score"])
        double = sorted(t for t, v in fx[g].items() if v[2] > 1)
        blank = sorted(clubs - set(fx[g]))
        out[g] = {"bench": round(sum(r["score"] for r in bench if r["ok"]), 1),
                  "captain": [top["name"], top["team"]], "captain_points": round(top["score"], 1),
                  "captain_mine": (top["name"], top["team"]) in squad, "captain_twice": top["team"] in double,
                  "double": double, "blank": blank,
                  "missing": sorted(r["name"] for r in mine if r["team"] in blank),
                  "maybe_double": expected.get((g, "double"), 0) >= BIG and not double,
                  "maybe_small": (g, "double") in expected and expected[g, "double"] < BIG and not double,
                  "maybe_blank": (g, "blank") in expected and not blank}
    return out


def plan(chips, wk, gw):
    """{chip: {target, use_by, why}} for the chips still unused, each in its own gameweek."""
    left = [c for c in ORDER if c in chips]
    first = {c: max(gw, chips[c]) for c in left}
    big = [g for g in wk if len(wk[g]["double"]) >= BIG]
    maybe = [g for g in wk if wk[g]["maybe_double"]]
    taken, out = {}, {}

    def put(chip, options, why):
        """The first free gameweek of `options`, if any."""
        g = next((g for g in options if g >= first[chip] and g not in taken), None)
        if g is not None:
            taken[g], out[chip] = chip, {"target": g, "why": why}
        return g is not None

    def best(chip, value):
        return sorted((g for g in wk if g >= first[chip]), key=lambda g: (-wk[g][value], g))

    if "freehit" in left:
        _ = (put("freehit", sorted((g for g in wk if len(wk[g]["missing"]) >= MISSING),
                                   key=lambda g: (-len(wk[g]["missing"]), g)), "blank")
             or put("freehit", [g for g in reversed(list(wk)) if wk[g]["maybe_blank"]], "maybe blank"))
    if "bboost" in left:
        _ = (put("bboost", big, "double") or put("bboost", maybe, "maybe double")
             or put("bboost", best("bboost", "bench"), "ordinary"))
    if "3xc" in left:
        _ = (put("3xc", [g for g in best("3xc", "captain_points") if wk[g]["captain_twice"]], "double")
             or put("3xc", [g for g in best("3xc", "captain_points") if wk[g]["maybe_double"]], "maybe double")
             or put("3xc", best("3xc", "captain_points"), "ordinary"))
    if "freehit" in left and "freehit" not in out:
        _ = (put("freehit", big, "double") or put("freehit", maybe, "maybe double")
             or put("freehit", reversed(list(wk)), "nothing"))
    if "wildcard" in left:
        bb = out.get("bboost", {}).get("target")
        _ = (bb and put("wildcard", [g for g in reversed(list(wk)) if g < bb and g <= LAST - 3], "before bench boost")
             or put("wildcard", list(wk), "nothing"))          # LAST - 3: four gameweeks left to pay

    # last sensible gameweek, latest first: Triple Captain, Bench Boost, Free Hit, Wildcard
    chances = big + maybe + [g for g in wk if wk[g]["captain_twice"]]
    end = max(chances) if chances else LAST - 1
    blanks = [g for g in wk if len(wk[g]["missing"]) >= MISSING or wk[g]["maybe_blank"]]
    used = set()
    for chip in ("3xc", "bboost", "freehit", "wildcard"):
        if chip not in out:
            continue
        g = max(blanks) if chip == "freehit" and blanks else end
        if chip == "wildcard" and "bboost" in out:
            g = min(out["bboost"]["use_by"] - 1, LAST - 3)
        while g in used and g > out[chip]["target"]:
            g -= 1
        out[chip]["use_by"] = max(g, out[chip]["target"])
        used.add(out[chip]["use_by"])
    return {c: out[c] for c in sorted(out, key=lambda c: (out[c]["target"], ORDER.index(c)))}


def rebuild(run, state, mv, worth):
    """What a Wildcard now adds over the transfers `mv`, points a gameweek over the next
    four. Worth it early only for more new starters than AHEAD free transfers could bring,
    each earning the `worth` a transfer must. Bench changes are not counted: the solver swaps equals there for nothing."""
    budget, coef, _ = opt.wildcard_budget(run, state)
    xi, _, _ = opt.optimise(run, max_att_per_club=opt.MAX_ATT_PER_CLUB_DEFAULT, budget=budget,
                                owned_coef=coef, captain=True, verbose=False)
    owned = {(p["name"], p["team"]) for p in state.players}
    hold, _ = cc.best_eleven([r for r in run if (r["name"], r["team"]) in owned])
    changed = sum((r["name"], r["team"]) not in owned for r in xi)
    gain = opt.xi_xp(xi, captain=True) - opt.xi_xp([r for r in hold if r["ok"]], captain=True) - mv["gain"]
    extra = changed - len(mv["in"])
    return {"gain": round(gain, 1), "changed": changed, "extra": extra,
            "early": extra > AHEAD and gain >= worth * extra}


def build(chips, pool, run, squad, state, mv, worth, gw, fx, calendar):
    """Everything teamsheet.py prints. chips: chip_check.chips_left(). run: the four-week pool."""
    season = [c for c in chips if c["last_gw"] == LAST]
    wk = weeks(pool, squad, fx, gw, calendar)
    p = plan({c["chip"]: c["from_gw"] for c in season}, wk, gw)
    now = any(c["chip"] == "wildcard" and c["usable_now"] for c in season)
    return {"gw": gw, "plan": p, "weeks": wk, "calendar": calendar,
            "rebuild": rebuild(run, state, mv, worth) if now else None}


def line(chip, x, res):
    g, w, why = x["target"], res["weeks"][x["target"]], x["why"]
    reason = next((e["why"] for e in res["calendar"].get("expected", [])
                   if e["gw"] == g and e["kind"] == why.replace("maybe ", "")), "")
    names = ", ".join
    say = {"blank": f"{len(w['missing'])} of his fifteen have no match ({names(w['missing'])})",
           "maybe blank": f"blank likely but not confirmed ({reason}). "
                          f"Only worth it if {MISSING} or more of his fifteen miss out",
           "double": f"{len(w['double'])} clubs play twice ({names(w['double'])})",
           "maybe double": f"double likely but not confirmed ({reason})",
           "ordinary": "no double in sight, so the best ordinary gameweek",
           "before bench boost": "just before the Bench Boost, to build a bench for it",
           "nothing": "no blank or double in sight, so this is only a date to decide by"}[why]
    if chip == "bboost":
        say += f". His bench now would add {w['bench']:.1f}"
    if chip == "3xc":
        say += (f". Best captain by fixture: {w['captain'][0]} ({w['captain'][1]}), {w['captain_points']:.1f} extra"
                + ("" if w["captain_mine"] else ", not in his squad") + ("" if w["captain_twice"] else ", from one match"))
    return f"{cc.NAMES[chip]}: GW{g}, use by GW{x['use_by']}. {say[0].upper() + say[1:]}."


def small(res):
    """A line for each small double expected. Entries with the same reason are one double, date
    unsettled: when FPL shows it on one date the others go."""
    groups = {}
    doubles = [e for e in res["calendar"].get("expected", []) if e["kind"] == "double"]
    shown = {e["why"] for e in doubles if res["weeks"].get(e["gw"], {}).get("double")}
    for e in doubles:
        if e["why"] not in shown and res["weeks"].get(e["gw"], {}).get("maybe_small"):
            groups.setdefault(e["why"], []).append(e)
    return [f"Small double possible in {' or '.join('GW%d' % e['gw'] for e in es)}, not confirmed ({why}): "
            f"{max(e['clubs'] for e in es)} clubs at most, so no chip is aimed at it. If FPL confirms it and the best "
            f"captain plays twice, the Triple Captain may move there." for why, es in groups.items()]


def lines(res):
    """The plan in words, with anything due this gameweek first."""
    out = []
    due = [c for c, x in res["plan"].items() if x["target"] == res["gw"]]
    r = res["rebuild"]
    if due:
        out.append(f"DUE THIS GAMEWEEK: {cc.NAMES[due[0]]}. The team above does not assume it is played.")
    if r:
        out.append(f"A Wildcard now would bring {r['changed']} new starters and add {r['gain']:+.1f} points a gameweek over his "
                   f"free transfers. " + ("WORTH PLAYING EARLY." if r["early"] else
                                          "Wait: free transfers can make a change that size in a few gameweeks."
                                          if r["extra"] <= AHEAD else "Wait: too little for that many changes."))
    return out + [line(c, x, res) for c, x in res["plan"].items()] + small(res)
