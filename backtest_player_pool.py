#!/usr/bin/env python3
"""Should regulars with no usable 2025/26 record be in the pool? (1 Jan 2027)

Replays build_squad.load() - the real one, not a copy - as it would have run
before each finished 2026/27 gameweek: live totals rebuilt from the per-gameweek
API, and the price, club and status in price_history.jsonl's last snapshot
before the deadline. That log starts 13 Sep 2026, so the first replay is GW5.

  1. ESTIMATES  next-gameweek points against start rate x xP, newcomers beside
                everyone else, and against a plain season-average guess.
  2. DECISIONS  the optimiser builds a £100m squad from each pool, with and
                without newcomers; XI + captain are scored on actual points over
                the next 1 and the next 4 gameweeks.

Limits, all equal for both pools: no fixture adjustment, no ROLE_INTEL, no
autosubs, and a fresh squad each week rather than one transfer. Squads four
weeks apart share gameweeks, so the 4-GW rows are not independent.

Run:  python3 backtest_player_pool.py [--min-minutes 450] [--sweep]
Network: one /event/N/live/ call per gameweek plus bootstrap and fixtures.
"""
import contextlib
import io
import json
import math
import os
import statistics as st
import sys
import urllib.request

import build_squad as bs
import optimise_squad as opt

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://fantasy.premierleague.com/api/"
SUM = ("minutes", "starts", "goals_scored", "assists", "clean_sheets", "saves", "bonus", "bps",
       "clearances_blocks_interceptions", "tackles", "recoveries")
SUMF = ("expected_goals", "expected_assists", "expected_goal_involvements", "expected_goals_conceded")
HORIZON = 4


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "fpl-backtest/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch():
    boot = get("bootstrap-static/")
    done = [e["id"] for e in boot["events"] if e["finished"]]
    live = {g: {str(e["id"]): e["stats"] for e in get(f"event/{g}/live/")["elements"]} for g in done}
    return boot, get("fixtures/"), live


def daily_log():
    """{date: {pid: row}} from price_history.jsonl."""
    days = {}
    for line in open(os.path.join(HERE, "price_history.jsonl"), encoding="utf-8"):
        d = json.loads(line)
        days.setdefault(d["date"], {})[str(d["id"])] = d
    return days


def as_of(gw, boot, fixtures, live, days):
    """(elements, clubs, team_games) as known just before gw's deadline, or
    None when the log has no snapshot before it."""
    deadline = next(e["deadline_time"] for e in boot["events"] if e["id"] == gw)[:19]
    day = max((d for d, rows in days.items()
               if max(r["logged_utc"] for r in rows.values())[:19] < deadline), default=None)
    if day is None:
        return None
    codes = {t["id"]: t["short_name"] for t in boot["teams"]}
    elements, clubs = {}, {}
    for e in boot["elements"]:
        pid, logged = str(e["id"]), days[day].get(str(e["id"]))
        if not logged:
            continue                                  # not in the game yet
        past = [live[g][pid] for g in live if g < gw and pid in live[g]]
        el = {k: sum(p.get(k) or 0 for p in past) for k in SUM}
        el.update({k: sum(float(p.get(k) or 0) for p in past) for k in SUMF})
        el.update(id=e["id"], web_name=e["web_name"], element_type=e["element_type"],
                  now_cost=round(logged["price"] * 10), status=logged["status"],
                  selected_by_percent=logged["own_pct"], news="",
                  chance_of_playing_next_round=logged.get("chance"),
                  past_points=sum(p["total_points"] for p in past))
        elements[pid], clubs[pid] = el, logged["team"]
    games = {}
    for fx in fixtures:
        if fx.get("finished") and fx.get("event") and fx["event"] < gw:
            for side in ("team_h", "team_a"):
                games[codes[fx[side]]] = games.get(codes[fx[side]], 0) + 1
    return elements, clubs, games


def replay(state, newcomers, doubt=False):
    """build_squad.load() on a past state, start-weighted like the weekly run.
    doubt=True applies build_squad.USE_DOUBT_RULE, off here so that the pool
    comparison measures the pool alone."""
    elements, clubs, games = state
    keep = (bs._fetch_current_season, bs._fetch_team_games, bs._current_cache, bs._live_clubs_cache,
            bs._apply_suspension, bs.USE_DOUBT_RULE)
    bs.USE_DOUBT_RULE = doubt
    bs._fetch_current_season, bs._fetch_team_games = (lambda: elements), (lambda: games)
    bs._current_cache, bs._live_clubs_cache = elements, clubs

    def banned(r, *_):                                # no news text in the log
        r["stp"] = 0.0
    bs._apply_suspension = banned
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            pool = bs.load(intel=False, estimator="shrunk", newcomers=newcomers)
    finally:
        (bs._fetch_current_season, bs._fetch_team_games, bs._current_cache, bs._live_clubs_cache,
         bs._apply_suspension, bs.USE_DOUBT_RULE) = keep
    # UNAVAILABLE is TODAY's hand list; using it on past weeks would be hindsight.
    for r in pool:
        r["ok"] = (r["status"] not in bs.LIVE_STATUS_EXCLUDE and r["stp"] > 0
                   and not bs._doubtful_out(r))
    opt.start_weight(pool)
    return pool


def points(pid, gws, live):
    return sum((live[g].get(pid) or {}).get("total_points", 0) for g in gws)


def squad_points(xi, gws, live):
    cap = max(xi, key=lambda r: r["score"])
    return sum(points(r["pid"], gws, live) for r in xi) + points(cap["pid"], gws, live)


def rmse(pairs):
    return math.sqrt(st.mean((a - b) ** 2 for a, b in pairs))


def run(data, min_minutes):
    boot, fixtures, live, days = data
    bs.NEWCOMER_MIN_MINUTES = min_minutes
    # opt.bs, not bs: optimise_squad loads its own copy of build_squad, and that
    # copy's gate is the one its solver reads.
    opt.bs.GATE_XI = opt.START_WEIGHTED_XI_FLOOR
    est = {"newcomers": [], "everyone else": []}
    weeks = []
    for gw in sorted(live):
        state = as_of(gw, boot, fixtures, live, days)
        if state is None:
            continue
        new, old = replay(state, True), replay(state, False)
        for r in new:
            if r["ok"]:
                el = state[0][r["pid"]]
                avg = el["past_points"] / max(1, state[2].get(r["team"], 1))
                est["newcomers" if r.get("newcomer") else "everyone else"].append(
                    (r["score"], points(r["pid"], [gw], live), avg))
        xn, _, _ = opt.optimise(new, verbose=False, budget=100.0)
        xo, _, _ = opt.optimise(old, verbose=False, budget=100.0)
        ahead = [g for g in range(gw, gw + HORIZON) if g in live]
        weeks.append(dict(gw=gw, n1=squad_points(xn, [gw], live), o1=squad_points(xo, [gw], live),
                          n4=squad_points(xn, ahead, live) / len(ahead),
                          o4=squad_points(xo, ahead, live) / len(ahead),
                          picked=[r["name"] for r in xn if r.get("newcomer")]))
    return est, weeks


def paired(diffs):
    m = st.mean(diffs)
    return m, (st.stdev(diffs) / math.sqrt(len(diffs)) if len(diffs) > 1 else float("nan"))


def report(est, weeks, min_minutes, full=True):
    d1, se1 = paired([w["n1"] - w["o1"] for w in weeks])
    d4, _ = paired([w["n4"] - w["o4"] for w in weeks])
    r = {k: rmse([(p, a) for p, a, _ in v]) for k, v in est.items() if v}
    if not full:
        print(f"{min_minutes:>5}{len(est['newcomers']):>8}{r.get('newcomers', float('nan')):>9.3f}"
              f"{d1:>+10.2f} (SE {se1:.2f}){d4:>+10.2f}")
        return
    print(f"NEWCOMER POOL BACKTEST - GW{weeks[0]['gw']}-{weeks[-1]['gw']}, "
          f"{min_minutes}+ minutes this season\n\n1. ESTIMATES (next-gameweek points)")
    print(f"{'group':<16}{'n':>6}{'predicted':>11}{'actual':>8}{'RMSE':>8}{'RMSE of season avg':>20}")
    for k, v in est.items():
        if v:
            print(f"{k:<16}{len(v):>6}{st.mean(p for p, _, _ in v):>11.2f}{st.mean(a for _, a, _ in v):>8.2f}"
                  f"{r[k]:>8.3f}{rmse([(g, a) for _, a, g in v]):>20.3f}")
    print(f"\n2. DECISIONS (XI + captain, actual points)\n{'GW':>3}{'old':>6}{'new':>6}{'diff':>7}"
          f"{'old/GW over 4':>15}{'new/GW over 4':>15}  newcomers in the XI")
    for w in weeks:
        print(f"{w['gw']:>3}{w['o1']:>6}{w['n1']:>6}{w['n1'] - w['o1']:>+7}{w['o4']:>15.1f}{w['n4']:>15.1f}"
              f"  {', '.join(w['picked'])}")
    won = sum(w["n1"] > w["o1"] for w in weeks)
    lost = sum(w["n1"] < w["o1"] for w in weeks)
    print(f"\nnext GW: {d1:+.2f} points a week (standard error {se1:.2f}), better in {won}, worse in "
          f"{lost}, same in {len(weeks) - won - lost}\nnext {HORIZON} GWs: {d4:+.2f} points a week (overlapping weeks)")


def main():
    data = fetch() + (daily_log(),)
    if "--sweep" in sys.argv:
        print(f"{'mins':>5}{'n':>8}{'RMSE':>9}{'next GW':>10}{'':>10}{'next 4':>10}")
        for m in (180, 270, 450, 630, 900):
            report(*run(data, m), m, full=False)
        return
    m = (int(sys.argv[sys.argv.index("--min-minutes") + 1]) if "--min-minutes" in sys.argv
         else bs.NEWCOMER_MIN_MINUTES)
    report(*run(data, m), m)


if __name__ == "__main__":
    main()
