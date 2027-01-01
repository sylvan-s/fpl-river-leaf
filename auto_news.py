#!/usr/bin/env python3
"""Firm team news that applies without a tick (1 Jan 2027).

A manager saying "he's out" usually beats FPL's flag by hours. Waiting for a
tick meant it never reached a pick, so these rows apply as soon as they are on
the board. They live on a checklist named "Auto news - tick to veto", on a card
in "Live in model" or "Quarantined decisions", one item each:

    Saka | ARS | out | GW 19 | Arsenal.com | https://www.arsenal.com/...

LIMITS, enforced here because the rows are written by an agent reading the web:
  - Two outcomes, `out` and `rested`. The start rate for each is fixed below and
    never read from the card: agents' own percentages scored worse than the model.
  - It can only LOWER a start rate, for one named gameweek, the next one. After
    the deadline it stops counting without anyone removing it.
  - A named source and an https link, or it is refused.
  - At most MAX_ACTIVE at once, in board order.
  - A start rate set by hand (ROLE_INTEL.md or a ticked row) wins.
  - Ticking an item VETOES it. This is the opposite of a Decisions checklist.
  - score_intel_rules.py switches the whole thing off if it does worse than the
    model it overrides (docs/data/intel_rule_scores.json, news.switched_off).

WHERE IT RUNS. Wherever the Trello overlay does (--quarantine, the VM default).
build_squad.py reads only the current state. news_log.jsonl is the history the
scoring needs: the VM reports its rows, .github/workflows/vm-log-sync.yml stores
them. The VM must not write that file itself - a log ahead of origin makes
vm_runner.repo_sync() refuse every tool until it is pushed.

LATE LOGGING. GitHub runs that workflow hours apart, so a row added just before a
deadline is often logged after it. A Trello item's id holds the time it was made,
so the first log line for an item carries it as added_utc and latest() goes by
that. Two cases keep the logged time: an item already in the log (it was edited,
and its id still shows the old time), and one first seen vetoed.

Run:  python3 auto_news.py                     the rows on the board now
      python3 auto_news.py --current           the same as JSON (the VM route)
      python3 auto_news.py --merge delta.json  store changes (the workflow)
"""
import json
import os
import re
import sys
from datetime import datetime, timezone

import trello_quarantine as tq

NEWS_STP = {"out": 0.05, "rested": 0.25}     # estimates until there are results
MAX_ACTIVE = 5
PREFIX = "auto news"
LOG = os.path.join(tq.HERE, "news_log.jsonl")
SCORES = os.path.join(tq.HERE, "docs", "data", "intel_rule_scores.json")
FIELDS = ("gw", "player", "team", "kind", "source", "url")

_GW = re.compile(r"^GW\s*(\d{1,2})$", re.I)
_ITEM = re.compile(r"[0-9a-f]{24}")
_URL = re.compile(r"https://[^\s\])\"|]+")


def parse_item(text):
    """One checklist item -> (row, None) or (None, reason)."""
    parts = [p.strip() for p in " ".join(text.split()).split("|")]
    if len(parts) < 6:
        return None, "needs 'Player | TEAM | out or rested | GW n | source | https link'"
    player, team, kind, gw, source, url = parts[:6]
    m, link = _GW.match(gw), _URL.search(url)
    if not player or not re.fullmatch(r"[A-Z]{3}", team):
        return None, "player or three-letter club missing"
    if kind.lower() not in NEWS_STP:
        return None, f"outcome {kind!r} is not one of {sorted(NEWS_STP)}"
    if not m or not 1 <= int(m[1]) <= 38:
        return None, f"{gw!r} is not one gameweek, like 'GW 19'"
    if not source or "://" in source:
        return None, "no named source"
    if not link:
        return None, "no https link"
    return dict(gw=int(m[1]), player=player, team=team, kind=kind.lower(),
                source=source, url=link[0]), None


def parse_board(board):
    """Board dict -> (rows, warnings). Vetoed rows are returned, marked."""
    rows, warnings = [], []
    for lst in board.get("lists", []):
        if lst["name"].strip().lower() not in tq.LIST_NAMES:
            continue
        for card in lst["cards"]:
            for cl in card.get("checklists", []):
                if not cl["name"].strip().lower().startswith(PREFIX):
                    continue
                for it in cl["items"]:
                    if it["name"].strip().startswith("("):        # a note
                        continue
                    row, why = parse_item(it["name"])
                    if row is None:
                        warnings.append(f"NEWS REFUSED ({why}) on {card['url']}: {it['name'][:120]!r}")
                        continue
                    row.update(vetoed=bool(it["complete"]), card_url=card["url"], item=it.get("id"))
                    rows.append(row)
    return rows, warnings


def switched_off():
    """The scoring's reason for switching this off, or None."""
    try:
        with open(SCORES, encoding="utf-8") as fh:
            news = json.load(fh).get("news") or {}
    except (OSError, ValueError):
        return None
    return news.get("verdict", "switched off") if news.get("switched_off") else None


def select(rows, pool, gw):
    """({(pool name, team): row}, warnings) to apply to gameweek `gw`."""
    due = [dict(r, item_player=r["player"], field="stp", action="set", op="set",
                value=NEWS_STP[r["kind"]], gws=(gw, gw))
           for r in rows if r["gw"] == gw and not r["vetoed"]]
    warnings = [w.replace("QUARANTINE", "NEWS", 1) for w in tq.resolve(due, pool)]
    due = [r for r in due if r["resolved"]]
    for r in due[MAX_ACTIVE:]:
        warnings.append(f"NEWS REFUSED (limit of {MAX_ACTIVE} a gameweek): "
                        f"{r['player']} ({r['team']}) {r['kind']}")
    return {(r["player"], r["team"]): r for r in due[:MAX_ACTIVE]}, warnings


def install(ia, board):
    """Hand the board's rows to this run's intel_adjust. Returns a status line."""
    rows, warnings = parse_board(board)
    for w in warnings:
        print(f"  {w}", file=sys.stderr)
    off = switched_off()
    if off:
        ia.set_news([], select)
        line = f"AUTO NEWS IS SWITCHED OFF by its own scoring: {off}"
        print(f"  NEWS OFF - {line}", file=sys.stderr)
        return line
    ia.set_news(rows, select)
    vetoed = sum(r["vetoed"] for r in rows)
    return f"AUTO NEWS: {len(rows) - vetoed} row(s) on the board, {vetoed} vetoed"


# --------------------------------------------------------------- history
def _read_log(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return [json.loads(l) for l in fh if l.strip()]
    except OSError:
        return []


def _key(r):
    return r["gw"], r["player"], r["team"], r["kind"]


def added_utc(item):
    """When a Trello checklist item was made, from its id, or None."""
    if not _ITEM.fullmatch(str(item or "")):
        return None
    return datetime.fromtimestamp(int(item[:8], 16), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def latest(log, before=None):
    """{key: last row logged for it}, optionally only as things stood before a time."""
    out = {}
    for r in log:
        if before is None or r.get("added_utc", r["logged_utc"]) < before:
            out[_key(r)] = r
    return out


def changes(log, current, now):
    """Rows to append so the log's latest state matches `current`. A row that
    left the board is recorded as withdrawn, not forgotten."""
    have, seen, new = latest(log), set(), []
    known = {r["item"] for r in log if r.get("item")}
    for r in current:
        row = {f: r[f] for f in FIELDS}
        row["state"] = "vetoed" if r["vetoed"] else "active"
        if _key(row) in seen:
            continue
        seen.add(_key(row))
        old = have.get(_key(row))
        if old is None or any(old[f] != row[f] for f in (*FIELDS, "state")):
            item, made = r.get("item"), added_utc(r.get("item"))
            if made:
                row["item"] = item
                if old is None and item not in known and row["state"] == "active" and made <= now:
                    row["added_utc"] = made
            new.append(dict(row, logged_utc=now))
    for key, old in have.items():
        if key not in seen and old["state"] != "withdrawn":
            new.append({**{f: v for f, v in old.items() if f != "added_utc"},
                        "state": "withdrawn", "logged_utc": now})
    return new


def merge(payload, path=LOG, now=None):
    """Append what changed in the VM's `news`. Returns rows added. The payload
    comes over the network, so every row is re-checked with parse_item()."""
    current = payload.get("news")
    if current is None:            # Trello unread: unknown, which is not empty
        return 0
    checked = []
    for r in current:
        row, why = parse_item(" | ".join([str(r["player"]), str(r["team"]), str(r["kind"]),
                                          f"GW {r['gw']}", str(r["source"]), str(r["url"])]))
        if row is None:
            raise ValueError(f"bad news row: {why}")
        checked.append(dict(row, vetoed=r.get("vetoed") is True, item=r.get("item")))
    new = changes(_read_log(path), checked,
                  now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    if new:
        with open(path, "a", encoding="utf-8") as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in new)
    return len(new)


def main():
    if "--merge" in sys.argv:
        with open(sys.argv[sys.argv.index("--merge") + 1], encoding="utf-8") as fh:
            payload = json.load(fh)
        sent = payload.get("news")
        print("auto news: the VM sent none (Trello unread there, or its service predates this)"
              if sent is None else f"auto news: {len(sent)} row(s) on the board", file=sys.stderr)
        print(f"merged news_log.jsonl {merge(payload)}")
        return
    try:
        rows, warnings = parse_board(tq.fetch_board())
    except tq.QuarantineUnavailable as e:
        sys.exit(f"NEWS UNAVAILABLE: {e}")
    if "--current" in sys.argv:
        print(json.dumps([{**{f: r[f] for f in FIELDS}, "vetoed": r["vetoed"], "item": r["item"]}
                          for r in rows],
                         ensure_ascii=False))
        return
    print(f"AUTO NEWS {'SWITCHED OFF: ' + switched_off() if switched_off() else 'on'}")
    for r in rows:
        print(f"  {'VETOED ' if r['vetoed'] else ''}{r['player']} ({r['team']}) {r['kind']} "
              f"GW{r['gw']} - {r['source']} {r['url']}")
    for w in warnings:
        print(f"  {w}")


if __name__ == "__main__":
    main()
