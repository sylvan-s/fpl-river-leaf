#!/usr/bin/env python3
"""What do well-ranked managers own, and does it tell us anything? (1 Jan 2027)

Before each deadline this draws SAMPLE managers at random from the top TOP of the
overall ranking and stores how many own each player (docs/data/manager_panel.json).
teamsheet.py shows the differences from Sylvan's squad as notes. Nothing here
changes a pick.

Managers are always chosen BEFORE the gameweek they are judged on. Choosing today's
best and looking back would only show that the best did well.

FPL shows a squad once its deadline has passed, so these are last gameweek's squads.
One who played a Free Hit is read from the gameweek before, as that squad is gone.

Afterwards each gameweek is scored: among players the model gave the same rating, how
many more points came with each extra 10% of ownership here over ownership overall?
The first look (GW9-18) said +0.19, t 1.7, with no better predictions. There is no
verdict before MIN_WEEKS fresh gameweeks.

Only percentages are stored: no manager's ID or team, as this repo is public.

Run:  python3 manager_panel.py        (collects and scores whatever is due)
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

OUT = os.path.join(bs.HERE, "docs", "data", "manager_panel.json")
TOP = 100_000
SAMPLE = 300
MIN_SAMPLE = 150
OVERALL = 314                 # FPL's league of every manager
MIN_WEEKS = 10
MIN_START = 0.5               # score only players the optimiser could start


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


def due(boot, now):
    """The gameweek to collect for, or None: the last one must be over (the ranking
    is then its result) and the next deadline still ahead."""
    nxt = next((e for e in boot["events"] if e["is_next"]), None)
    if not nxt or now >= nxt["deadline_time"]:
        return None
    last = next((e for e in boot["events"] if e["id"] == nxt["id"] - 1), None)
    return nxt["id"] if last and last["finished"] else None


def squads(gw):
    """[set of player ids] for managers in the top TOP, as they stand going into gw."""
    rng = random.Random(gw)
    # one from each page: page-mates have the same total and are near-copies
    pages = get_all([f"leagues-classic/{OVERALL}/standings/?page_standings={p}"
                     for p in rng.sample(range(1, TOP // 50 + 1), SAMPLE)])
    ids = [rng.choice(p["standings"]["results"])["entry"] for p in pages if p and p["standings"]["results"]]
    out = []
    for i, s in zip(ids, get_all([f"entry/{i}/event/{gw - 1}/picks/" for i in ids])):
        if s and s.get("active_chip") == "freehit":
            s = get(f"entry/{i}/event/{gw - 2}/picks/")
        if s:
            out.append({p["element"] for p in s["picks"]})
    return out


def collect(gw, boot):
    """One stored week, or a reason there is none."""
    got = squads(gw)
    if len(got) < MIN_SAMPLE:
        return f"only {len(got)} squads read, {MIN_SAMPLE} needed"
    club = {t["id"]: t["short_name"] for t in boot["teams"]}
    share = {e["id"]: 100 * sum(e["id"] in s for s in got) / len(got) for e in boot["elements"]}
    return {"managers": len(got), "owned": {str(p): round(v, 1) for p, v in share.items() if v >= 1},
            "names": {str(e["id"]): [e["web_name"], club[e["team"]]] for e in boot["elements"] if share[e["id"]] >= 50}}


def worth(rows):
    """Points per extra 10% of ownership at the same model score and position, from
    [(position, model score, extra ownership, points)]. None when it cannot be told."""
    flat = []
    for pos in {r[0] for r in rows}:
        mine = [r[1:] for r in rows if r[0] == pos]
        mean = [st.mean(c) for c in zip(*mine)]
        flat += [[v - m for v, m in zip(r, mean)] for r in mine]
    dot = lambda i, j: sum(r[i] * r[j] for r in flat)
    det = dot(0, 0) * dot(1, 1) - dot(0, 1) ** 2
    if len(flat) < 20 or det <= 1e-9:
        return None
    return round(10 * (dot(0, 0) * dot(1, 2) - dot(0, 1) * dot(0, 2)) / det, 3)


def score(gw, owned, data):
    boot, fixtures, live, days = data
    state = bt.as_of(gw, boot, fixtures, live, days)
    if state is None:
        return None
    rows = []
    for r in bt.replay(state, True, doubt=True):
        if r["ok"] and r["stp"] >= MIN_START:
            extra = owned.get(r["pid"], 0) - float(state[0][r["pid"]]["selected_by_percent"] or 0)
            rows.append((r["pos"], r["score"], extra, (live[gw].get(r["pid"]) or {}).get("total_points") or 0))
    return worth(rows)


def verdict(weeks):
    v = [w["worth"] for w in weeks.values() if w.get("worth") is not None]
    if len(v) < MIN_WEEKS:
        return f"unproven: {len(v)} of {MIN_WEEKS} gameweeks scored"
    mean, error = st.mean(v), st.stdev(v) / math.sqrt(len(v))
    size = f"{mean:+.2f} points per extra 10% owned, give or take {2 * error:.2f}, over {len(v)} gameweeks"
    if abs(mean) <= 2 * error:
        return f"no clear value so far ({size})"
    return f"{'useful' if mean > 0 else 'misleading'} so far ({size})"


def main():
    res = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"weeks": {}}
    weeks, changed = res["weeks"], False
    boot = get("bootstrap-static/")
    if not boot:
        sys.exit("FPL is not answering; nothing changed")
    gw = due(boot, dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if gw and str(gw) not in weeks:
        got = collect(gw, boot)
        if isinstance(got, str):
            print(f"::warning::GW{gw} not collected: {got}")
        else:
            weeks[str(gw)], changed = got, True
            print(f"GW{gw}: {got['managers']} squads")
    final = {e["id"] for e in boot["events"] if e["finished"] and e["data_checked"]}
    todo = [g for g in weeks if int(g) in final and "worth" not in weeks[g]]
    if todo:
        data = bt.fetch() + (bt.daily_log(),)
        for g in todo:
            weeks[g]["worth"], changed = score(int(g), weeks[g]["owned"], data), True
            print(f"GW{g}: {weeks[g]['worth']} points per extra 10%")
    if not changed:
        print("nothing due")
        return
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"top": TOP, "verdict": verdict(weeks), "weeks": weeks}, fh, separators=(",", ":"), ensure_ascii=False)
        fh.write("\n")


if __name__ == "__main__":
    main()
