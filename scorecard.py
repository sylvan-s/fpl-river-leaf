#!/usr/bin/env python3
"""Why did the last gameweeks go well or badly? (1 Jan 2027)

Runs after each gameweek and writes docs/scorecard.md (to read) and
docs/data/scorecard.json. Report only: nothing here feeds the picks.

The yardstick is a random sample of managers ranked near Sylvan just before the
window opened, so a high- or low-scoring week for everyone cancels out. For the
last gameweek and the last WINDOW it splits his gap to them into

    points type   goals, assists, clean sheets, bonus, hits ...
    luck          goals, assists and clean sheets against the chances (xG, xA,
                  xGC) behind them; what is left is selection
    players       who he had and they did not, and the reverse
    his changes   his eleven and captain against today's model on his fifteen

READ WITH CARE. The model replay uses only what was known before each deadline
but leaves out fixtures, ROLE_INTEL and news (see score_picks.py). One
gameweek is mostly noise, and so is a five-week gap smaller than the usual
spread between managers. Only averages of the sample are stored: no other
manager's ID or team is ever written, as this repo is public.

Run:  python3 scorecard.py            (does nothing if the gameweek is scored)
      python3 scorecard.py --force    (score it again)
"""
import concurrent.futures as cf
import datetime as dt
import json
import math
import os
import random
import statistics as st
import sys
import time

import backtest_player_pool as bt
import build_squad as bs
import optimise_squad as opt
import score_picks as sp

OUT = os.path.join(bs.HERE, "docs", "data", "scorecard.json")
PAGE = os.path.join(bs.HERE, "docs", "scorecard.md")
WINDOW = 5
OVERALL = 314                 # FPL's league of every manager
# One manager from each of many pages. Everyone on a page has the same total, so
# several from one page are near-copies: 70 pages x 8 put the five-week average
# anywhere from 306 to 325 when a pooled 337 managers gave 314 (1 Jan 2027).
PAGES = 600                   # of whom about 100 were near him
NEAR = (0.7, 1.35)            # "near": this range of his rank before the window
REACH = 3.5                   # sample everyone down to this multiple of his rank
MIN_SAMPLE = 30
GOAL = {1: 10, 2: 6, 3: 5, 4: 4}
CLEAN = {1: 4, 2: 4, 3: 1, 4: 0}
TYPES = {"goals_scored": "Goals", "assists": "Assists", "clean_sheets": "Clean sheets", "bonus": "Bonus",
         "minutes": "Minutes played", "defensive_contribution": "Defensive contributions",
         "goals_conceded": "Goals conceded", "saves": "Saves"}


def get(path):
    for wait in (1, 3, None):
        try:
            return bt.get(path)
        except Exception:
            if wait is None:
                return None
            time.sleep(wait)


def get_all(paths):
    with cf.ThreadPoolExecutor(8) as ex:
        return list(ex.map(get, paths))


def net(row):
    return row["points"] - row["event_transfers_cost"]


def multipliers(sheet):
    return {p["element"]: p["multiplier"] for p in sheet["picks"] if p["multiplier"]}


def by_type(mult, live):
    """Points by type for one gameweek. live: {pid: event/live element}."""
    out = {}
    for pid, k in mult.items():
        for match in (live.get(pid) or {}).get("explain", []):
            for s in match["stats"]:
                name = TYPES.get(s["identifier"], "Cards, own goals and penalties")
                out[name] = out.get(name, 0) + k * s["points"]
    return out


def luck(mult, live, pos):
    """Points from goals, assists and clean sheets beyond what the chances merited."""
    total = 0.0
    for pid, k in mult.items():
        el = live.get(pid)
        if not el:
            continue
        s, n = el["stats"], max(1, len(el.get("explain", [])))
        total += k * (GOAL[pos[pid]] * (s["goals_scored"] - float(s["expected_goals"]))
                      + 3 * (s["assists"] - float(s["expected_assists"])))
        if s["minutes"] / n >= 60:                     # fewer minutes earn no clean sheet
            total += k * CLEAN[pos[pid]] * (s["clean_sheets"] - n * math.exp(-float(s["expected_goals_conceded"]) / n))
    return total


def near(histories, rank, before, gws):
    """The sampled managers ranked near him before the window who played all of it."""
    keep = {}
    for entry, h in histories.items():
        rows = {r["event"]: r for r in (h or {}).get("current", [])}
        was = rows.get(before, {}).get("overall_rank")
        if was and NEAR[0] * rank <= was <= NEAR[1] * rank and all(g in rows for g in gws):
            keep[entry] = rows
    return keep


def sample(rank_then, rank_now, before, gws):
    """({entry: {gw: history row}}, {(entry, gw): picks}) for managers near him.

    Pages are drawn evenly over today's whole ranking, so those who have since
    risen and those who have since fallen are equally likely to be drawn."""
    rng = random.Random(gws[-1])
    last = max(PAGES, int(REACH * max(rank_then, rank_now) / 50))
    pages = get_all([f"leagues-classic/{OVERALL}/standings/?page_standings={p}"
                     for p in rng.sample(range(1, last + 1), PAGES)])
    ids = sorted({r["entry"] for p in pages if p
                  for r in rng.sample(p["standings"]["results"], min(1, len(p["standings"]["results"])))
                  if r["entry"] != sp.ENTRY})
    rows = near(dict(zip(ids, get_all([f"entry/{i}/history/" for i in ids]))), rank_then, before, gws)
    jobs = [(i, g) for i in rows for g in gws]
    sheets = {j: s for j, s in zip(jobs, get_all([f"entry/{i}/event/{g}/picks/" for i, g in jobs])) if s}
    full = {i for i in rows if all((i, g) in sheets for g in gws)}
    return {i: rows[i] for i in full}, {j: s for j, s in sheets.items() if j[0] in full}


def compare(gws, his_rows, his_sheets, rows, sheets, live, pos):
    """His gap to the sample over gws, split by points type, luck and player."""
    n = len(rows)
    totals = [sum(net(r[g]) for g in gws) for r in rows.values()]
    mine = sum(net(his_rows[g]) for g in gws)
    types, players, lucky = {}, {}, 0.0
    for g in gws:
        for sheet, w in [(his_sheets[g], 1.0)] + [(sheets[i, g], -1.0 / n) for i in rows]:
            mult = multipliers(sheet)
            for name, v in by_type(mult, live[g]).items():
                types[name] = types.get(name, 0) + w * v
            lucky += w * luck(mult, live[g], pos)
            for pid, k in mult.items():
                v = live[g].get(pid, {}).get("stats", {}).get("total_points", 0)
                players[pid] = players.get(pid, 0) + w * k * v
        types["Transfer hits"] = (types.get("Transfer hits", 0) - his_rows[g]["event_transfers_cost"]
                                  + st.mean(r[g]["event_transfers_cost"] for r in rows.values()))
    average = st.mean(totals)
    return {"points": mine, "others": round(average, 1), "spread": round(st.stdev(totals), 1),
            "error": round(st.stdev(totals) / math.sqrt(n), 1),
            "gap": round(mine - average, 1), "luck": round(lucky, 1),
            "selection": round(mine - average - lucky, 1),
            "beat_pct": round(100 * sum(t < mine for t in totals) / n),
            "types": {k: round(v, 1) for k, v in sorted(types.items(), key=lambda x: x[1])},
            "players": players}


def changes(gw, sheet, data):
    """His eleven and captain against the model's from the same fifteen, or None
    when the week cannot be replayed (no price log, or Bench Boost: all play)."""
    boot, fixtures, live, days = data
    state = bt.as_of(gw, boot, fixtures, live, days)
    if state is None or sheet.get("active_chip") == "bboost":
        return None
    his = sp.his_lineup(sheet, boot)
    owned = {p for p, _ in his[0] + his[1]}
    rows = sp.squad_pool(bt.replay(state, True, doubt=True), owned, state)
    res = rows and sp.solve(rows, owned, 0.0, 0)
    if not res:
        return None
    model = sp.lineup(*res[:2])
    web = {r["pid"]: r["web"] for r in rows}
    pts = lambda p: (live[gw].get(p) or {}).get("total_points") or 0
    a, b = {p for p, _ in his[0]}, {p for p, _ in model[0]}
    show = lambda ids: [[web[p], pts(p)] for p in sorted(ids, key=lambda p: -pts(p))]
    return {"points": sp.gw_points(*his, gw, live) - sp.gw_points(*model, gw, live),
            "benched": show(b - a), "started": show(a - b),
            "captain": [web[his[2][0]], pts(his[2][0])], "model_captain": [web[model[2][0]], pts(model[2][0])]}


def top(players, web, n=4):
    """[[name, points against the sample]], the best n and the worst n."""
    order = sorted(players.items(), key=lambda x: x[1])
    line = lambda items: [[web[p], round(v, 1)] for p, v in items]
    return line([x for x in order[::-1][:n] if x[1] >= 1]), line([x for x in order[:n] if x[1] <= -1])


def verdict(c):
    """One plain sentence, no stronger than the numbers allow."""
    size = f"{abs(c['gap']):.0f} points {'ahead of' if c['gap'] > 0 else 'behind'} similar managers"
    if abs(c["gap"]) <= max(0.5, 2 * c["error"]):
        return f"level with similar managers ({c['gap']:+.0f}, give or take {2 * c['error']:.0f})."
    if abs(c["gap"]) <= c["spread"]:
        return f"{size}: inside the usual spread of {c['spread']:.0f}, so not evidence of good or bad decisions."
    main = "luck" if abs(c["luck"]) > abs(c["selection"]) and c["luck"] * c["gap"] > 0 else "selection"
    return f"{size}: more than the usual spread of {c['spread']:.0f}, and mostly {main}."


def text(res):
    """The page to read."""
    w, r, sg = res["week"], res["window"], lambda v: f"{v:+.0f}" if abs(v) >= 0.5 else "0"
    names = lambda items: ", ".join(f"{n} {sg(v)}" for n, v in items) or "nobody"
    lines = [f"# Scorecard: GW{res['gw']}", "",
             f"Written automatically on {res['written']}. It changes no picks.", "",
             f"**Overall rank:** {res['rank']:,} (was {res['rank_before']:,} before GW{res['from_gw']}).", "",
             f"**GW{res['gw']}:** {verdict(w)}", "",
             f"**GW{res['from_gw']}-{res['gw']}:** {verdict(r)}", "",
             f"| | GW{res['gw']} | GW{res['from_gw']}-{res['gw']} |", "|---|---|---|",
             f"| You | {w['points']} | {r['points']} |",
             f"| Similar managers | {w['others']:.0f} | {r['others']:.0f} |",
             f"| Gap (give or take) | {sg(w['gap'])} ({2 * w['error']:.0f}) | {sg(r['gap'])} ({2 * r['error']:.0f}) |",
             f"| of which luck | {sg(w['luck'])} | {sg(r['luck'])} |",
             f"| of which selection and the rest | {sg(w['selection'])} | {sg(r['selection'])} |",
             f"| Share of them you beat | {w['beat_pct']}% | {r['beat_pct']}% |", "",
             "## Where the gap came from", "", f"| Points from | GW{res['gw']} | GW{res['from_gw']}-{res['gw']} |", "|---|---|---|"]
    lines += [f"| {k} | {sg(w['types'].get(k, 0))} | {sg(v)} |" for k, v in r["types"].items()]
    lines += ["", "## Players, against similar managers", "",
              f"- **Helped, GW{res['gw']}:** {names(w['helped'])}", f"- **Hurt, GW{res['gw']}:** {names(w['hurt'])}",
              f"- **Helped, GW{res['from_gw']}-{res['gw']}:** {names(r['helped'])}",
              f"- **Hurt, GW{res['from_gw']}-{res['gw']}:** {names(r['hurt'])}"]
    if w["short"]:
        lines.append(f"- **Started for you but played under 60 minutes, GW{res['gw']}:** "
                     + ", ".join(f"{n} ({m})" for n, m in w["short"]))
    lines += ["", "## Your line-up against the model's", "",
              "The model's picks use your fifteen and only what was known before the deadline, without fixtures or news.", "",
              "| GW | Your changes | You started | Instead of | Captain |", "|---|---|---|---|---|"]
    cell = lambda items: ", ".join(f"{n} {p}" for n, p in items) or "-"
    done = []
    for g, c in res["changes"]:
        if c is None:
            lines.append(f"| {g} | not scored | | | |")
            continue
        done.append(c["points"])
        cap = cell([c["captain"]])
        if c["captain"][0] != c["model_captain"][0]:
            cap += f" (model: {cell([c['model_captain']])})"
        lines.append(f"| {g} | {sg(c['points'])} | {cell(c['started'])} | {cell(c['benched'])} | {cap} |")
    if done:
        lines += ["", f"Total: {sg(sum(done))} points over {len(done)} gameweeks."]
    if res["chips"]:
        lines += ["", "Chips you played: " + ", ".join(f"{n} in GW{g}" for g, n in res["chips"]) + "."]
    lines += ["", "## How to read this", "",
              f"- **Similar managers:** {res['sample']} picked at random from those ranked near you before GW{res['from_gw']}. Chips are included on both sides.",
              "- **Give or take:** another random sample would put the gap this close, 19 times in 20. Treat any line smaller than that as nil.",
              "- **Luck:** goals, assists and clean sheets beyond what the chances were worth. Bonus and captaincy swings are not separated out.",
              "- **One gameweek is mostly noise.** Look for the same cause over several scorecards before changing anything.", "",
              "## Past gameweeks", "", "| GW | You | Similar managers | Gap | Luck | Your changes |", "|---|---|---|---|---|---|"]
    for g, h in sorted(res["history"].items(), key=lambda x: -int(x[0])):
        ch = "-" if h["changes"] is None else sg(h["changes"])
        lines.append(f"| {g} | {h['points']} | {h['others']:.0f} | {sg(h['gap'])} | {sg(h['luck'])} | {ch} |")
    return "\n".join(lines) + "\n"


def score(gw, data, history):
    """The result for the window ending at gw, or a reason it cannot be scored."""
    boot = data[0]
    gws = list(range(gw - WINDOW + 1, gw + 1))
    mine = get(f"entry/{sp.ENTRY}/history/")
    sheets = dict(zip(gws, get_all([f"entry/{sp.ENTRY}/event/{g}/picks/" for g in gws])))
    raw = dict(zip(gws, get_all([f"event/{g}/live/" for g in gws])))
    if not mine or not all(sheets.values()) or not all(raw.values()):
        return "FPL did not return every page"
    rows = {r["event"]: r for r in mine["current"]}
    before = gws[0] - 1
    if before not in rows:
        return f"no rank before GW{gws[0]}"
    others, picks = sample(rows[before]["overall_rank"], rows[gw]["overall_rank"], before, gws)
    if len(others) < MIN_SAMPLE:
        return f"only {len(others)} similar managers found, {MIN_SAMPLE} needed"
    live = {g: {e["id"]: e for e in raw[g]["elements"]} for g in gws}
    pos = {e["id"]: e["element_type"] for e in boot["elements"]}
    web = {e["id"]: e["web_name"] for e in boot["elements"]}
    views = {g: compare([g], rows, sheets, others, picks, live, pos) for g in gws}
    window = compare(gws, rows, sheets, others, picks, live, pos)
    week = views[gw]
    for c in (week, window):
        c["helped"], c["hurt"] = top(c["players"], web)
    week["short"] = [[web[p], live[gw][p]["stats"]["minutes"]] for p in multipliers(sheets[gw])
                     if p in live[gw] and live[gw][p]["stats"]["minutes"] < 60]
    moves = [[g, changes(g, sheets[g], data)] for g in gws]
    past = dict(history)
    for g, c in moves:
        # a week keeps the score it was given at the time; only gaps are filled in
        if g == gw or str(g) not in past:
            past[str(g)] = dict({k: views[g][k] for k in ("points", "others", "gap", "luck")}, changes=c and c["points"])
    for c in (week, window):
        c.pop("players")
    return {"gw": gw, "from_gw": gws[0], "written": dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y"),
            "rank": rows[gw]["overall_rank"], "rank_before": rows[before]["overall_rank"], "sample": len(others),
            "week": week, "window": window, "changes": moves,
            "chips": [[c["event"], c["name"]] for c in mine["chips"] if c["event"] in gws], "history": past}


def finished(boot):
    """The last gameweek whose points, bonus included, FPL has made final."""
    return max((e["id"] for e in boot["events"] if e["finished"] and e["data_checked"]), default=0)


def main():
    old = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    boot = get("bootstrap-static/")
    if not boot:
        sys.exit("FPL is not answering; the last scorecard stands")
    gw = finished(boot)
    if gw <= WINDOW:
        print(f"GW{gw}: needs more than {WINDOW} finished gameweeks")
        return
    if old.get("gw") == gw and "--force" not in sys.argv:
        print(f"GW{gw} is already scored")
        return
    data = bt.fetch() + (bt.daily_log(),)
    # opt.bs, not bs: optimise_squad's own copy of build_squad is the one its solver reads
    opt.bs.GATE_XI = opt.START_WEIGHTED_XI_FLOOR
    res = score(gw, data, old.get("history", {}))
    if isinstance(res, str):
        sys.exit(f"GW{gw} not scored: {res}; the last scorecard stands")
    page = text(res)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(PAGE, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(page)


if __name__ == "__main__":
    main()
