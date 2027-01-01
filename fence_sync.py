#!/usr/bin/env python3
"""Write the rows Sylvan has ticked on Trello into ROLE_INTEL.md (1 Jan 2027).

Replaces the Friday review's write step, which needed his Mac. A tick is the
approval, and the VM's optimiser already applies ticked rows live
(trello_quarantine.py). This puts the same rows in the `adjustments` fence, so the
dashboard, captaincy_odds and offline runs use them too.

The VM reads the board (it holds the Trello key) and sends the ticked rows with the
log sync; .github/workflows/vm-log-sync.yml runs this on them.

RULES
  - Only rows covering the NEXT gameweek are in the fence: the fence has no expiry
    of its own, so a row joins when its window opens and leaves when it closes, or
    when he unticks it.
  - Only rows this script wrote (marked MARK) are ever changed or removed. A row
    written by hand stays, and wins over a tick for the same player and field.
  - The payload comes over the network, so every row is re-checked against the text
    he ticked. One bad row and nothing is written.
  - Board unread is not the same as nothing ticked: then the fence is left alone.

Run:  python3 fence_sync.py delta.json
"""
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

import intel_adjust as ia
import trello_quarantine as tq

MARK = "Ticked by Sylvan on Trello:"
BOOT = "https://fantasy.premierleague.com/api/bootstrap-static/"
_URL = re.compile(r"https://trello\.com/c/[A-Za-z0-9]+")
_FENCE = re.compile(rf"(```{ia.FENCE}\n)(.*?)(```)", re.S)


def next_gw():
    req = urllib.request.Request(BOOT, headers={"User-Agent": "fpl-fence-sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        events = json.loads(resp.read().decode("utf-8"))["events"]
    return next((e["id"] for e in events if e["is_next"]), None)


def checked(row):
    """The fence fields for one row from the VM, re-derived from the ticked text."""
    e, why = tq.parse_item(str(row["raw"]), ia.MULT_FIELDS, ia.SET_FIELDS)
    if e is None or e["action"] != "set":
        raise ValueError(f"not a row that can be written ({why}): {str(row['raw'])[:80]!r}")
    name, url = str(row["player"]), str(row["card_url"])
    if re.search(r"[|`\r\n]", name) or not tq.name_matches(e["item_player"], name):
        raise ValueError(f"{name[:40]!r} is not the player ticked: {e['item_player'][:40]!r}")
    if not _URL.fullmatch(url):
        raise ValueError(f"not a Trello card link: {url[:60]!r}")
    return dict(player=name, team=e["team"], field=e["field"], op=e["op"],
                value=f"{e['value']:g}", gws=e["gws_raw"], window=e["gws"], url=url)


def _parts(line):
    return [p.strip() for p in line.split("|")]


def _key(parts):
    return tuple(parts[:3])


def sync(text, rows, gw, today):
    """(new ROLE_INTEL.md text, changes). Pure."""
    m = _FENCE.search(text)
    if not m:
        raise ValueError(f"ROLE_INTEL.md has no `{ia.FENCE}` block")
    lines = m[2].splitlines()
    ours = {_key(_parts(l)): l for l in lines if MARK in l}
    by_hand = [l for l in lines if MARK not in l]
    hand_keys = {_key(_parts(l)) for l in by_hand if l.strip() and not l.strip().startswith("#")}

    want, changes = {}, []
    for r in map(checked, rows):
        if r["window"] and not r["window"][0] <= gw <= r["window"][1]:
            continue
        key = (r["player"], r["team"], r["field"])
        if key in hand_keys:
            changes.append(f"left alone: {r['player']} ({r['team']}) {r['field']}, a row written by hand is there")
            continue
        fields = [*key, r["op"], r["value"], r["gws"], "ticked"]
        old = ours.get(key)
        same = old and _parts(old)[:7] == fields and old.endswith(r["url"])
        want[key] = old if same else " | ".join([*fields, today, f"{MARK} {r['url']}"])
        if not same:
            changes.append(f"{'changed' if old else 'added'}: {r['player']} ({r['team']}) "
                           f"{r['field']} {r['op']} {r['value']}, GWs {r['gws']}")
    changes += [f"removed: {k[0]} ({k[1]}) {k[2]}, unticked or its weeks are over"
                for k in ours if k not in want]
    body = "".join(l + "\n" for l in by_hand + list(want.values()))
    return text[:m.start(2)] + body + text[m.end(2):], changes


def main(path, role_intel=ia.ROLE_INTEL):
    with open(path, encoding="utf-8") as fh:
        sent = json.load(fh).get("decisions")
    if sent is None:
        print("fence: the VM sent no ticked rows (Trello unread there, or its service predates this)")
        return 0
    for w in sent["warnings"]:
        print(f"::warning::{' '.join(str(w).split())[:300]}")
    gw = next_gw()
    if gw is None:
        print("fence: no next gameweek, left alone")
        return 0
    with open(role_intel, encoding="utf-8") as fh:
        text = fh.read()
    new, changes = sync(text, sent["rows"], gw, datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    if new != text:
        ia.parse_fence(new)                     # exits on a row the model would refuse
        with open(role_intel, "w", encoding="utf-8") as fh:
            fh.write(new)
    for c in changes:
        print(f"fence {c}")
    if not changes:
        print("fence: nothing to change")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1]))
    except Exception as e:
        sys.exit(f"fence_sync: refused, nothing written: {e}")
