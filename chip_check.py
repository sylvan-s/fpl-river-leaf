#!/usr/bin/env python3
"""Which chips are left, and is a Free Hit worth it this gameweek? (1 Jan 2027)

CHIPS come from FPL itself (his entry history and the season's chip windows), not
from squad.json, which only knows what was logged. FPL publishes a chip after the
deadline, so one played for the coming gameweek does not show yet.

FREE HIT compares three line-ups for the next gameweek ONLY, captain counted twice:
    hold       the best eleven from the squad he has
    transfers  the same after his free transfers, chosen for this one gameweek
    free hit   the best squad his selling value plus bank can buy
The weekly optimiser cannot answer this. It averages the next four gameweeks and
prices a player per match, so a double counts once and a blank is skipped. Here a
player scores start rate x xP x matches: two in a double, none in a blank. Each
match of a double is priced at the average of the two.

Transfers last and a Free Hit does not, so the transfer line understates what those
moves are worth later. Nothing is written, and the shared fixture window is not used.

Run:  python3 chip_check.py [--quarantine] [--free-transfers N] [--json PATH]
      (--table-stdin reads a one-gameweek fixture_difficulty table instead of
      running the research server; the VM tool does that)
"""
import itertools
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

import fixture_adjust as fa
import optimise_squad as opt

ENTRY = 1041614
NAMES = {"wildcard": "Wildcard", "freehit": "Free Hit", "bboost": "Bench Boost", "3xc": "Triple Captain"}
POS = ("GKP", "DEF", "MID", "FWD")
# A one-off replay done on 1 Jan 2027, not re-measured by any script.
TRACK = ("Replayed over GW5-18, a Free Hit was predicted to gain 2.6 points a week and "
         "scored 1.3 fewer than his own squad (give or take 3.2).")


def chips_left(windows, played, gw, deadlines):
    """Unused chips whose window has not closed by gameweek `gw`, soonest expiry first.

    windows: bootstrap `chips`. played: entry history `chips`. deadlines: {gw: iso}.
    """
    out = []
    for w in windows:
        if w["name"] not in NAMES or w["stop_event"] < gw:
            continue
        used = sum(p["name"] == w["name"] and w["start_event"] <= p["event"] <= w["stop_event"]
                   for p in played)
        if used >= w.get("number", 1):
            continue
        row = {"chip": w["name"], "label": NAMES[w["name"]], "from_gw": w["start_event"],
               "last_gw": w["stop_event"], "expires_utc": deadlines.get(w["stop_event"]),
               "usable_now": w["start_event"] <= gw, "why_not": None}
        if not row["usable_now"]:
            row["why_not"] = f"opens for GW{w['start_event']}"
        elif w["name"] == "freehit" and any(p["name"] == "freehit" and p["event"] == gw - 1 for p in played):
            row["usable_now"] = False
            row["why_not"] = f"Free Hits cannot be used two gameweeks running; next from GW{gw + 1}"
        out.append(row)
    return sorted(out, key=lambda r: (r["last_gw"], list(NAMES).index(r["chip"])))


def one_week(table, gw):
    """{TEAM: (att, def, matches)} from a fixture_difficulty table for `gw` alone."""
    m = re.search(r"FIXTURE RUNS, GW(\d+)-(\d+)", table)
    if not m or (int(m.group(1)), int(m.group(2))) != (gw, gw):
        raise ValueError(f"need a fixture table for GW{gw} alone, got: {table.strip()[:120]!r}")
    fx = fa.parse_fixture_output(table)
    if len(fx) < 2:
        raise ValueError("the fixture table has no teams in it")
    return fx


def free_transfers(history):
    """Free transfers in hand now, worked out from the entry history (FPL does not
    publish the number): one for GW2, one more each gameweek, five at most, and a
    Wildcard or Free Hit gameweek leaves it unchanged."""
    chip = {c["event"]: c["name"] for c in history["chips"]}
    free = None
    for r in sorted(history["current"], key=lambda r: r["event"]):
        if free is None:                       # his first gameweek: unlimited
            free = 1
        elif chip.get(r["event"]) not in ("wildcard", "freehit"):
            free = min(5, max(0, free - r["event_transfers"]) + 1)
    return free or 1


def load_one_week(gw):
    """The player pool with bans and doubtful flags read for `gw` alone. The default
    spreads both over four gameweeks: a one-match ban would leave a 60% start rate."""
    opt.bs.GATE_XI = opt.START_WEIGHTED_XI_FLOOR      # the optimiser's own copy; see score_picks.py
    opt.bs._window_spec = lambda: (gw, 1, (1.0,))
    return opt.bs.load(intel=True, estimator=opt.ESTIMATOR_DEFAULT)


def price(pool, fixtures):
    """In place: score = expected points in this one gameweek."""
    fa.adjust(pool, fixtures)
    for r in pool:
        r["games"] = fixtures.get(r["team"], (1.0, 1.0, 0))[2]
        r["score"] = r["stp"] * r["xp_adj"] * r["games"]
    return pool


def best_eleven(rows):
    """(eleven, bench) for one gameweek: the legal formation with the most points."""
    pts = lambda r: r["score"] if r["ok"] else 0.0
    by = {p: sorted((r for r in rows if r["pos"] == p), key=pts, reverse=True) for p in POS}
    best = None
    for n in itertools.product(*(range(opt.FORMATION[p][0], opt.FORMATION[p][1] + 1) for p in POS)):
        if sum(n) != opt.XI_SIZE or any(len(by[p]) < k for p, k in zip(POS, n)):
            continue
        xi = [r for p, k in zip(POS, n) for r in by[p][:k]]
        total = sum(map(pts, xi))
        if best is None or total > best[0]:
            best = (total, xi)
    xi = best[1]
    bench = [r for r in rows if r not in xi]
    return xi, sorted(bench, key=lambda r: (r["pos"] != "GKP", -pts(r)))


def lineup(xi, bench):
    xi = sorted(xi, key=lambda r: (POS.index(r["pos"]), -r["score"]))
    bench = sorted(bench, key=lambda r: (r["pos"] != "GKP", -r["score"]))
    row = lambda r: {"name": r["name"], "team": r["team"], "pos": r["pos"], "points": round(r["score"], 2),
                     "start_rate": round(r["stp"], 2), "matches": r["games"]}
    return {"points": round(opt.xi_xp(xi, captain=True), 2), "captain": opt.captain_of(xi)["name"],
            "xi": [row(r) for r in xi], "bench": [row(r) for r in bench]}


def compare(pool, state, free_transfers, cap=opt.MAX_ATT_PER_CLUB_DEFAULT):
    """Hold, free transfers and Free Hit on a pool already priced for one gameweek."""
    owned = {p["name"] for p in state.players}
    bought = {p["name"]: p.get("bought_for") for p in state.players}

    def moves(n):
        r = opt.optimise_transfers(pool, owned, state.bank, n, max_att_per_club=cap,
                                   free_transfers=max(n, 1), bought_for=bought, captain=True)
        if r is None:
            raise ValueError(f"no legal squad with {n} transfer(s)")
        return lineup(r[0], r[1])

    budget, coef, detail = opt.wildcard_budget(pool, state)
    xi, bench, _ = opt.optimise(pool, max_att_per_club=cap, budget=budget, owned_coef=coef, captain=True)
    out = {"hold": moves(0), "transfers": moves(free_transfers), "free_hit": lineup(xi, bench),
           "free_transfers": free_transfers, "budget": budget, "price_fallback": detail["fallback"]}
    for k in ("transfers", "free_hit"):
        new = [r["name"] for r in out[k]["xi"] + out[k]["bench"] if r["name"] not in owned]
        out[k]["bought"] = new
    out["gain_over_hold"] = round(out["free_hit"]["points"] - out["hold"]["points"], 2)
    out["gain_over_transfers"] = round(out["free_hit"]["points"] - out["transfers"]["points"], 2)
    return out


def advice(chip, res, gw):
    """What the numbers support. Gains under half a point are within the model's error."""
    gain = res["gain_over_hold"]
    if gain < 0.5:
        return "Not worth playing: the model finds no clearly better squad."
    if res["gain_over_transfers"] < 0.5:
        more = (f" The chip is lost if unused after GW{gw}, and playing it keeps the free transfers for later."
                if chip["last_gw"] == gw else "")
        return "His free transfers reach the same points this gameweek, and those players stay." + more
    if chip["last_gw"] == gw:
        return ("It expires at this deadline and nothing replaces it, so the small edge is the "
                "only thing it can still earn. Playing it means no permanent transfers this gameweek.")
    return (f"It stays usable until GW{chip['last_gw']}. Its best use is normally a gameweek where "
            f"several of his players have no match, so a gain of {gain:.1f} now is not by itself a reason.")


def table_for(gw):
    if "--table-stdin" in sys.argv:
        return sys.stdin.read()
    return subprocess.run([fa._mcp_python(), os.path.join(fa.HERE, "fpl_research_mcp.py"),
                           "--fixture-difficulty", "--next-n", "1"],
                          capture_output=True, text=True, timeout=60, check=True).stdout


def text(res):
    out = [f"CHIPS LEFT, going into GW{res['gw']} (from FPL; one played for this deadline shows only after it):"]
    for c in res["chips"]:
        when = f"expires at the GW{c['last_gw']} deadline"
        if c["expires_utc"]:
            when += f", {c['expires_utc'][:16].replace('T', ' ')} UTC"
        out.append(f"  {c['label']:<15}{when}" + (f"  ({c['why_not']})" if c["why_not"] else ""))
    if not res["chips"]:
        out.append("  none")
    f = res.get("free_hit")
    if not f:
        return "\n".join(out + ["", "FREE HIT: not available this gameweek, so nothing was compared."])
    out += ["", f"FREE HIT, GW{res['gw']} ONLY, expected points with the captain doubled:",
            f"  hold                 {f['hold']['points']:6.2f}   captain {f['hold']['captain']}",
            f"  {f['free_transfers']} free transfer(s)   {f['transfers']['points']:6.2f}   buys "
            + (", ".join(f["transfers"]["bought"]) or "nobody"),
            f"  Free Hit             {f['free_hit']['points']:6.2f}   captain {f['free_hit']['captain']}, "
            f"{len(f['free_hit']['bought'])} players changed, budget £{f['budget']:.1f}m",
            f"  Free Hit gains {f['gain_over_hold']:+.2f} over holding, {f['gain_over_transfers']:+.2f} over the "
            f"transfers (which also last beyond this gameweek).",
            f"  {res['advice']}", f"  {TRACK}"]
    show = lambda rs: ", ".join(f"{r['name']} ({r['team']}) {r['points']:.1f}"
                                + ("" if r["matches"] == 1 else f" x{r['matches']} matches") for r in rs)
    for k, label in (("free_hit", "Free Hit squad"), ("hold", "His squad")):
        out += ["", f"{label}: {show(f[k]['xi'])}", f"  bench: {show(f[k]['bench'])}"]
    if res["no_match"]:
        out += ["", f"OWNED WITH NO MATCH in GW{res['gw']}: " + ", ".join(res["no_match"])]
    if f["price_fallback"]:
        out.append(f"WARNING: no live price for {f['price_fallback']}; squad.json's price was used.")
    if res["missing"]:
        out.append(f"WARNING: not in the player pool, so left out: {', '.join(res['missing'])}")
    return "\n".join(out)


def main():
    import backtest_player_pool as bt
    boot, history = bt.get("bootstrap-static/"), bt.get(f"entry/{ENTRY}/history/")
    nxt = next((e for e in boot["events"] if e["is_next"]), None)
    if not nxt:
        sys.exit("No gameweek left to plan for.")
    gw = nxt["id"]
    res = {"gw": gw, "checked_utc": datetime.now(timezone.utc).isoformat()[:19],
           "chips": chips_left(boot["chips"], history["chips"], gw,
                               {e["id"]: e["deadline_time"] for e in boot["events"]})}
    chip = next((c for c in res["chips"] if c["chip"] == "freehit" and c["usable_now"]), None)
    if chip:
        ft = (int(sys.argv[sys.argv.index("--free-transfers") + 1]) if "--free-transfers" in sys.argv
              else free_transfers(history))
        try:
            fixtures = one_week(table_for(gw), gw)
        except (ValueError, subprocess.SubprocessError) as e:
            sys.exit(f"FREE HIT NOT COMPARED: {e}")
        if "--quarantine" in sys.argv:
            opt._install_quarantine(False)
        pool = load_one_week(gw)
        price(pool, fixtures)
        st = opt._STATE
        have = {(r["name"], r["team"]) for r in pool}
        res["missing"] = [p["name"] for p in st.players if (p["name"], p["team"]) not in have]
        res["no_match"] = [p["name"] for p in st.players if p["team"] not in fixtures]
        try:
            res["free_hit"] = compare(pool, st, ft)
        except ValueError as e:
            sys.exit(f"FREE HIT NOT COMPARED: {e}")
        res["advice"] = advice(chip, res["free_hit"], gw)
    print(text(res))
    if "--json" in sys.argv:
        with open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8") as fh:
            json.dump(res, fh, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
