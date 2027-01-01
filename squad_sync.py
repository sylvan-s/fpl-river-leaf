#!/usr/bin/env python3
"""Keep squad.json in step with the team FPL really has (1 Jan 2027).

Moves made on the FPL site were often not logged, and every pick is worked out from
squad.json. FPL publishes a team once its deadline passes, so after each one this
reads the public picks, transfers and chips and corrects squad.json: the fifteen,
line-up, bench order, captain, vice, bank, prices paid and chips played. When
something differs it also adds a short entry to TEAM_CHANGE_LOG.md.

A move made for the NEXT gameweek is invisible until that deadline, so logging one
by hand still matters. This never overwrites it:
  - squad.json already set to a later gameweek than the last locked one: left alone;
  - squad.json edited after the last deadline and not matching it: left alone, with
    a warning, because the edit is probably a move for the next gameweek;
  - each gameweek is synced once (`synced_gw`), so later edits stand.

After a Free Hit the squad he owns is the gameweek before's. The result must pass
squad_state.validate() or nothing is written. Reasons are never invented: a new
player's `selected_on` says it was logged automatically.

Run:  python3 squad_sync.py            (.github/workflows/squad-sync.yml, hourly)
      python3 squad_sync.py --dry-run  show what would change, write nothing
"""
import copy
import json
import os
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

import squad_state as ss

ENTRY = 1041614
API = "https://fantasy.premierleague.com/api/"
LOG = os.path.join(ss.HERE, "TEAM_CHANGE_LOG.md")
POS = {1: "GKP", 2: "DEF", 3: "MID", 4: "FWD"}
CHIP = {"wildcard": "wildcard", "freehit": "freehit", "bboost": "benchboost", "3xc": "triplecaptain"}
LABEL = {"wildcard": "Wildcard", "freehit": "Free Hit", "bboost": "Bench Boost", "3xc": "Triple Captain"}


def get(path):
    req = urllib.request.Request(API + path, headers={"User-Agent": "fpl-squad-sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def pool_names(ids):
    """{element id: the optimiser's name for him}. It calls a newcomer who shares a
    surname "Henderson (CHE)", and squad.json must use the same name."""
    import build_squad as bs
    return {int(r["pid"]): r["name"] for r in bs.load(intel=False, exclude_contaminated=False)
            if r.get("pid") is not None and int(r["pid"]) in ids}


def when(iso):
    return datetime.fromisoformat(iso.replace("Z", "+00:00"))


def order(picks):
    """Element ids in the order he set. FPL swaps them once substitutes come on."""
    slot = {p["element"]: p["position"] for p in picks["picks"]}
    for s in picks.get("automatic_subs") or []:
        a, b = s["element_in"], s["element_out"]
        slot[a], slot[b] = slot[b], slot[a]
    return sorted(slot, key=slot.get)


def plan(raw, boot, locked, picks, transfers, chips, names=pool_names):
    """(new squad.json, changes, note). new is None when nothing should be written.

    picks: the picks he OWNS after gameweek `locked` (not a Free Hit's).
    """
    deadline = next(e["deadline_time"] for e in boot["events"] if e["id"] == locked)
    if raw.get("synced_gw", 0) >= locked:
        return None, [], f"GW{locked} already synced"
    if (raw.get("gameweek") or 0) > locked:
        return None, [], f"squad.json is already set for GW{raw['gameweek']}; GW{locked} left alone"

    els = {e["id"]: e for e in boot["elements"]}
    clubs = {t["id"]: t["short_name"] for t in boot["teams"]}
    ids = order(picks)
    bare = lambda n: re.sub(r" \([A-Z]{3}\)$", "", n)
    old = {}                                        # element id -> his squad.json row
    for p in raw["squad"]:
        same = [i for i in ids if els[i]["web_name"] == bare(p["name"])]
        hit = [i for i in same if clubs[els[i]["team"]] == p["team"]] or (same if len(same) == 1 else [])
        if hit:
            old[hit[0]] = p
    new_ids = [i for i in ids if i not in old]
    named = names(set(new_ids)) if new_ids else {}

    fh = {c["event"] for c in chips if c["name"] == "freehit"}
    bought = {}                                     # latest purchase that lasted
    for t in sorted(transfers, key=lambda t: t["time"]):
        if t["event"] <= locked and t["event"] not in fh:
            bought[t["element_in"]] = t
    gone = [p for p in raw["squad"] if p not in old.values()]

    def came_from(i):
        """The player he really replaced: follow A -> B -> C back to A."""
        seen = set()
        while i in bought and i not in seen:
            seen.add(i)
            i = bought[i]["element_out"]
            if any(bare(p["name"]) == els[i]["web_name"] for p in gone):
                return i
        return None

    wc = {c["event"] for c in chips if c["name"] == "wildcard"}
    out = copy.deepcopy(raw)
    rows, changes = [], []
    for n, i in enumerate(ids):
        e, t = els[i], bought.get(i)
        row = copy.deepcopy(old.get(i)) or {"name": named.get(i, e["web_name"])}
        row.update(pos=POS[e["element_type"]], team=clubs[e["team"]])
        if t:
            row["price"] = row["bought_for"] = t["element_in_cost"] / 10
        elif i in new_ids:
            row["price"] = row["bought_for"] = e["now_cost"] / 10
        row["role"] = "XI" if n < 11 else "BENCH"
        if i in new_ids:
            src = came_from(i)
            sold = next((x["element_out_cost"] for x in reversed(sorted(transfers, key=lambda t: t["time"]))
                         if x["element_out"] == src and x["event"] not in fh), None) if src else None
            move = (f"{els[src]['web_name']} -> {row['name']}" if src else f"{row['name']} in")
            how = (f"GW{t['event']}" + (" Wildcard" if t["event"] in wc else "")) if t else f"by GW{locked}"
            row["selected_on"] = f"Logged automatically from FPL: {move}, {how}. Reason not recorded."
            changes.append(f"{move} ({how}), bought £{row['price']:.1f}m"
                           + (f", sold £{sold / 10:.1f}m" if sold is not None else ""))
        rows.append(row)
    k = 0
    for r in rows:
        if r["role"] == "XI":
            r["bench_order"] = None
        elif r["pos"] == "GKP":
            r["bench_order"] = 0
        else:
            k += 1
            r["bench_order"] = k
    name = lambda flag: rows[ids.index(next(p["element"] for p in picks["picks"] if p[flag]))]["name"]
    xi = [r["pos"] for r in rows if r["role"] == "XI"]
    out.update(captain=name("is_captain"), vice=name("is_vice_captain"),
               bank=picks["entry_history"]["bank"] / 10,
               formation="-".join(str(xi.count(p)) for p in ("DEF", "MID", "FWD")),
               squad_value=round(sum(r["price"] for r in rows), 1))
    now = {r["name"]: r for r in rows}              # keep the file's own order
    kept = [now.pop(p["name"]) for p in raw["squad"] if p["name"] in now]
    out["squad"] = kept + list(now.values())

    was = {p["name"]: (p["role"], p.get("bench_order")) for p in raw["squad"]}
    moved = [r["name"] for r in out["squad"] if r["name"] in was and was[r["name"]] != (r["role"], r["bench_order"])]
    for key, label in (("captain", "Captain"), ("vice", "Vice")):
        if raw.get(key) != out[key]:
            changes.append(f"{label} {raw.get(key)} -> {out[key]}")
    if moved or raw.get("formation") != out["formation"]:
        role = {r["name"]: r["role"] for r in out["squad"]}
        up = [n for n in moved if role[n] == "XI" and was[n][0] != "XI"]
        down = [n for n in moved if role[n] != "XI" and was[n][0] == "XI"]
        parts = ([f"{', '.join(up)} in"] if up else []) + ([f"{', '.join(down)} to the bench"] if down else [])
        changes.append(f"Line-up {out['formation']}: {', '.join(parts)}" if parts
                       else "Bench order changed" if moved else f"Formation {out['formation']}")
    if abs(raw["bank"] - out["bank"]) > .001:
        changes.append(f"Bank £{raw['bank']:.1f}m -> £{out['bank']:.1f}m")
    paid = {p["name"]: p["bought_for"] for p in raw["squad"]}
    for r in out["squad"]:
        if r["name"] in paid and abs(paid[r["name"]] - r["bought_for"]) > .001:
            changes.append(f"Price paid for {r['name']} £{paid[r['name']]:.1f}m -> £{r['bought_for']:.1f}m")
    for c in chips:
        slot = "set1" if c["event"] <= 19 else "set2"
        played = f"played GW{c['event']}"
        if c["event"] <= locked and out["chips"][slot].get(CHIP[c["name"]]) != played:
            out["chips"][slot][CHIP[c["name"]]] = played
            changes.append(f"{LABEL[c['name']]} played GW{c['event']}")

    if changes and when(raw["updated_utc"]) > when(deadline):
        return None, changes, (f"squad.json was edited after the GW{locked} deadline and does not match it; "
                               f"left alone, as that is probably a move for GW{locked + 1}")
    out["synced_gw"] = locked
    if changes:
        out["gameweek"] = locked
        out["updated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        out["as_at_note"] = (f"Synced automatically from FPL after the GW{locked} deadline: "
                             + "; ".join(changes) + ".")
    ss.validate(ss.SquadState(out))
    return out, changes, f"GW{locked} synced, {len(changes)} change(s)"


def log_entry(raw, changes, locked, free_hit, today):
    st = ss.SquadState(raw)
    mark = lambda p: p["name"] + (" (C)" if p["name"] == st.captain else " (V)" if p["name"] == st.vice else "")
    lines = [f"## CURRENT STATE — as at {today} (GW{locked} locked, logged automatically from FPL)", "",
             f"**Formation:** {st.formation} · **Bank:** £{st.bank:.1f}m · **Captain {st.captain} · Vice {st.vice}**", ""]
    if free_hit:
        lines += [f"Free Hit played in GW{locked}. Its squad lasted that gameweek only; this is the one that came back.", ""]
    lines += [f"- {c}" for c in changes]
    lines += ["", "**XI:** " + " · ".join(mark(p) for p in st.xi) + ". **Bench:** "
              + ", ".join(p["name"] for p in st.bench) + ".", "",
              "Written by `squad_sync.py`. It records what changed, not why.", "", "---", ""]
    return "\n".join(lines)


def add_to_log(text, entry):
    """New entry on top; the one it replaces is marked superseded."""
    at = text.index("## CURRENT STATE")
    head, rest = text[:at], text[at:]
    first, _, tail = rest.partition("\n")
    if "superseded" not in first and first.endswith(")"):
        first = first[:-1] + "; superseded above)"
    return head + entry + "\n" + first + "\n" + tail


def main():
    boot = get("bootstrap-static/")
    now = datetime.now(timezone.utc)
    locked = max((e["id"] for e in boot["events"] if when(e["deadline_time"]) < now), default=None)
    with open(ss.PATH, encoding="utf-8") as fh:
        raw = json.load(fh)
    if locked is None or raw.get("synced_gw", 0) >= locked:
        print(f"Nothing to do: GW{locked} already synced.")
        return
    try:
        picks = get(f"entry/{ENTRY}/event/{locked}/picks/")
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        print(f"GW{locked} picks are not published yet.")
        return
    free_hit = picks.get("active_chip") == "freehit" and locked > 1
    if free_hit:
        picks = get(f"entry/{ENTRY}/event/{locked - 1}/picks/")
    new, changes, note = plan(raw, boot, locked, picks, get(f"entry/{ENTRY}/transfers/"),
                              get(f"entry/{ENTRY}/history/")["chips"])
    print(note + "".join(f"\n  - {c}" for c in changes))
    if new is None:
        if changes:
            print("::warning::" + note)
        return
    if "--dry-run" in sys.argv:
        return
    if changes:
        with open(LOG, encoding="utf-8") as fh:
            text = add_to_log(fh.read(), log_entry(new, changes, locked, free_hit, now.strftime("%a %-d %b %Y")))
        with open(LOG, "w", encoding="utf-8") as fh:
            fh.write(text)
    with open(ss.PATH, "w", encoding="utf-8") as fh:
        json.dump(new, fh, indent=1, ensure_ascii=False)
        fh.write("\n")


if __name__ == "__main__":
    main()
