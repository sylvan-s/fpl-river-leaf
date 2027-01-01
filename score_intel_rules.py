#!/usr/bin/env python3
"""Do the automatic availability rules beat the model they adjust? (1 Jan 2027)

DOUBT: build_squad.USE_DOUBT_RULE, which cuts a doubtful player's start rate.
NEWS: auto_news.py, team news applied without a tick (see news_cases). If NEWS
does no better than the model over MIN_VERDICT cases it is switched off, and
stays off until NEWS_FROM is raised to start a fresh trial.

For every finished gameweek this replays the real load() as it
stood before the deadline (backtest_player_pool.as_of), takes each player the
rule would touch, and compares two forecasts of whether he started:

    model   his start rate without the rule
    rule    the same rate x build_squad.doubt_cut()'s next-gameweek factor

Brier score = mean squared miss, lower is better. Recomputed from scratch each
time, so changing the rule re-scores the whole season. Gameweeks before
DOUBT_RULE_FROM were used to FIT the rule: they describe it, they do not test
it, so the verdict rests on later ones and waits for MIN_VERDICT of them.

Run:  python3 score_intel_rules.py      (writes docs/data/intel_rule_scores.json)
"""
import json
import os
import statistics as st

import auto_news
import backtest_player_pool as bt
import build_squad as bs

OUT = os.path.join(bs.HERE, "docs", "data", "intel_rule_scores.json")
DOUBT_RULE_FROM = 19      # first gameweek not used to choose DOUBT_CUT
NEWS_FROM = 19            # raise this to re-try the news rule after a switch-off
MIN_VERDICT = 20
MIN_MODEL_STP = 0.5       # below the optimiser's XI floor it changes nothing


def doubtful_cases(data):
    """[{gw, pid, name, band, model, rule, started}] for finished gameweeks."""
    boot, fixtures, live, days = data
    out = []
    for gw in sorted(live):
        state = bt.as_of(gw, boot, fixtures, live, days)
        if state is None:
            continue
        for r in bt.replay(state, True):
            if r["status"] != "d" or not r["ok"] or r["stp"] < MIN_MODEL_STP:
                continue
            played = live[gw].get(r["pid"]) or {}
            out.append(dict(gw=gw, pid=r["pid"], name=r["name"],
                            band="not logged" if r["chance"] is None else f"{r['chance']}%",
                            model=r["stp"], rule=r["stp"] * bs.doubt_cut(r["chance"])[0],
                            started=int((played.get("starts") or 0) > 0)))
    return out


def news_cases(data, log):
    """The same for automatic news, as it stood at each deadline. Counts only
    players the model would still have picked from: where FPL's flag had already
    ruled him out, the news changed nothing and earns no credit."""
    boot, fixtures, live, days = data
    deadlines = {e["id"]: e["deadline_time"] for e in boot["events"]}
    out = []
    for gw in sorted(g for g in live if g >= NEWS_FROM):
        rows = [dict(r, vetoed=r["state"] != "active")
                for r in auto_news.latest(log, before=deadlines[gw]).values() if r["gw"] == gw]
        state = bt.as_of(gw, boot, fixtures, live, days) if rows else None
        if state is None:
            continue
        pool = bt.replay(state, True)
        picked, _ = auto_news.select(rows, pool, gw)
        for r in pool:
            item = picked.get((r["name"], r["team"]))
            if not item or not r["ok"] or r["status"] == "s" or r["stp"] < MIN_MODEL_STP:
                continue
            model = r["stp"] * (bs.doubt_cut(r["chance"])[0] if r["status"] == "d" else 1)
            if item["value"] >= model:
                continue
            played = live[gw].get(r["pid"]) or {}
            out.append(dict(gw=gw, pid=r["pid"], name=r["name"], band=item["kind"],
                            model=model, rule=item["value"],
                            started=int((played.get("starts") or 0) > 0)))
    return out


def score_news(cases, previous=None):
    """Sticky: once off it stays off until NEWS_FROM changes."""
    s = summarise(cases)
    off = s["n"] >= MIN_VERDICT and s["brier_rule"] >= s["brier_model"]
    was = previous or {}
    if was.get("switched_off") and was.get("trial_from_gw") == NEWS_FROM:
        off = True
    text = (f"no better than the model over {s['n']} cases since GW{NEWS_FROM}" if off
            else verdict(s))
    return {"rule": "automatic team news", "trial_from_gw": NEWS_FROM, "tested_on": s,
            "verdict": text, "switched_off": off,
            "by_kind": {k: summarise([c for c in cases if c["band"] == k])
                        for k in sorted({c["band"] for c in cases})}}


def summarise(cases):
    if not cases:
        return {"n": 0}
    brier = lambda key: round(st.mean((c[key] - c["started"]) ** 2 for c in cases), 4)
    return {"n": len(cases), "model_start_rate": round(st.mean(c["model"] for c in cases), 3),
            "actual_start_rate": round(st.mean(c["started"] for c in cases), 3),
            "brier_model": brier("model"), "brier_rule": brier("rule")}


def verdict(s):
    if s["n"] < MIN_VERDICT:
        return f"too early ({s['n']} of {MIN_VERDICT} cases)"
    return ("helping" if s["brier_rule"] < s["brier_model"] else
            "NOT HELPING - re-fit build_squad.DOUBT_CUT or switch the rule off")


def score(cases):
    test = [c for c in cases if c["gw"] >= DOUBT_RULE_FROM]
    return {"rule": "doubtful start-rate cut", 
            "factor_next_gw": {"75%": bs.doubt_cut(75)[0], "50% or unstated": bs.doubt_cut(50)[0]},
            "fitted_on": summarise([c for c in cases if c["gw"] < DOUBT_RULE_FROM]),
            "tested_on": summarise(test), "verdict": verdict(summarise(test)),
            "by_band": {b: summarise([c for c in cases if c["band"] == b])
                        for b in sorted({c["band"] for c in cases})}}


def main():
    data = bt.fetch() + (bt.daily_log(),)
    try:
        with open(OUT, encoding="utf-8") as fh:
            previous = json.load(fh).get("news")
    except (OSError, ValueError):
        previous = None
    result = {"through_gw": max(data[2], default=None), "doubt": score(doubtful_cases(data)),
              "news": score_news(news_cases(data, auto_news._read_log(auto_news.LOG)), previous)}
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
