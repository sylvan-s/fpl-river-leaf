#!/usr/bin/env python3
"""Who did the model expect to start, and who then didn't? (1 Jan 2027)

Replays each finished gameweek (backtest_player_pool.as_of) and lists every
"sure starter" - start rate SURE or more at the deadline, after FPL's flags -
who did not start. Each is sorted by what the public data shows afterwards:

    flagged later    FPL flagged him before the next deadline: probably injured
    came on          no flag, played as a substitute: rotation or form
    did not play     no flag, no minutes: rested, dropped or ill

Two questions follow. Are the start rates right overall (`calibration`)? If so,
only news can find the individual misses. And did ours: `known` is true when
automatic news named him before the deadline, null before NEWS_FROM.

It cannot say whether the news was public; that needs a search per player, so
`mine` marks the ones in Sylvan's squad, where a search is worth the time.

LIMIT: the status log is one snapshot a day, so a flag raised on deadline day
after the snapshot counts as "flagged later".

Run:  python3 score_misses.py      (writes docs/data/start_misses.json)
"""
import json
import os
import statistics as st

import auto_news
import backtest_player_pool as bt
import build_squad as bs
import score_intel_rules as rules
import score_picks as sp

OUT = os.path.join(bs.HERE, "docs", "data", "start_misses.json")
SURE = 0.7
BANDS = ((0.5, 0.6), (0.6, 0.7), (0.7, 0.8), (0.8, 0.9), (0.9, 1.01))


def reason(minutes, later):
    """later: his logged statuses between this deadline and the next."""
    if any(s != "a" for s in later):
        return "flagged later"
    return "came on" if minutes else "did not play"


def later_statuses(pid, gw, deadlines, days):
    """Snapshots dated after this deadline's day, up to the next deadline's."""
    start, end = deadlines[gw][:10], deadlines.get(gw + 1, "9999")[:10]
    return [days[d][pid]["status"] for d in sorted(days) if start < d <= end and pid in days[d]]


def playing(gw, boot, fixtures):
    """Clubs with a match that gameweek: a blank is not a missed start."""
    codes = {t["id"]: t["short_name"] for t in boot["teams"]}
    return {codes[f[s]] for f in fixtures if f.get("event") == gw for s in ("team_h", "team_a")}


def expected(data, picks, log):
    """One row per usable player with a start rate of 0.5 or more, per gameweek."""
    boot, fixtures, live, days = data
    deadlines = {e["id"]: e["deadline_time"] for e in boot["events"]}
    out = []
    for gw in sorted(live):
        state = bt.as_of(gw, boot, fixtures, live, days)
        if state is None:
            continue
        pool, clubs = bt.replay(state, True, doubt=True), playing(gw, boot, fixtures)
        mine = {str(p["element"]) for p in (picks.get(gw) or {}).get("picks", [])}
        known = None
        if gw >= rules.NEWS_FROM:
            rows = [dict(r, vetoed=r["state"] != "active")
                    for r in auto_news.latest(log, before=deadlines[gw]).values() if r["gw"] == gw]
            known = set(auto_news.select(rows, pool, gw)[0])
        for r in pool:
            if not r["ok"] or r["stp"] < BANDS[0][0] or r["team"] not in clubs:
                continue
            played = live[gw].get(r["pid"]) or {}
            out.append(dict(gw=gw, name=r["name"], team=r["team"], stp=round(r["stp"], 3),
                            started=int((played.get("starts") or 0) > 0),
                            reason=reason(played.get("minutes") or 0,
                                          later_statuses(r["pid"], gw, deadlines, days)),
                            mine=r["pid"] in mine,
                            known=None if known is None else (r["name"], r["team"]) in known))
    return out


def count(rows):
    """Misses among sure starters, against how many the start rates predicted."""
    sure = [r for r in rows if r["stp"] >= SURE]
    missed = [r for r in sure if not r["started"]]
    checked = [r for r in missed if r["known"] is not None]
    return {"sure_starters": len(sure), "missed": len(missed),
            "predicted_misses": round(sum(1 - r["stp"] for r in sure), 1),
            "by_reason": {k: sum(r["reason"] == k for r in missed)
                          for k in ("flagged later", "came on", "did not play")},
            "news_checked": len(checked), "news_caught": sum(r["known"] for r in checked)}


def summary(rows):
    bands = []
    for lo, hi in BANDS:
        b = [r for r in rows if lo <= r["stp"] < hi]
        if b:
            bands.append({"from": lo, "n": len(b), "predicted": round(st.mean(r["stp"] for r in b), 3),
                          "started": round(st.mean(r["started"] for r in b), 3)})
    return {"gameweeks": sorted({r["gw"] for r in rows}), "everyone": count(rows),
            "mine": count([r for r in rows if r["mine"]]), "calibration": bands}


def main():
    data = bt.fetch() + (bt.daily_log(),)
    picks = {g: bt.get(f"entry/{sp.ENTRY}/event/{g}/picks/") for g in data[2]}
    rows = expected(data, picks, auto_news._read_log(auto_news.LOG))
    result = dict(summary(rows), misses=[{k: r[k] for k in r if k != "started"} for r in rows
                                         if r["stp"] >= SURE and not r["started"]])
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "misses"}, indent=1))
    for r in result["misses"]:
        if r["mine"]:
            print(r)


if __name__ == "__main__":
    main()
