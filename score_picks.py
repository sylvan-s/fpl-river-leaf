#!/usr/bin/env python3
"""Is the optimiser's advice any good? (1 Jan 2027)

Replays each finished gameweek with backtest_player_pool.as_of() - the model as
it stood before that deadline - on the squad Sylvan really had, and compares
with what the players then scored:

    transfer  the optimiser's best single move against holding
    captain   its captain against Haaland every week, and against Sylvan's
    lineup    its XI from his fifteen against the XI he picked
    ranking   does a higher score mean more points? against a season average

Nothing is logged at the time and nothing needs to be: the VM cannot hold
unsynced log rows without refusing every tool (vm_runner.repo_sync), and a
replay re-scores the whole season whenever the model changes.

READ WITH CARE. This scores TODAY's model on the past. Its settings were chosen
on gameweeks before TEST_FROM, so only later ones are a fair test. Not replayed:
fixture adjustment, ROLE_INTEL, ticked Trello rows and automatic news. Players
sell at their current price. Chips are ignored on both sides, except that a Free
Hit squad is never carried into the next gameweek. Each move is
judged over the next 1 and the next HORIZON gameweeks with the lineup fixed;
those longer spans overlap, so their weeks are not independent.

Run:  python3 score_picks.py      (writes docs/data/pick_scores.json)
"""
import contextlib
import io
import json
import math
import os
import statistics as st

import backtest_player_pool as bt
import build_squad as bs
import optimise_squad as opt

ENTRY = 1041614
OUT = os.path.join(bs.HERE, "docs", "data", "pick_scores.json")
TEST_FROM = 19        # first gameweek not used to choose the model's settings
HORIZON = bt.HORIZON
MIN_WEEKS = 10        # fewer fair-test weeks than this: no verdict
MIN_RANK_STP = 0.5    # rank only players the optimiser could start
POS = {1: "GKP", 2: "DEF", 3: "MID", 4: "FWD"}


def gw_points(xi, bench, captains, gw, live):
    """Points for a lineup with FPL's autosubs and vice-captain. xi: [(pid, pos)],
    bench in substitution order, captains (captain, vice) pids."""
    stat = lambda p: live[gw].get(p) or {}
    played = lambda p: (stat(p).get("minutes") or 0) > 0
    pts = lambda p: stat(p).get("total_points") or 0
    team, spare = list(xi), list(bench)
    for i, (pid, pos) in enumerate(xi):
        if played(pid):
            continue
        for sub in spare:
            if not played(sub[0]) or (sub[1] == "GKP") != (pos == "GKP"):
                continue
            trial = team[:i] + [sub] + team[i + 1:]
            count = {q: sum(x[1] == q for x in trial) for q in opt.FORMATION}
            if all(lo <= count[q] <= hi for q, (lo, hi) in opt.FORMATION.items()):
                team = trial
                spare.remove(sub)
                break
    total = sum(pts(p) for p, _ in team)
    return total + next((pts(c) for c in captains if played(c)), 0)


def lineup(xi, bench):
    """Optimiser rows -> (xi, bench, (captain, vice)) for gw_points()."""
    order = sorted(xi, key=lambda r: -r["score"])
    key = lambda r: (r["pid"], r["pos"])
    return ([key(r) for r in xi], [key(r) for r in sorted(bench, key=lambda r: -r["score"])],
            (order[0]["pid"], order[1]["pid"]))


def his_lineup(picks, boot):
    """The public picks for a gameweek, in the same shape."""
    pos = {e["id"]: POS[e["element_type"]] for e in boot["elements"]}
    rows = sorted(picks["picks"], key=lambda p: p["position"])
    key = lambda p: (str(p["element"]), pos[p["element"]])
    cap = lambda k: next(str(p["element"]) for p in rows if p[k])
    # picks are returned AFTER autosubs; undo them so both sides get the same rule
    slot = {p["element"]: p for p in rows}
    for s in picks.get("automatic_subs") or []:
        a, b = slot[s["element_in"]], slot[s["element_out"]]
        a["position"], b["position"] = b["position"], a["position"]
    rows = sorted(rows, key=lambda p: p["position"])
    return [key(p) for p in rows[:11]], [key(p) for p in rows[11:]], (cap("is_captain"), cap("is_vice_captain"))


def squad_pool(pool, owned, state):
    """Copies of the pool with names made unique (the optimiser matches owned
    players by name), plus a zero row for anyone owned the pool leaves out."""
    rows = [dict(r, name=f"{r['name']}|{r['pid']}", web=r["name"]) for r in pool]
    have = {r["pid"] for r in rows}
    elements, clubs, _ = state
    for pid in owned - have:
        el = elements.get(pid)
        if el is None:
            return None
        rows.append(dict(pid=pid, name=f"{el['web_name']}|{pid}", web=el["web_name"], team=clubs[pid],
                         pos=POS[el["element_type"]], price=el["now_cost"] / 10, stp=0.0, score=0.0,
                         ok=False, status=el["status"]))
    return rows


def squad_before(gw, picks):
    """His picks entry for the squad he owned going into gw, or None. A Free Hit
    squad lasts one gameweek, so after one it is the gameweek before's."""
    last = picks.get(gw - 1)
    return picks.get(gw - 2) if last and last.get("active_chip") == "freehit" else last


def solve(rows, owned, bank, n):
    names = {r["name"] for r in rows if r["pid"] in owned}
    with contextlib.redirect_stdout(io.StringIO()):
        return opt.optimise_transfers(rows, names, bank, n, bought_for={},
                                      max_att_per_club=None if n == 0 else opt.MAX_ATT_PER_CLUB_DEFAULT)


def spearman(pairs):
    def ranks(v):
        order, out = sorted(range(len(v)), key=v.__getitem__), [0.0] * len(v)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in order[i:j + 1]:
                out[k] = (i + j) / 2
            i = j + 1
        return out
    a, b = ranks([p[0] for p in pairs]), ranks([p[1] for p in pairs])
    ma, mb = st.mean(a), st.mean(b)
    va, vb = sum((x - ma) ** 2 for x in a), sum((y - mb) ** 2 for y in b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb) if va and vb else 0.0


def week(gw, data, picks):
    """One replayed gameweek, or None when it cannot be replayed."""
    boot, fixtures, live, days = data
    state = bt.as_of(gw, boot, fixtures, live, days)
    if state is None or gw not in picks:
        return None
    pool = bt.replay(state, True, doubt=True)
    ahead = [g for g in range(gw, gw + HORIZON) if g in live]
    total = lambda line, gws: sum(gw_points(*line, g, live) for g in gws)
    out = {"gw": gw}

    usable = [r for r in pool if r["ok"] and r["stp"] >= MIN_RANK_STP]
    actual = lambda r: bt.points(r["pid"], [gw], live)
    season = lambda r: state[0][r["pid"]]["past_points"] / max(1, state[2].get(r["team"], 1))
    out["rank_model"] = round(spearman([(r["score"], actual(r)) for r in usable]), 3)
    out["rank_season_average"] = round(spearman([(season(r), actual(r)) for r in usable]), 3)

    # His fifteen that week: who would the model have started and captained?
    his = his_lineup(picks[gw], boot)
    owned = {p for p, _ in his[0] + his[1]}
    rows = squad_pool(pool, owned, state)
    res = rows and solve(rows, owned, 0.0, 0)
    if res:
        mine = lineup(*res[:2])
        pts = lambda p: (live[gw].get(p) or {}).get("total_points") or 0
        haaland = next((r["pid"] for r in rows if r["web"] == "Haaland" and r["pid"] in owned), None)
        web = {r["pid"]: r["web"] for r in rows}
        out.update(lineup_model=total(mine, [gw]), lineup_his=total(his, [gw]),
                   captain=web[mine[2][0]], captain_points=pts(mine[2][0]),
                   captain_his=pts(his[2][0]), captain_haaland=pts(haaland) if haaland else None)

    # The squad before that week's transfers: the best single move, or hold?
    last = squad_before(gw, picks)
    if last:
        before = {str(p["element"]) for p in last["picks"]}
        bank = last["entry_history"]["bank"] / 10
        rows = squad_pool(pool, before, state)
        hold = rows and solve(rows, before, bank, 0)
        move = hold and solve(rows, before, bank, 1)
        if move:
            sold = [r for r in hold[0] + hold[1] if r["pid"] not in {x["pid"] for x in move[0] + move[1]}]
            new = [r for r in move[0] + move[1] if r["pid"] not in before]
            gain = opt.xi_xp(move[0]) - opt.xi_xp(hold[0])
            if sold and gain > 0.01:
                a, b = lineup(*move[:2]), lineup(*hold[:2])
                out.update(move=f"{sold[0]['web']} -> {new[0]['web']}", predicted=round(gain, 2),
                           gain_next=total(a, [gw]) - total(b, [gw]),
                           gain_per_gw=round((total(a, ahead) - total(b, ahead)) / len(ahead), 2))
            else:
                out["move"] = "hold"
    return out


def average(weeks, fn):
    v = [x for x in (fn(w) for w in weeks) if x is not None]
    if not v:
        return {"weeks": 0}
    se = st.stdev(v) / math.sqrt(len(v)) if len(v) > 1 else None
    return {"weeks": len(v), "mean": round(st.mean(v), 2), "standard_error": se and round(se, 2)}


def minus(a, b):
    return lambda w: None if w.get(a) is None or w.get(b) is None else w[a] - w[b]


def summary(weeks):
    return {"transfer_vs_hold_next_gw": average(weeks, lambda w: w.get("gain_next")),
            f"transfer_vs_hold_per_gw_over_{HORIZON}": average(weeks, lambda w: w.get("gain_per_gw")),
            "transfer_predicted_per_gw": average(weeks, lambda w: w.get("predicted")),
            "captain_vs_haaland": average(weeks, minus("captain_points", "captain_haaland")),
            "captain_vs_his": average(weeks, minus("captain_points", "captain_his")),
            "lineup_vs_his": average(weeks, minus("lineup_model", "lineup_his")),
            "rank_model": average(weeks, lambda w: w.get("rank_model")),
            "rank_vs_season_average": average(weeks, minus("rank_model", "rank_season_average"))}


def verdict(s):
    """On the fair-test weeks only, and only when the gap is beyond noise."""
    t = s["transfer_vs_hold_next_gw"]
    if t["weeks"] < MIN_WEEKS:
        return f"too early ({t['weeks']} of {MIN_WEEKS} fair-test weeks with a move)"
    if abs(t["mean"]) <= 2 * t["standard_error"]:
        return "no clear difference between its transfers and holding"
    return "its transfers beat holding" if t["mean"] > 0 else "its transfers do WORSE than holding"


def main():
    data = bt.fetch() + (bt.daily_log(),)
    # opt.bs, not bs: optimise_squad loads its own copy of build_squad, and that
    # copy's gate is the one its solver reads.
    opt.bs.GATE_XI = opt.START_WEIGHTED_XI_FLOOR
    picks = {g: bt.get(f"entry/{ENTRY}/event/{g}/picks/") for g in data[2]}
    weeks = [w for w in (week(g, data, picks) for g in sorted(data[2])) if w]
    fair = summary([w for w in weeks if w["gw"] >= TEST_FROM])
    result = {"through_gw": max(data[2], default=None), "test_from_gw": TEST_FROM,
              "verdict": verdict(fair), "fair_test": fair,
              "replayed_before_test": summary([w for w in weeks if w["gw"] < TEST_FROM]), "weeks": weeks}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "weeks"}, indent=1))
    for w in weeks:
        print(w)


if __name__ == "__main__":
    main()
