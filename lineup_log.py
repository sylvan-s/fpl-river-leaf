#!/usr/bin/env python3
"""Do predicted line-ups know something the model does not? (1 Jan 2027)

Reads two predicted line-up pages before each deadline, keeps them beside the
model's own start rates at that moment, and after the gameweek scores both on
who started. The question is narrow: when a site leaves out a player the model
expects to start, is the site right?

PRIVATE. The line-ups are the sites' work and this repo is public, so they stay
in STATE_DIR (~/.fpl-mcp) on the VM. Only our own accuracy counts leave it, as
docs/data/lineup_scores.json. Never commit line-ups or print them in a job log.
The sites' terms restrict automated reading; Sylvan decided on 1 Jan 2027 to use
them privately, for his own team. So: two reads per site per gameweek, an honest
User-Agent, and a refusal (4xx) ends that site for the gameweek. Never work
around a block.

WHEN. vm_runner.py --sync calls this every 15 minutes. It reads in the WINDOWS
below and is otherwise idle. The last read before the deadline is the one scored.

WHO. A club counts only when the page shows its match for this gameweek and all
eleven names were matched to FPL players: one unknown name would make a starter
look left out.

Standard library only: the cron may not use the server's Python.

Run:  python3 lineup_log.py            read if due, then score if a gameweek ended
      python3 lineup_log.py --check    read now, print counts, store nothing
      python3 lineup_log.py --current  what the VM sends: counts and read status
      python3 lineup_log.py --store F  put the VM's counts from F in docs/data (GitHub job)
"""
import contextlib
import html
import io
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STATE_DIR = os.environ.get("FPL_RUNNER_STATE") or os.path.expanduser("~/.fpl-mcp")
LOG = os.path.join(STATE_DIR, "lineup_log.jsonl")
SCORES = os.path.join(STATE_DIR, "lineup_scores.json")
API = "https://fantasy.premierleague.com/api/"
AGENT = "fpl-lineup-log/1.0 (personal, non-commercial)"
WINDOWS = (("early", 26, 4), ("late", 2, 0))     # hours before the deadline: from, to
MAX_TRIES = 3                                    # per site and window
SURE = 0.7                                       # score_misses.SURE
MIN_VERDICT = 30                                 # sure starters a site left out


# ---- reading the pages -------------------------------------------------------

def parse_ffs(page):
    """[(club code, opponent text, [(name, FPL photo code)])]"""
    out = []
    for block in re.split(r'<li class="team-news-item"', page)[1:]:
        club = re.search(r'data-team-code="(\w+)"', block)
        match = re.search(r"Next Match:</strong>\s*([^<]+?)\s*\([HA]\)", block)
        start = block.find("scout-picks-pitch")
        if not club or not match or start < 0:
            continue
        men = re.findall(r'<li(\s+class="[^"]*")?\s+title="([^"]+)"\s*>\s*<img\s+src="[^"]*?/(\d+)\.png', block[start:])
        out.append((club.group(1).upper(), html.unescape(match.group(1)),
                    [(html.unescape(n), int(c)) for cls, n, c in men if "reserve" not in cls]))
    return out


def parse_rotowire(page):
    """The same; RotoWire gives full names and no code."""
    out = []
    for box in re.split(r'<div class="lineup is-soccer', page)[1:]:
        clubs = re.findall(r'lineup__abbr">\s*(\w+)', box)
        sides = re.split(r'<ul class="lineup__list ', box)[1:]
        if len(clubs) != 2 or len(sides) != 2:
            continue
        for i, side in enumerate(sides):
            eleven = side.split('lineup__title')[0]          # injuries follow the title
            out.append((clubs[i], clubs[1 - i],
                        [(html.unescape(n), None) for n in re.findall(r'<a title="([^"]+)"', eleven)]))
    return out


SITES = {
    "Fantasy Football Scout": ("https://www.fantasyfootballscout.co.uk/team-news", parse_ffs),
    "RotoWire": ("https://www.rotowire.com/soccer/lineups.php", parse_rotowire),
}


# ---- matching ----------------------------------------------------------------

def fold(s):
    s = s.translate(str.maketrans({"ø": "o", "Ø": "O", "ł": "l", "đ": "d", "ð": "d", "ß": "ss", "æ": "ae", "ı": "i"}))
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))
    return re.sub(r"[^a-z ]", "", s.lower().replace("-", " ")).split()


def find(name, code, squad):
    """The one FPL player in this club's squad it can be, or None."""
    if code is not None:
        return next((e["id"] for e in squad if e["code"] == code), None)
    exact = [e["id"] for e in squad if fold(e["web_name"]) == fold(name)]
    if len(exact) == 1:                      # "Gabriel", at a club with three of them
        return exact[0]
    want = set(fold(name))
    full = {e["id"]: set(fold(f"{e['first_name']} {e['second_name']} {e['web_name']}")) for e in squad}
    hits = [i for i, words in full.items() if want <= words]
    if len(hits) != 1:                       # a nickname or a dropped name: surname, alone
        last = fold(name)[-1:]
        hits = [i for i, words in full.items() if last and last[0] in words]
    return hits[0] if len(hits) == 1 else None


def resolve(parsed, boot, fixtures, gw):
    """({club: [element ids]}, {club: why not}) for clubs that count."""
    codes = {t["id"]: t["short_name"] for t in boot["teams"]}
    names = {t["name"].lower(): t["short_name"] for t in boot["teams"]}
    opponents = {}
    for f in fixtures:
        if f.get("event") == gw:
            a, b = codes[f["team_h"]], codes[f["team_a"]]
            opponents.setdefault(a, []).append(b)
            opponents.setdefault(b, []).append(a)
    good, bad = {}, {}
    for club, rival, men in parsed:
        club, rival = ALIASES.get(club, club), _club(rival, names)
        if club in good:
            continue                                 # a later match further down the page
        rivals = opponents.get(club, [])
        if len(rivals) != 1:
            bad[club] = "no single match this gameweek"
        elif rival != rivals[0]:
            bad.setdefault(club, "the page shows another match")
        elif len(men) != 11:
            bad[club] = f"{len(men)} names"
        else:
            squad = [e for e in boot["elements"] if codes[e["team"]] == club]
            ids = [find(n, c, squad) for n, c in men]
            if None in ids or len(set(ids)) != 11:
                bad[club] = f"{11 - len(set(ids) - {None})} unmatched"
            else:
                good[club] = ids
    return good, {c: why for c, why in bad.items() if c not in good}


ALIASES = {"NOT": "NFO", "manchester united": "MUN", "manchester city": "MCI",
           "tottenham hotspur": "TOT", "nottingham forest": "NFO"}


def _club(text, names):
    """FPL's short code for a club written as a code or a full name."""
    if text in ALIASES or text.lower() in ALIASES:
        return ALIASES.get(text) or ALIASES[text.lower()]
    full = text.lower()
    return next((code for name, code in names.items() if full == name or full.startswith(name + " ")), text)


# ---- when to read ------------------------------------------------------------

def due(boot, log, now):
    """(gameweek, window, [sites still to read]) or None."""
    ev = next((e for e in boot["events"] if e["is_next"]), None)
    if ev is None:
        return None
    hours = (_time(ev["deadline_time"]) - now).total_seconds() / 3600
    window = next((n for n, a, b in WINDOWS if b < hours <= a), None)
    if window is None:
        return None
    sites = []
    for site in SITES:
        rows = [r for r in log if r.get("gw") == ev["id"] and r["site"] == site]
        here = [r for r in rows if r["window"] == window]
        if not any(r.get("refused") for r in rows) and not any("clubs" in r for r in here) \
                and len(here) < MAX_TRIES:
            sites.append(site)
    return (ev["id"], window, sites) if sites else None


def _time(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def read_site(site, boot, fixtures, gw):
    """{"clubs", "left_out"}, or {"error"} with "refused" when the site said no."""
    url, parse = SITES[site]
    try:
        page = _get(url).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}", "refused": 400 <= e.code < 500}
    except OSError as e:
        return {"error": str(e)[:120]}
    good, bad = resolve(parse(page), boot, fixtures, gw)
    if not good:
        return {"error": "no usable line-ups: has the page changed?"}
    return {"clubs": good, "not_counted": bad}


def model_rates():
    """{element id: start rate} now: flags and doubtful cuts in, our news out."""
    import build_squad as bs
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        pool = bs.load(intel=False, estimator="shrunk", newcomers=True)
    return {str(r["pid"]): round(r["stp"], 3) for r in pool if r["ok"] and r["stp"] >= 0.5}


# ---- scoring -----------------------------------------------------------------

def final_reads(log, gw):
    """{site: last good read of that gameweek}"""
    return {r["site"]: r for r in log if r.get("gw") == gw and "clubs" in r}


def cases(log, gw, boot, started):
    """{site: [(model rate, named by the site, started)]} for players the model rated."""
    club = {str(e["id"]): t["short_name"] for e in boot["elements"] for t in boot["teams"] if t["id"] == e["team"]}
    out = {}
    for site, r in final_reads(log, gw).items():
        named = {str(i) for ids in r["clubs"].values() for i in ids}
        out[site] = [(rate, pid in named, pid in started) for pid, rate in r["model"].items()
                     if club.get(pid) in r["clubs"]]
    return out


def count(rows):
    sure = [r for r in rows if r[0] >= SURE]
    out = [r for r in sure if not r[1]]                      # the site left him out
    missed = [r for r in sure if not r[2]]
    caught = [r for r in out if not r[2]]
    return {"sure_starters": len(sure), "did_not_start": len(missed),
            "left_out_by_site": len(out), "left_out_and_did_not_start": len(caught)}


def verdict(c):
    if c["left_out_by_site"] < MIN_VERDICT:
        return f"too early ({c['left_out_by_site']} of {MIN_VERDICT} players left out)"
    right = c["left_out_and_did_not_start"] / c["left_out_by_site"]
    return (f"{'useful' if right > 0.5 else 'not useful'}: right {right:.0%} of the time when it left out "
            f"an expected starter")


def score(log, boot, live):
    """Counts only. This is what gets published, so no names and no line-ups."""
    rows = {}
    for gw in sorted(live):
        for site, found in cases(log, gw, boot, live[gw]).items():
            rows.setdefault(site, {})[gw] = found
    sites = {}
    for site, by_gw in rows.items():
        total = count([r for found in by_gw.values() for r in found])
        sites[site] = {**total, "gameweeks": sorted(by_gw), "verdict": verdict(total)}
    return {"sure": SURE, "sites": sites}


# ---- running -----------------------------------------------------------------

def _get(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read()


def _api(path):
    return json.loads(_get(API + path))


def read_log():
    try:
        with open(LOG, encoding="utf-8") as fh:
            return [json.loads(l) for l in fh if l.strip()]
    except OSError:
        return []


def last_reads(log):
    """{site: how its latest read went}. Counts only, so a block is seen the same
    day and not when the scores stay empty."""
    return {r["site"]: {"gw": r["gw"], "window": r["window"], "clubs": len(r.get("clubs", {})),
                        "result": "read" if "clubs" in r else "refused" if r.get("refused") else "failed"}
            for r in log}


def current():
    """What vm_runner's log-sync route sends, or None before the first read."""
    reads = last_reads(read_log())
    return {"sites": (scores() or {}).get("sites", {}), "last_read": reads} if reads else None


def scores():
    """The stored scores, or None before there are any."""
    try:
        with open(SCORES, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def store(payload, path=os.path.join(HERE, "docs", "data", "lineup_scores.json")):
    """The VM's counts into the repo. Rebuilt field by field, so nothing but
    numbers, gameweeks and our own verdict can reach a public file."""
    got = payload.get("lineup_scores")
    if not got:
        return None
    keys = ("sure_starters", "did_not_start", "left_out_by_site", "left_out_and_did_not_start")
    sites = {}
    for site in SITES:
        if site in got["sites"]:
            c = {k: int(got["sites"][site][k]) for k in keys}
            sites[site] = {**c, "gameweeks": [int(g) for g in got["sites"][site]["gameweeks"]],
                           "verdict": verdict(c)}
    reads = {}
    for site in SITES:
        r = got.get("last_read", {}).get(site)
        if r:
            reads[site] = {"gw": int(r["gw"]), "clubs": int(r["clubs"]),
                           "window": "late" if r["window"] == "late" else "early",
                           "result": r["result"] if r["result"] in ("read", "refused") else "failed"}
    text = json.dumps({"sure": SURE, "last_read": reads, "sites": sites}, indent=1) + "\n"
    try:
        with open(path, encoding="utf-8") as fh:
            if fh.read() == text:
                return None
    except OSError:
        pass
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(text)
    return "line-up scores updated"


def main():
    if "--current" in sys.argv:
        print(json.dumps(current()))
        return
    if "--store" in sys.argv:
        with open(sys.argv[sys.argv.index("--store") + 1], encoding="utf-8") as fh:
            said = store(json.load(fh))
        if said:
            print(said)
        return
    now = datetime.now(timezone.utc)
    boot, log = _api("bootstrap-static/"), read_log()
    if "--check" in sys.argv:
        gw = next(e["id"] for e in boot["events"] if e["is_next"])
        fixtures = _api("fixtures/")
        for site in SITES:
            r = read_site(site, boot, fixtures, gw)
            print(f"GW{gw} {site}: {r.get('error') or str(len(r['clubs'])) + ' clubs'}"
                  f"{'; not counted: ' + str(r['not_counted']) if r.get('not_counted') else ''}")
        return
    todo = due(boot, log, now)
    if todo:
        gw, window, sites = todo
        os.makedirs(STATE_DIR, exist_ok=True)
        fixtures, model = _api("fixtures/"), model_rates()
        for site in sites:
            row = {"gw": gw, "window": window, "site": site, "at": now.isoformat(timespec="seconds"),
                   **read_site(site, boot, fixtures, gw)}
            if "clubs" in row:
                row["model"] = model
            with open(LOG, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            print(f"GW{gw} {window} {site}: {row.get('error') or str(len(row['clubs'])) + ' clubs'}")
    done = {e["id"] for e in boot["events"] if e["finished"] and e["data_checked"]}
    ready = sorted(done & {r["gw"] for r in log if "clubs" in r})
    have = scores() or {}
    if ready and ready != have.get("through"):
        live = {g: {str(e["id"]) for e in _api(f"event/{g}/live/")["elements"]
                    if (e["stats"].get("starts") or 0) > 0} for g in ready}
        result = {"through": ready, **score(log, boot, live)}
        with open(SCORES + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=1)
        os.replace(SCORES + ".tmp", SCORES)
        print(f"scored through GW{ready[-1]}")


if __name__ == "__main__":
    main()
