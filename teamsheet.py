#!/usr/bin/env python3
"""The week's recommendation in one answer, complete without anyone reading Trello. (1 Jan 2027)

    DO THIS          hold or transfer, the eleven, the bench, captain and vice, the chip line
    CHANGED BY NEWS  how that differs from the same model with no team news, and why
    NOT COUNTED      risks and openings the numbers do not include; they change nothing above

News in the numbers: FPL's flags, automatic news rows, ticked rows and ROLE_INTEL.md.
The comparison run has none of them. Players who left their club stay out of both.

News outside the numbers, shown as notes:
  * undecided Trello rows for this gameweek, each tried one at a time as if it were true
  * cards naming one of his players
  * starters that a predicted line-up site leaves out (lineup_log.py)
  * what a sample of well-ranked managers owned last gameweek (manager_panel.py)
A tick on Trello still works, as optional steering. An undecided card never holds this up.

Transfers are judged by the weekly objective (the next four gameweeks); the eleven,
captain and bench by the coming gameweek alone. Each move must add MOVE_WORTH a
gameweek, about the model's error. Hits are never suggested. Nothing is written.

Run:  python3 teamsheet.py [--free-transfers N] [--json PATH] [--table-stdin]
"""
import contextlib
import io
import json
import os
import re
import subprocess
import sys
import unicodedata

import chip_check as cc
import chip_plan
import fixture_adjust as fa
import lineup_log
import optimise_squad as opt

bs = opt.bs
MOVE_WORTH = 0.5
MAX_MOVES = 3
MAX_TRIES = 15                      # undecided rows tried in one run
SHOW_DROP = 0.3                     # a smaller loss for one of his players is not worth a line
WINDOW_SPEC = bs._window_spec       # load_one_week() replaces it
NOTE_LISTS = ("quarantined decisions", "wait for more evidence")
MOST, FEW, SHOW_MANAGERS = 50, 10, 5  # % of good managers worth a note, and notes per kind
PANEL = os.path.join(bs.HERE, "docs", "data", "manager_panel.json")
SITE = {"ffs": "Fantasy Football Scout", "rotowire": "RotoWire"}


def key(r):
    return r["name"], r["team"]


# ---- the two views of the pool -------------------------------------------------

def without_news(pool):
    """In place: undo what FPL's flags did. Only for a pool loaded with intel=False."""
    for r in pool:
        if r["status"] in ("i", "d", "s"):
            r["stp"] = r.get("stp_pre_susp", r.get("stp_pre_doubt", r["stp"]))
            r["ok"] = r["name"] not in bs.UNAVAILABLE
    return pool


def load(gw, fixtures, intel=True):
    """(pool scored for the next four gameweeks, pool scored for `gw` alone)"""
    week = cc.load_one_week(gw) if intel else None
    if not intel:
        bs._window_spec = lambda: (gw, 1, (1.0,))
        week = without_news(bs.load(intel=False, estimator=opt.ESTIMATOR_DEFAULT))
    cc.price(week, fixtures)
    bs._window_spec = WINDOW_SPEC
    run = bs.load(intel=intel, estimator=opt.ESTIMATOR_DEFAULT)
    if not intel:
        without_news(run)
    fa.adjust(run)
    for r in run:
        r["score"] = r["stp"] * r["xp_adj"]
    return run, week


# ---- the recommendation --------------------------------------------------------

best_eleven = cc.best_eleven


def sheet(week, squad):
    """Line-up, captain and vice for a set of (name, team)."""
    rows = [r for r in week if key(r) in squad]
    xi, bench = best_eleven(rows)
    top = sorted(xi, key=lambda r: -(r["score"] if r["ok"] else 0))
    return {"xi": [key(r) for r in xi], "bench": [key(r) for r in bench],
            "captain": key(top[0]), "vice": key(top[1]),
            "points": round(sum(r["score"] for r in xi if r["ok"]) + top[0]["score"] * top[0]["ok"], 2)}


def moves(run, state, free):
    """The transfers worth making: most gain after charging MOVE_WORTH for each."""
    owned = {p["name"] for p in state.players}
    bought = {p["name"]: p.get("bought_for") for p in state.players}

    def solve(n, cap):
        r = opt.optimise_transfers(run, owned, state.bank, n, max_att_per_club=cap,
                                   free_transfers=max(n, 1), bought_for=bought, captain=True)
        return None if r is None else r[0] + r[1], None if r is None else opt.xi_xp(r[0], captain=True)

    hold, base = solve(0, None)
    if hold is None:
        raise ValueError("no legal eleven from the current squad")
    have = {key(r) for r in hold}
    tried = [{"out": [], "in": [], "gain": 0.0, "squad": have, "bank": state.bank}]
    for n in range(1, min(free, MAX_MOVES) + 1):
        squad, points = solve(n, opt.MAX_ATT_PER_CLUB_DEFAULT)
        if squad is None:
            continue
        new = {key(r) for r in squad}
        sold, came = [r for r in hold if key(r) not in new], [r for r in squad if key(r) not in have]
        bank = state.bank + sum(opt._sell_price(bought.get(r["name"]) or r["price"], r["price"]) for r in sold)
        tried.append({"out": sorted(map(key, sold)), "in": sorted(map(key, came)), "squad": new,
                      "gain": round(points - base, 2), "bank": round(bank - sum(r["price"] for r in came), 1),
                      "check": opt._short_absence(sold)})
    best = max(tried, key=lambda m: m["gain"] - MOVE_WORTH * len(m["in"]))
    return {**best, "options": [{k: m[k] for k in ("out", "in", "gain", "bank")} for m in tried[1:]]}


def recommend(views, state, free):
    run, week = views
    mv = moves(run, state, free)
    return {"moves": mv, **sheet(week, mv["squad"])}


# ---- what the news did ---------------------------------------------------------

def reason(r):
    """Why the news moved this player, in words, or None."""
    if r is None:
        return None
    if r.get("news"):
        return f"reported {r['news']['kind']} ({r['news']['source']})"
    for e in r.get("intel_applied", []):
        return "your ticked Trello row" if e.get("source") == "quarantine" else "a row in ROLE_INTEL.md"
    if r["status"] == "i":
        return "injured (FPL flag)"
    if r["status"] == "s":
        return "suspended (FPL flag)"
    if r["status"] == "d":
        return f"doubtful, {r['chance']}% (FPL flag)" if r.get("chance") is not None else "doubtful (FPL flag)"
    return None


def differences(a, b):
    """What changes going from recommendation `a` to `b`: [(what, player)]"""
    out = []
    for what, x, y in (("buy", a["moves"]["in"], b["moves"]["in"]), ("sell", a["moves"]["out"], b["moves"]["out"])):
        out += [(f"no longer {what}", p) for p in x if p not in y] + [(what, p) for p in y if p not in x]
    squad = lambda s: set(s["xi"]) | set(s["bench"])
    out += [("benched", p) for p in a["xi"] if p not in b["xi"] and p in squad(b)]
    out += [("starts", p) for p in b["xi"] if p not in a["xi"] and p in squad(a)]
    if a["captain"] != b["captain"]:
        out.append(("captain", b["captain"]))
    return out


SAY = {"buy": "{} is bought", "no longer buy": "{} is not bought", "sell": "{} is sold",
       "no longer sell": "{} is kept", "benched": "{} is benched", "starts": "{} starts",
       "captain": "{} is captain"}


def say(what, p):
    return SAY[what].format(f"{p[0]} ({p[1]})")


def involved(now):
    """His fifteen after the moves, plus anyone sold."""
    return set(now["xi"]) | set(now["bench"]) | set(now["moves"]["out"])


def news_lines(before, now, week, week_before):
    """What the news changed: the picks, what the moves are worth, and the start rates
    of the players involved. Empty when it touched none of them."""
    rows, old = {key(r): r for r in week}, {key(r): r for r in week_before}
    diff = differences(before, now)
    own = [f"{say(w, p)}: {reason(rows.get(p))}" for w, p in diff if reason(rows.get(p))]
    knock = [say(w, p) for w, p in diff if not reason(rows.get(p))]
    if knock:
        own.append(("As a result: " if own else "Through other clubs' news: ") + "; ".join(knock))
    a, b = before["moves"], now["moves"]
    if b["in"] and (a["in"], a["out"]) == (b["in"], b["out"]) and abs(a["gain"] - b["gain"]) >= 0.1:
        own.append(f"Same transfers either way, but worth {a['gain']:+.2f} without the news, not {b['gain']:+.2f}")
    for p in sorted(involved(now)):
        was, r = old.get(p), rows.get(p)
        if was and reason(r) and (abs(was["stp"] - r["stp"]) >= 0.01 or not r["ok"]):
            own.append(f"{p[0]} ({p[1]}): {reason(r)}, start rate this gameweek {was['stp']:.0%} -> "
                       + (f"{r['stp']:.0%}" if r["ok"] else "0%"))
    return own


# ---- what the numbers leave out ------------------------------------------------

def undecided(board, tq, ia, gw):
    """Unticked rows that would apply this gameweek: [entry]"""
    out = []
    for lst in board["lists"]:
        if lst["name"].strip().lower() not in tq.LIST_NAMES:
            continue
        for card in lst["cards"]:
            for cl in card["checklists"]:
                if not cl["name"].strip().lower().startswith(tq.APPROVAL_PREFIXES):
                    continue
                if any(i["complete"] and tq._DECLINE_ITEM.match(i["name"]) for i in cl["items"]):
                    continue                                    # he already said no
                for item in cl["items"]:
                    if item["complete"] or tq._NOTE_ITEM.match(item["name"]) or tq._DECLINE_ITEM.match(item["name"]):
                        continue
                    e, _ = tq.parse_item(item["name"], ia.MULT_FIELDS, ia.SET_FIELDS)
                    if e and ia._in_window(e, gw):
                        e.update(card_name=card["name"], card_url=card["url"], raw=item["name"], source="quarantine",
                                 confidence="quarantine", date="", why="", line=None, player=e["item_player"])
                        out.append(e)
    return out


def counted(e, r):
    """True when the model already holds this news another way: FPL's flag or automatic news."""
    return e["field"] == "stp" and bool(r.get("news") or r["status"] in ("i", "s", "d") or not r["ok"])


def effect(e):
    if e["action"] == "remove":
        return "without the current row"
    return f"start rate {e['value']:.0%}" if e["op"] == "set" else f"{e['field']} x{e['value']:g}"


def try_rows(rows, now, week, rerun):
    """(notes, tally) from trying each undecided row alone. rerun(entry) -> (recommendation, week)"""
    by = {key(r): r for r in week}
    mine, tries = involved(now), 0
    notes, tally = [], {"counted": [], "no_effect": [], "not_tried": [], "unmatched": []}
    for e in rows:
        p = (e["player"], e["team"])
        if not e.get("resolved") or p not in by:
            tally["unmatched"].append(p)
        elif counted(e, by[p]):
            tally["counted"].append(p)
        elif tries >= MAX_TRIES:
            tally["not_tried"].append(p)
        else:
            tries += 1
            then, week2 = rerun(e)
            diff = differences(now, then)
            drop = by[p]["score"] - next(r["score"] for r in week2 if key(r) == p)
            if diff:
                notes.append(f"{p[0]} ({p[1]}), {effect(e)} if true: " + "; ".join(say(w, q) for w, q in diff)
                             + f". {e['card_url']}")
            elif p in mine and abs(drop) >= SHOW_DROP:
                notes.append(f"{p[0]} ({p[1]}), {effect(e)} if true: he is worth {abs(drop):.1f} points "
                             f"{'less' if drop > 0 else 'more'} this gameweek, same team. {e['card_url']}")
            else:
                tally["no_effect"].append(p)
    return notes, tally


def words(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s.casefold()) if not unicodedata.combining(c))
    return set(re.findall(r"[a-z0-9]+", s.replace("ø", "o")))


# Parts of a card title that are about the board, not about football.
_BOARD_TALK = re.compile(r"\bnot owned\b|\bunnamed\b|\bowned [A-Z ]*\d+|owned bench|row (lapsed|undecided)|"
                         r"Decline branch|do not tick|^no flags?$")


def card_notes(board, squad, gw):
    """Cards about this gameweek that name one of his players, from their titles."""
    out = []
    for lst in board["lists"]:
        if lst["name"].strip().lower() not in NOTE_LISTS:
            continue
        for card in lst["cards"]:
            if f"gw{gw}" not in words(card["name"]):
                continue
            head, _, rest = card["name"].partition(" — ")
            text = "; ".join(s for s in re.split(r"; ", rest or head) if not _BOARD_TALK.search(s))
            title = words(f"{head} {text}")
            who = [p for p in sorted(squad) if p[1].lower() in title
                   and {w for w in words(p[0]) if len(w) > 1} <= title]
            if who and text:
                out.append({"players": who, "text": text, "url": card["url"]})
    return out


def lineup_notes(reads, now, week):
    """His starters that a predicted line-up site leaves out, and who would replace each."""
    by, out = {key(r): r for r in week}, []
    for p in now["xi"]:
        r = by[p]
        said = {s: str(r["pid"]) in {str(i) for i in x["clubs"][r["team"]]}
                for s, x in reads.items() if r["team"] in x["clubs"]}
        if not said or all(said.values()):
            continue
        rest = [by[q] for q in now["xi"] + now["bench"] if q != p]
        sub = [key(q) for q in best_eleven(rest)[0] if key(q) not in now["xi"]]
        names = lambda v: " and ".join(SITE.get(s, s) for s in said if said[s] is v)
        out.append(f"{p[0]} ({p[1]}): left out of the line-up predicted by {names(False)}"
                   + (f", named by {names(True)}" if names(True) else "")
                   + f". The model gives him {r['stp']:.0%}."
                   + (f" If he is out, {sub[0][0]} ({sub[0][1]}) comes in." if sub else ""))
    return out


def read_panel(path=None):
    """manager_panel.json, or {} when missing or unreadable: notes never stop a teamsheet."""
    try:
        with open(path or PANEL, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def manager_notes(panel, gw, now, week):
    """Where good managers differ from him, for this gameweek only, or None without a sample."""
    got = panel.get("weeks", {}).get(str(gw))
    if not got:
        return None
    share = lambda r: got["owned"].get(str(r["pid"]), 0)
    by = {key(r): r for r in week}
    pct = lambda ps: ", ".join(f"{p[0]} {share(by[p]):.0f}%" for p in ps)
    lines, mv, pool = [], now["moves"], {str(r["pid"]): r for r in week}
    if mv["in"]:
        lines.append(f"The transfers above: in {pct(mv['in'])}; out {pct(mv['out'])}")
    squad = set(now["xi"]) | set(now["bench"])
    most = sorted(((v, p) for p, v in got["owned"].items() if v >= MOST), reverse=True)
    missing = [(v, p) for v, p in most if p not in pool or key(pool[p]) not in squad]
    for v, p in missing[:SHOW_MANAGERS]:
        r = pool.get(p)
        name, team = key(r) if r else got["names"][p]
        line = f"{v:.0f}% own {name} ({team}), you do not. "
        if r is None:
            line += "The model has too little data to rate him."
        elif not r["ok"]:
            line += "The model counts him as out."
        else:
            low = min((by[q] for q in now["xi"] if by[q]["pos"] == r["pos"]), key=lambda x: x["score"])
            line += f"The model gives him {r['score']:.1f} this gameweek; your lowest {r['pos']} starter is {low['name']}, {low['score']:.1f}."
        lines.append(line)
    if len(missing) > SHOW_MANAGERS:
        lines.append(f"{len(missing) - SHOW_MANAGERS} more that most of them own and you do not.")
    rare = sorted((p for p in now["xi"] if share(by[p]) < FEW), key=lambda p: share(by[p]))
    if rare:
        lines.append(f"Starting for you, but few of them own: {pct(rare)}")
    return {"managers": got["managers"], "top": panel["top"], "verdict": panel["verdict"], "lines": lines}


# ---- output --------------------------------------------------------------------

def text(res, week):
    by, now, mv = {key(r): r for r in week}, res["now"], res["now"]["moves"]
    who = lambda p: f"{p[0]} ({p[1]}) {by[p]['score'] if by[p]['ok'] else 0:.1f}"
    names = lambda ps: ", ".join(f"{p[0]} ({p[1]})" for p in ps)
    out = [f"TEAMSHEET, GW{res['gw']}. Deadline {res['deadline']} UTC. "
           f"{res['free_transfers']} free transfer(s), £{res['bank']:.1f}m in the bank.", "", "DO THIS"]
    if mv["in"]:
        out.append(f"  Transfer: {names(mv['out'])} -> {names(mv['in'])}. {mv['gain']:+.2f} points a gameweek over "
                   f"the next four, £{mv['bank']:.1f}m left.")
    else:
        out.append(f"  Transfer: hold. No move adds {MOVE_WORTH} points a gameweek for each transfer used.")
    if mv["in"] and mv.get("check"):
        out.append(f"    Check: {mv['check']}")
    for o in mv["options"]:
        if o["in"] and o["in"] != mv["in"]:
            out.append(f"    also priced: {names(o['out'])} -> {names(o['in'])}, {o['gain']:+.2f}")
    if res["free_transfers"] >= 5 and not mv["in"]:
        out.append("    He holds five, the most FPL allows, so this week's extra one is lost.")
    out.append(f"  Chip: {res['chip']}")
    out.append(f"  Captain {who(now['captain'])}, vice {who(now['vice'])}")
    for pos in cc.POS:
        out.append(f"  {pos}  " + ", ".join(who(p) for p in now["xi"] if by[p]["pos"] == pos))
    out.append("  Bench " + ", ".join(who(p) for p in now["bench"]))
    out.append(f"  Expected {now['points']:.1f} points this gameweek, captain doubled.")
    out += ["", "CHANGED BY TEAM NEWS (already in the team above; compared with the same model without news)"]
    out += [f"  - {x}" for x in res["changed"]] or ["  - Nothing. The pick is the same with and without the news."]
    out += ["", "NOT COUNTED ABOVE (for your judgement; none of it changes the team)"]
    out += [f"  - {x}" for x in res["what_if"] + res["lineups"]]
    out += [f"  - {names(c['players'])}: {c['text']} {c['url']}" for c in res["cards"]]
    if not (res["what_if"] or res["lineups"] or res["cards"]):
        out.append("  - Nothing outstanding about his players.")
    if not res["sites_read"]:
        out.append("  - No predicted line-ups stored for this gameweek yet.")
    t = res["tally"]
    if t["counted"]:
        out.append(f"  Undecided on Trello but already in the numbers through FPL's flag: {names(t['counted'])}.")
    if t["no_effect"]:
        out.append(f"  Undecided, tried, and no effect on the team: {names(t['no_effect'])}.")
    if t["unmatched"]:
        out.append(f"  Undecided and not tried, name not matched to a player: {names(t['unmatched'])}.")
    if t["not_tried"]:
        out.append(f"  Undecided and NOT tried (limit {MAX_TRIES}): {names(t['not_tried'])}.")
    if res.get("chip_plan"):
        out += ["", "CHIP PLAN (one chip a gameweek; \"use by\" is when to stop waiting)"]
        out += [f"  - {x}" for x in res["chip_plan"]]
    m = res.get("managers")
    out += ["", "WHAT GOOD MANAGERS DO (changes nothing above)"]
    if m:
        out.append(f"  {m['managers']} drawn at random from the top {m['top']:,}. Squads as of last gameweek: this "
                   "week's transfers are not public yet.")
        out += [f"  - {x}" for x in m["lines"]] or ["  - No big difference from your team."]
        out.append(f"  Worth as a guide: {m['verdict']}.")
    else:
        out.append("  - No sample stored for this gameweek yet.")
    out += ["", "Nothing here waits on Trello. Ticking a row there changes the next run."]
    return "\n".join(out + [f"WARNING: {w}" for w in res["warnings"]])


def chip_line(chips, pool, state, free, gw):
    fh = next((c for c in chips if c["chip"] == "freehit" and c["usable_now"]), None)
    if not fh:
        return "no Free Hit to consider. Left now: " + (", ".join(
            c["label"] for c in chips if c["usable_now"]) or "none")
    f = cc.compare(pool, state, free)
    return (f"Free Hit {f['free_hit']['points']:.1f} against {f['hold']['points']:.1f} holding and "
            f"{f['transfers']['points']:.1f} with {free} transfer(s), this gameweek only. {cc.advice(fh, f, gw)} "
            f"{cc.TRACK} Squad: chip_check.")


def plan_lines(chips, plain, run, now, state, gw):
    """The chip plan, or why there is none: it never stops a teamsheet."""
    try:
        with open(chip_plan.CALENDAR, encoding="utf-8") as fh:
            calendar = json.load(fh)
        fx = chip_plan.factors()
        squad = set(now["xi"]) | set(now["bench"])
        res = chip_plan.build(chips, plain, run, squad, state, now["moves"], MOVE_WORTH, gw, fx, calendar)
        return chip_plan.lines(res) + [f"Likely blanks and doubles last checked {calendar['checked']}."]
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
        return [f"No plan this time ({type(e).__name__})."]


def squad_warning(picks, boot, state):
    """A warning when the last public picks are not the squad on file."""
    club = {t["id"]: t["short_name"] for t in boot["teams"]}
    el = {e["id"]: (e["web_name"], club[e["team"]]) for e in boot["elements"]}
    there, here = {el[p["element"]] for p in picks["picks"]}, {(p["name"], p["team"]) for p in state.players}
    if there == here:
        return []
    say_ = lambda s: ", ".join(sorted(n for n, _ in s)) or "nobody"
    return [f"squad on file differs from FPL's last picks (only on file: {say_(here - there)}; "
            f"only on FPL: {say_(there - here)}). This advice may be for an out-of-date squad."]


def main():
    import backtest_player_pool as bt
    boot, history = bt.get("bootstrap-static/"), bt.get(f"entry/{cc.ENTRY}/history/")
    nxt = next((e for e in boot["events"] if e["is_next"]), None)
    if not nxt:
        sys.exit("No gameweek left to plan for.")
    gw, state, ia = nxt["id"], opt._STATE, bs.ia
    if fa.window_gws()[0] != gw:
        sys.exit(f"NO TEAMSHEET: the fixture window is not for GW{gw}. Run refresh_fixture_window.")
    free = (int(sys.argv[sys.argv.index("--free-transfers") + 1]) if "--free-transfers" in sys.argv
            else cc.free_transfers(history))
    try:
        fixtures = cc.one_week(cc.table_for(gw), gw)
    except (ValueError, subprocess.SubprocessError) as e:
        sys.exit(f"NO TEAMSHEET: {e}")
    tq = opt._load_tq()
    try:
        board = tq.fetch_board()
    except tq.QuarantineUnavailable as e:
        sys.exit(f"QUARANTINE UNAVAILABLE: {e}")
    import auto_news
    ticked, warned = tq.parse_board(board, ia.MULT_FIELDS, ia.SET_FIELDS)
    for w in warned:
        print(f"  {w}", file=sys.stderr)
    install = lambda extra=(): ia.set_overlay([dict(e) for e in [*ticked, *extra]], resolver=tq.resolve)
    install()
    auto_news.install(ia, board)

    def quiet(fn, *a, **k):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return fn(*a, **k)

    views = load(gw, fixtures)                          # this one's warnings are kept
    week = views[1]
    now = recommend(views, state, free)
    plain = quiet(load, gw, fixtures, intel=False)
    before = recommend(plain, state, free)

    rows = undecided(board, tq, ia, gw)
    quiet(tq.resolve, rows, week)
    held = {(e["player"], e["team"], e["field"]) for e in ia.overlay_entries() if e.get("resolved")}
    rows = [e for e in rows if not e.get("duplicate") and (e["player"], e["team"], e["field"]) not in held]

    def rerun(e):
        install([e])
        try:
            v = quiet(load, gw, fixtures)
        finally:
            install()
        return recommend(v, state, free), v[1]

    what_if, tally = try_rows(rows, now, week, rerun)
    reads = lineup_log.final_reads(lineup_log.read_log(), gw)
    chips = cc.chips_left(boot["chips"], history["chips"], gw, {e["id"]: e["deadline_time"] for e in boot["events"]})
    chip_of = {c["event"]: c["name"] for c in history["chips"]}
    last = gw - 2 if chip_of.get(gw - 1) == "freehit" else gw - 1
    res = {"gw": gw, "deadline": nxt["deadline_time"][:16].replace("T", " "), "free_transfers": free,
           "bank": state.bank, "now": now, "before": before, "changed": news_lines(before, now, week, plain[1]),
           "what_if": what_if, "tally": tally, "lineups": lineup_notes(reads, now, week),
           "sites_read": sorted(reads), "cards": card_notes(board, involved(now), gw),
           "managers": manager_notes(read_panel(), gw, now, week),
           "chip": chip_line(chips, week, state, free, gw),
           "chip_plan": plan_lines(chips, plain[0], views[0], now, state, gw),
           "warnings": squad_warning(bt.get(f"entry/{cc.ENTRY}/event/{last}/picks/"), boot, state)}
    print(text(res, week))
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False, default=sorted)


if __name__ == "__main__":
    try:
        main()
    except ValueError as e:
        sys.exit(f"NO TEAMSHEET: {e}")
