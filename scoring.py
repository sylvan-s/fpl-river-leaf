#!/usr/bin/env python3
"""Canonical expected-points scoring — the single source of truth for
expected_points(), the DC-threshold estimator, the bonus-points shrinkage
that produces xbonus90, and (added 31 Aug 2026) the continuous-metric
shrinkage build_squad.py uses for xg90/xa90/xgi90/xgc90/cbit90/cbirt90/sv90 —
see estimate_k_priors()/shrink_rate() below and METHODOLOGY_ALTERNATIVES.md's
A0.2 "Phase 2" for why this shipped ahead of the original GW6 gate.

EXTRACTED 14 Aug 2026 (architecture review candidate #1). Before this, the
formula existed as four independently-written copies:

  - build_squad.py:expected_points()        (had xbonus90)
  - build_dashboard.py:expected_points()     (did NOT have xbonus90 — bug)
  - build_dashboard.py:expected_points_adj() (did NOT have xbonus90 — bug)
  - fixture_adjust.py:adjust()               (had xbonus90, delegated to
                                               build_squad for constants/
                                               p_threshold, but re-assembled
                                               the formula itself)

build_dashboard.py's own comment on the p_threshold delegation ("this file
used to hold a FOURTH copy of the step function, so the published dashboard
kept showing the superseded estimator") shows this exact class of bug
recurring. This module ends the copies: build_squad.py, build_dashboard.py
and fixture_adjust.py all import it now.

Pure functions only, plus one small piece of reference-data I/O
(dc_hit_rates.json, a static table checked into the repo) that every one of
the four copies was already doing independently. No sys.argv reads — every
behaviour switch (`empirical`) is an explicit parameter. Defaults match the
pipeline's long-standing defaults (empirical DC ON).

Deliberately NOT unified with fpl_research_mcp.py's `_estimate_k` — that one
is a more general Poisson-Gamma estimator (takes an `empirical_var`
override) shared by five live screen tools (xgi, cbit, goals...). The
bonus-specific estimator here solves a narrower problem and was already a
hand-maintained "local copy... because importing [the MCP module] would pull
in its whole server/tool surface for ~15 lines of arithmetic" — see
build_squad.py's prior docstring. Left fpl_research_mcp.py alone: unifying
it wasn't needed to fix the drift bug this extraction targets, and touching
a 3000-line live MCP server mid-season is a real behavioural risk for a
theoretical win. See the architecture review for the full reasoning.
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

POS = {1: "GKP", 2: "DEF", 3: "MID", 4: "FWD"}

# ---- scoring table (SELECTION_FRAMEWORK.md) ---------------------------------
GOAL   = {"GKP": 10, "DEF": 6, "MID": 5, "FWD": 4}
ASSIST = 3
CS     = {"GKP": 4, "DEF": 4, "MID": 1, "FWD": 0}
DC_PTS = 2
DC_THRESH_POS = {"GKP": 99.0, "DEF": 10.0, "MID": 12.0, "FWD": 12.0}
APPEARANCE = 2                   # 60+ minutes
SAVES_PER_POINT = 3
GC_PER_MINUS = 2                 # -1 per 2 goals conceded (GKP and DEF only)

# ---- deduction point values (not modelled in expected_points() - these are
# rare, largely unforecastable events, not something an xP model should
# pretend to predict at the individual level. Used only by
# actual_points_breakdown() below, against REAL results.) ---------------------
YELLOW_CARD = -1
RED_CARD = -3
OWN_GOAL = -2
PENALTY_MISS = -2

# ---- bonus (roadmap A1, added 12 Aug 2026) -----------------------------------
BONUS_DISPERSION = 1.0
CBI_HEAVY_THRESH = 6.0           # CBI(not CBIT)/90 above which a defender counts as "CBI-heavy"
CBI_HAIRCUT = 0.95               # UNSOURCED magnitude, bounded — see build_squad.py's prior note
TACKLE_BUMP = 1.05               # UNSOURCED magnitude, bounded — 2026/27 BPS change

# The three values estimate_k_bonus() returns when it could NOT fit k from
# variance (too few points, non-positive between-player variance, or a ratio
# outside [1,60]) rather than deriving it. Named once here so the "treat as
# unvalidated" check below and any downstream consumer (the squad page's
# scoring-route composition chart, ADR 0001) test the same three numbers
# instead of a second hand-copied tuple silently drifting from this one.
BONUS_FALLBACK_KS = (10.0, 40.0, 60.0)

# ---- empirical defensive-contribution hit rate (roadmap A4) -----------------
_DC_PATH = os.path.join(HERE, "dc_hit_rates.json")
_DC_RATES, _DC_DOC, _DC_WARNED = None, None, False
_PRIOR_CACHE = {}


def _dc_rates():
    global _DC_RATES, _DC_DOC
    if _DC_RATES is None:
        try:
            _DC_DOC = json.load(open(_DC_PATH, encoding="utf-8"))
            _DC_RATES = _DC_DOC["players"]
        except Exception:
            _DC_DOC, _DC_RATES = {}, {}
    return _DC_RATES


def _prior_at(pos, eff):
    """Positional mean hit rate AT this effective threshold, and shrinkage k.

    Recomputed per threshold because a fixture-scaled line moves the whole
    population, not just one player — shrinking toward a fixed prior would
    drag every scaled estimate back toward the unscaled world.
    """
    ck = (pos, round(eff, 3))
    if ck not in _PRIOR_CACHE:
        rs = [sum(1 for x in r["counts"] if x >= eff) / len(r["counts"])
              for r in _dc_rates().values()
              if r["pos"] == pos and r["apps"] >= 20]
        k = (_DC_DOC.get("priors", {}).get(pos, {}) or {}).get("k_pseudo_matches", 5.0)
        _PRIOR_CACHE[ck] = ((sum(rs) / len(rs)) if rs else 0.3, k)
    return _PRIOR_CACHE[ck]


def dc_key(r):
    """The dc_hit_rates.json key for a pool row.

    PRIOR club, not the live one. build_dc_rates.py keys that file on
    `web_name|<frozen 8 Aug snapshot club>` because the per-match counts in
    it ARE a prior-season record. Since 7 Sep 2026 build_squad.load() carries
    the LIVE club in r["team"] (a stale club is a wrong fixture run), so
    keying on r["team"] here would miss every player transferred after 8 Aug
    and silently drop him from the empirical hit rate to the parametric
    fallback — a quieter version of the bug that change fixed. Rows without
    `team_prior` (build_dashboard.py's pool, tests) fall back to r["team"],
    which for a non-mover is the same string anyway.
    """
    if r.get("newcomer"):
        # Old record discarded (build_squad.USE_NEWCOMERS). Some movers are in
        # that file under the NEW club, as they had signed before 8 Aug.
        return None
    return f'{r["name"]}|{r.get("team_prior") or r["team"]}'


def p_threshold_legacy(mean, thresh):
    """SUPERSEDED by the empirical hit rate. Kept for the GW10 comparison and
    for callers that explicitly pass empirical=False (what --legacy-dc now
    maps to, explicitly, rather than via an ambient sys.argv read).

    Measured against 2025/26 per-match counts this was wrong three ways: the
    0.80-1.00x band assumed 0.20 against an actual 0.41; the 1.30x band was
    unreachable and never fired; everyone above the line scored an identical
    0.55 while real hit rates inside that band ran 52%-70%. See
    METHODOLOGY_ALTERNATIVES.md A4.
    """
    if mean >= thresh * 1.30: return 0.75
    if mean >= thresh:        return 0.55
    if mean >= thresh * 0.80: return 0.20
    return 0.05


def p_threshold(mean, thresh, key=None, empirical=True):
    """P(clearing the DC line in a given match).

    empirical=True (the pipeline default): prefers the player's OBSERVED
    per-match hit rate, shrunk toward the positional prior — the award is a
    per-match threshold, so the hit rate is the quantity itself rather than
    an estimate of it. Falls back to the step function only where the player
    is absent from the archive, or where empirical=False is passed explicitly.
    """
    global _DC_WARNED
    if not empirical:
        return p_threshold_legacy(mean, thresh)
    rec = _dc_rates().get(key or "")
    if rec:
        # `mean` arrives already fixture-scaled by the caller, so recover the
        # scale and move the THRESHOLD by the inverse: P(X >= thresh/scale).
        scale = (mean / rec["mean_dc"]) if rec.get("mean_dc") else 1.0
        scale = min(max(scale, 0.5), 2.0)          # guard against a bad ratio
        eff = thresh / scale
        m, k = _prior_at(rec["pos"], eff)
        hits = sum(1 for x in rec["counts"] if x >= eff)
        return (hits + m * k) / (rec["apps"] + k)
    if not _DC_WARNED and not _dc_rates():
        _DC_WARNED = True
        print("  NOTE: dc_hit_rates.json not found — using the superseded "
              "p_threshold step function. Run build_dc_rates.py.", file=sys.stderr)
    return p_threshold_legacy(mean, thresh)


def estimate_k_bonus(samples):
    """Poisson-Gamma method of moments, for bonus-point shrinkage specifically.

    NOT the same function as fpl_research_mcp._estimate_k — see this module's
    docstring for why that one was left alone.
    """
    pts = [(r, n) for r, n in samples if n >= 3 and r >= 0]
    if len(pts) < 20:
        return 10.0
    rates = [r for r, _ in pts]
    m = sum(rates) / len(rates)
    if m <= 0:
        return 10.0
    total_var = sum((r - m) ** 2 for r in rates) / (len(rates) - 1)
    sampling_var = BONUS_DISPERSION * (sum(r / n for r, n in pts) / len(pts))
    between_var = total_var - sampling_var
    if between_var <= 1e-9:
        return 40.0
    return max(1.0, min(m / between_var, 60.0))


def bonus_shrinkage(players, teams, min_minutes=900):
    """{pid: xbonus90} for every min_minutes+ player, plus the estimated k.

    shrunk = (n90*raw + k*baseline) / (n90+k), baseline = team x position
    mean bonus90, falling back to position mean where the team+pos group is
    thin (<3 players).
    """
    rows = []
    for pid, p in players.items():
        m = p.get("minutes", 0) or 0
        if m < min_minutes:
            continue
        n90 = m / 90.0
        cbi = p.get("clearances_blocks_interceptions", 0) or 0
        rows.append(dict(
            pid=pid, pos=POS[p["element_type"]], team=teams.get(p.get("team"), "?"),
            n90=n90, raw=(p.get("bonus", 0) or 0) / n90, cbi90=cbi / n90))

    k = estimate_k_bonus([(r["raw"], r["n90"]) for r in rows])
    if k in BONUS_FALLBACK_KS:
        print(f"  NOTE: xbonus90 shrinkage k={k:.1f} is a fallback/clamp, not "
              f"derived from variance — treat xbonus90 as unvalidated until "
              f"this is investigated.", file=sys.stderr)

    def _mean(sel):
        vals = [x["raw"] for x in sel]
        return sum(vals) / len(vals) if vals else None

    out = {}
    for r in rows:
        same_team_pos = [x for x in rows if x["pos"] == r["pos"] and x["team"] == r["team"]]
        base = _mean(same_team_pos) if len(same_team_pos) >= 3 else None
        if base is None:
            base = _mean([x for x in rows if x["pos"] == r["pos"]]) or 0.0
        shrunk = (r["n90"] * r["raw"] + k * base) / (r["n90"] + k)
        mult = 1.0
        if r["pos"] == "DEF" and r["cbi90"] >= CBI_HEAVY_THRESH:
            mult = CBI_HAIRCUT
        elif r["pos"] in ("MID", "FWD"):
            mult = TACKLE_BUMP
        out[r["pid"]] = shrunk * mult
    return out, k


# ---- live bonus blend (re-fit 23 Nov 2026, GW12) -----------------------------
# bonus_shrinkage() above fits xbonus90 on the FROZEN 2025/26 snapshot only,
# and until this change nothing blended 2026/27 bonus into it - the shrunk
# estimator blended xg/xa/cbit/... but bonus stayed last season's all year.
# Found chasing B.Fernandes: prior xbonus90 1.11 (~11 bonus pts expected by
# GW11) against ~0-1 actual, which is most of his 47-vs-~72 points gap.
#
# The fix, both halves derived rather than chosen:
#  1. POSITION RESCALE replaces the unsourced CBI_HAIRCUT/TACKLE_BUMP guess
#     for the 2026/27 BPS rule change: the prior is multiplied by
#     (league live bonus/90 for that position) / (same players' prior
#     xbonus90), so a rule change that moves the whole position is measured,
#     not assumed. Clamped to [BONUS_RESCALE_MIN, BONUS_RESCALE_MAX].
#  2. SHRINK the rescaled prior toward each player's live bonus/90 with the
#     same Poisson-Gamma method of moments as the rate metrics, at
#     BONUS_POINT_DISPERSION.
#
# BONUS_POINT_DISPERSION = 2.0: median within-player Var/mean of per-match
# bonus across 210 players with 20+ 2025/26 appearances (mean 1.96). Not 1.0:
# bonus arrives in 1-3 point lumps, so it is a compound count. (The older
# BONUS_DISPERSION = 1.0 above fits a full-season prior where it matters
# far less; left alone, flagged.)
#
# Validation (2025/26, players with 5+ 90s prior / 3+ 90s target, n=172):
# prior = GW20-38 bonus/90, live = GW1-11, target = GW12-19, minutes-weighted
# MSE: fitted k 12.8 -> 0.1482 (best); k 10 0.1484; k 20 0.1496; k 5 0.1526;
# prior only 0.1661; live only 0.1901. Same-season test, so it carries no
# rule change - which is what step 1 is for. scratch script recorded in
# TEAM_CHANGE_LOG.md, 23 Nov 2026.
BONUS_POINT_DISPERSION = 2.0
BONUS_RESCALE_MIN, BONUS_RESCALE_MAX = 0.5, 1.5
BONUS_RESCALE_MIN_N90 = 3.0      # live 90s a player needs to count toward the rescale


def blend_live_bonus(rows, mode="shrunk"):
    """Blend each row's prior xbonus90 with its 2026/27 bonus/90.

    rows carry r["xbonus90"] (2025/26 prior) and r["_cur"] with "n90" and
    "bonus90" (live). mode "shrunk"/"positional": rescale + shrink; "raw":
    live rate outright above MIN_N90_RAW. Mutates rows: sets xbonus90 and
    keeps xbonus90_prior / xbonus90_live / xbonus_k for audit. Returns
    (k, {pos: rescale}) or (None, {}) when there is no live data at all.
    """
    live = [r for r in rows if (r.get("_cur") or {}).get("n90", 0) > 0]
    # Fitted on players with a real prior only (build_squad.USE_NEWCOMERS).
    fit = [r for r in live if not r.get("newcomer")]
    for r in rows:
        r["xbonus90_prior"] = r.get("xbonus90", 0.0)
        r["xbonus90_live"] = (r.get("_cur") or {}).get("bonus90")
    if not live:
        return None, {}
    if mode == "raw":
        for r in live:
            if r["_cur"]["n90"] >= MIN_N90_RAW:
                r["xbonus90"] = r["_cur"]["bonus90"]
        return None, {}
    rescale = {}
    for pos in ("GKP", "DEF", "MID", "FWD"):
        sel = [r for r in fit if r["pos"] == pos and r["_cur"]["n90"] >= BONUS_RESCALE_MIN_N90
               and r["xbonus90_prior"] > 0]
        live_b = sum(r["_cur"]["bonus90"] * r["_cur"]["n90"] for r in sel)
        prior_b = sum(r["xbonus90_prior"] * r["_cur"]["n90"] for r in sel)
        ratio = (live_b / prior_b) if (len(sel) >= 10 and prior_b > 0) else 1.0
        rescale[pos] = max(BONUS_RESCALE_MIN, min(BONUS_RESCALE_MAX, ratio))
    k = estimate_k_priors([(r["_cur"]["bonus90"], r["_cur"]["n90"]) for r in fit],
                          dispersion=BONUS_POINT_DISPERSION)
    for r in rows:
        base = r["xbonus90_prior"] * rescale.get(r["pos"], 1.0)
        cur = r.get("_cur") or {}
        r["xbonus90"] = shrink_rate(cur.get("bonus90", 0.0), cur.get("n90", 0.0), base, k)
        r["xbonus_k"] = k
    return k, rescale


# ---- continuous-metric shrinkage for build_squad.py (roadmap A0.2, activation
# REVISED 31 Aug 2026 — see METHODOLOGY_ALTERNATIVES.md "Phase 2") -----------
#
# Same Poisson-Gamma method-of-moments as fpl_research_mcp.py's `_estimate_k`/
# `_shrunk` — deliberately a SEPARATE, hand-maintained copy rather than an
# import, for the same reason estimate_k_bonus() above is (see this module's
# docstring): importing that file would pull in its whole MCP server/tool
# surface (it instantiates a live server object and imports httpx at module
# load, per its own top-of-file comment) for a few lines of arithmetic, and
# touching a live ~3000-line MCP server mid-season for a refactor is a real
# behavioural risk for a theoretical win — the exact trade already made and
# documented for the bonus estimator above. Keep DISPERSION in sync with
# fpl_research_mcp.py's DISPERSION dict by hand if either changes; there is
# no automated check for this, the same gap estimate_k_bonus() already
# accepts.
#
# Scope: xg90/xa90/xgi90/xgc90/cbit90/cbirt90/sv90 only. Deliberately EXCLUDES
# stp (start rate) — that uses a different, newer binomial formula
# (`_estimate_k_binomial()` in build_prediction_tracker.py) not yet through
# the same full-season backtest these six/seven have. See A0.2 in
# METHODOLOGY_ALTERNATIVES.md for why the two were split.
PRIORS_DISPERSION = {
    "xg90": 0.11, "xa90": 0.11, "xgi90": 0.11, "xgc90": 0.11,  # xG family
    "cbit90": 1.0, "cbirt90": 1.0, "sv90": 1.0,                 # counts
}

# Below this many current-season 90s, a RAW per-90 rate (cumulative stat /
# n90, no blending toward the prior at all) is noise rather than signal — a
# player with 0.02 n90 can show an arbitrarily large raw rate off a single
# involvement. build_prediction_tracker.py hit exactly this artifact (see
# METHODOLOGY_ALTERNATIVES.md's "raw's own bucket was scoring a prediction
# the system already knows not to trust") and gates its own MIN_N90_RAW at
# the same value. Kept here as a second hand-maintained copy for the same
# reason PRIORS_DISPERSION is — see this module's docstring — sync by hand
# if either changes.
MIN_N90_RAW = 1.0


def estimate_k_priors(samples, dispersion=1.0):
    """Poisson-Gamma method of moments — same formula as
    fpl_research_mcp.py's `_estimate_k`, kept as a separate hand-maintained
    copy (see the section comment above, and this module's own docstring).

    samples: [(rate, n90), ...] for the population this metric/position is
    being derived over. Returns a safe fallback (10.0) rather than raising
    when the population is too small to fit from — the same "not enough
    data yet" behaviour fpl_research_mcp.py's version has.
    """
    pts = [(r, n) for r, n in samples if n >= 3 and r >= 0]
    if len(pts) < 20:
        return 10.0
    rates = [r for r, _ in pts]
    m = sum(rates) / len(rates)
    if m <= 0:
        return 10.0
    total_var = sum((r - m) ** 2 for r in rates) / (len(rates) - 1)
    sampling_var = dispersion * (sum(r / n for r, n in pts) / len(pts))
    between_var = total_var - sampling_var
    if between_var <= 1e-9:
        return 40.0
    return max(1.0, min(m / between_var, 60.0))


def shrink_rate(raw, n90, baseline, k):
    """shrunk = (n90*raw + k*baseline) / (n90+k).

    Returns `baseline` unchanged when n90 <= 0 — no current-season data at
    all yet (GW1's degenerate case, or a player the live fetch didn't
    return) — matching fpl_research_mcp.py's `_shrunk()` behaviour in the
    same situation.
    """
    if n90 <= 0:
        return baseline
    return (n90 * raw + k * baseline) / (n90 + k)


# ---- start rate (roadmap A0.2 activation, 16 Sep 2026) ----------------------
# Start rate is a share of TEAM MATCHES started - not of appearances, which is
# what build_prediction_tracker.py scores. An unused-sub match is a non-start,
# and dropping it (the apps denominator) reads a rotation player who started
# the two games he appeared in, out of four, as 100% - wrong in exactly the
# case the 75% XI gate exists for.
#
# k is method-of-moments around EACH PLAYER'S OWN prior, not around the
# position mean (build_prediction_tracker._estimate_k_binomial): shrinkage
# pulls toward the player's own last-16 rate, so the variance that decides
# how much to trust it is that prior's own error, not the spread between
# players (most of which the prior already explains).
#
#   E[(raw - prior)^2] = prior error variance + binomial noise p(1-p)/n
#   k = mean p(1-p) / prior error variance
#
# Walk-forward on 2026/27 GW2-4 (n=249, last-16 prior as build_squad uses it):
# RMSE prior 0.492, raw 0.391, shrunk 0.397 - the frozen prior was the WORST of
# the three by ~20%. k lands at 1-3 for outfield positions: three matches
# genuinely say more than last season's final sixteen. GKP falls back (under
# MIN_START_POOL keepers). Same fallback/clamp shape as the tracker's formula.
MIN_START_POOL = 20
START_K_FALLBACK = 8.0
START_K_MAX = 30.0


def estimate_k_start(samples):
    """samples: [(raw_rate, team_games, prior_rate)]. Returns (k, note):
    note is None when k was derived from the data, else "fallback" (pool too
    thin, or under two matches each) or "clamped" (derived, then held to
    [1, START_K_MAX] - at the floor it means live data outweighs the prior)."""
    pts = [(r, n, p) for r, n, p in samples if n >= 2]
    if len(pts) < MIN_START_POOL:
        return START_K_FALLBACK, "fallback"
    total = sum((r - p) ** 2 for r, _, p in pts) / len(pts)
    noise = sum(p * (1 - p) / n for _, n, p in pts) / len(pts)
    prior_err = total - noise
    if prior_err <= 1e-6:
        return START_K_MAX, "clamped"
    k = (sum(p * (1 - p) for _, _, p in pts) / len(pts)) / prior_err
    return max(1.0, min(START_K_MAX, k)), (None if 1.0 < k < START_K_MAX else "clamped")


def shrink_start(starts, games, prior, k):
    """(games*raw + k*prior) / (games + k), raw = starts/games capped at 1.
    Returns (shrunk, raw); prior unchanged with raw None when games <= 0."""
    if not games or games <= 0 or starts is None:
        return prior, None
    raw = min(1.0, starts / games)
    return (games * raw + k * prior) / (games + k), raw


def expected_points(r, empirical=True):
    """Expected FPL points per 90. THE implementation — every caller imports
    this rather than re-deriving it. Every coefficient is a rule, not a
    choice. Row `r` needs: pos, cbit90, cbirt90, xg90, xa90, xgc90, sv90
    (GKP only), and optionally xbonus90 (defaults to 0 if absent, so callers
    that haven't computed bonus yet still get a valid — just bonus-less —
    score instead of a KeyError).

    p_cs is computed here from xgc90 rather than read off a precomputed
    r["p_cs"] — build_dashboard.py's pool never had that field (its own,
    now-removed local expected_points() computed it inline each call), which
    is exactly the kind of implicit precondition that makes an interface
    shallow. Callers may still carry their own r["p_cs"] for other uses
    (build_squad.py does); this function no longer depends on it existing.
    """
    pos = r["pos"]
    dc_metric = r["cbit90"] if pos == "DEF" else r["cbirt90"]
    p_cs = math.exp(-max(r["xgc90"], 0.05)) if CS[pos] else 0.0
    xp = APPEARANCE
    xp += GOAL[pos] * r["xg90"] + ASSIST * r["xa90"]
    xp += CS[pos] * p_cs
    xp += DC_PTS * p_threshold(dc_metric, DC_THRESH_POS[pos],
                                key=dc_key(r), empirical=empirical)
    if pos in ("GKP", "DEF"):
        xp -= r["xgc90"] / GC_PER_MINUS
    if pos == "GKP":
        xp += r["sv90"] / SAVES_PER_POINT
    # Bonus is already in point units — no coefficient, unlike goals/saves.
    xp += r.get("xbonus90", 0.0)
    return xp


def expected_points_scaled_breakdown(r, att_x, def_x, scale_workload=True, empirical=True):
    """Same inputs as expected_points_scaled(), but returns the additive
    terms as a labelled dict instead of collapsing them to one number.

    Added 14 Aug 2026 for the squad page's scoring-route composition chart
    (ADR 0001 — docs/adr/0001-xi-scoring-route-composition-chart.md). Two
    deliberate departures from the raw formula, both explained in that ADR:

      - The goals-conceded penalty (GKP/DEF only, always <= 0) is NOT its own
        entry. A standalone negative term breaks a non-negative composition
        chart, so it's netted into "defensive_contribution" and that category
        is understood as NET defensive value, not the raw DC-points-only
        figure the CBIT screens show.
      - Every category is returned even when it's structurally zero for a
        position (e.g. clean_sheets for a FWD, saves for an outfield player)
        so callers can sum a fixed six-key set without per-position branching.

    expected_points_scaled() below is defined as sum(this dict) — one
    formula, not two independently-maintained copies that can drift.
    """
    pos = r["pos"]
    xg = r["xg90"] * att_x            # opponent defence scales what you score
    xa = r["xa90"] * att_x
    xgc = r["xgc90"] * def_x          # opponent attack scales what you concede
    p_cs = math.exp(-max(xgc, 0.05)) if CS[pos] else 0.0
    dc_metric = r["cbit90"] if pos == "DEF" else r["cbirt90"]
    saves = r["sv90"]
    if scale_workload:
        dc_metric *= def_x            # tougher opponent -> more defensive work
        saves *= def_x                # and more shots to save

    dc_pts = DC_PTS * p_threshold(dc_metric, DC_THRESH_POS[pos],
                                   key=dc_key(r), empirical=empirical)
    gc_penalty = -(xgc / GC_PER_MINUS) if pos in ("GKP", "DEF") else 0.0
    saves_pts = (saves / SAVES_PER_POINT) if pos == "GKP" else 0.0

    return {
        "appearance": APPEARANCE,
        "goal_involvement": GOAL[pos] * xg + ASSIST * xa,
        "clean_sheets": CS[pos] * p_cs,
        "defensive_contribution": dc_pts + gc_penalty,   # netted — see docstring
        "saves": saves_pts,
        # xbonus90 carried through UNSCALED — no sourced fixture channel yet
        # for bonus (see the prior note in fixture_adjust.py: inventing one
        # would be exactly the kind of silent, untested coefficient this
        # project has already had to correct twice).
        "bonus": r.get("xbonus90", 0.0),
    }


def expected_gc_penalty(r, def_x):
    """The goals-conceded penalty in isolation (GKP/DEF only, always <= 0) -
    the piece expected_points_scaled_breakdown() nets into
    "defensive_contribution" rather than returning standalone (see that
    function's docstring / ADR 0001 for why). Same formula, factored out so
    a caller that DOES want it split out (the squad page's Expected/Actual
    deductions bar, added 26 Aug 2026, matching the actual side's own
    standalone `goals_conceded` deduction) can recover it and un-net
    "defensive_contribution" back to its pure DC-points-only figure, without
    a second, drifting copy of the opponent-scaling formula
    (r["xgc90"] * def_x) living in build_squad_page.py."""
    if r["pos"] not in ("GKP", "DEF"):
        return 0.0
    return -((r["xgc90"] * def_x) / GC_PER_MINUS)


def expected_points_scaled(r, att_x, def_x, scale_workload=True, empirical=True):
    """Same scoring table as expected_points(), inputs scaled by opponent
    strength. One implementation for both fixture_adjust.py's xP_adj and the
    dashboard's fixture-swing panel, instead of two independently-written
    copies of the same scaling logic. Defined as the sum of
    expected_points_scaled_breakdown()'s terms — see that function if you
    need the terms individually rather than their total.
    """
    return sum(expected_points_scaled_breakdown(
        r, att_x, def_x, scale_workload=scale_workload, empirical=empirical).values())


def actual_points_breakdown(row, pos):
    """REAL FPL points actually awarded for one player in one finished
    gameweek, split into the same six positive categories as
    expected_points_scaled_breakdown() — plus a parallel deductions dict,
    which the expected side deliberately doesn't have (see YELLOW_CARD etc.
    above: an xP model has no business forecasting card/penalty-miss risk at
    the individual level, but a completed match has an answer, not a guess).

    Added 26 Aug 2026 for the squad page's "Where the points come from"
    Expected/Actual toggle. Uses the SAME point-value constants as
    expected_points()/expected_points_scaled_breakdown() (GOAL, ASSIST, CS,
    DC_PTS, DC_THRESH_POS, APPEARANCE, SAVES_PER_POINT, GC_PER_MINUS) so
    actual and expected are reconcilable on one scale, never independently
    re-derived — same discipline this module's docstring describes for the
    four formerly-duplicated copies of expected_points() itself.

    `row` is one player_gw row from fpl_research_mcp.py's SQLite cache:
    minutes, goals_scored, assists, clean_sheets, goals_conceded, saves,
    bonus, clearances_blocks_interceptions, tackles, recoveries,
    yellow_cards, red_cards, own_goals, penalties_missed. Defensive
    contribution is recomputed from the raw CBI/tackles/recoveries counts
    against DC_THRESH_POS — the same threshold this project's own DC screens
    and dc_hit_rates.json (roadmap A4) use — rather than trusted off any
    single FPL-computed field, so this can never silently disagree with the
    rest of the pipeline about what counts as "cleared the line". Real FPL
    scoring is a discrete threshold (2 pts or 0, not a probability), unlike
    the expected side's p_threshold() estimate.

    Missing/None fields are treated as 0 — a still-partial cache row (e.g.
    the new card/penalty-miss columns before their first backfill, see
    fpl_research_mcp.py's player_gw migration note) degrades to "no
    deduction recorded" rather than raising.
    """
    def _n(key):
        return row.get(key) or 0

    mins = _n("minutes")
    appearance = 2.0 if mins >= 60 else (1.0 if mins > 0 else 0.0)
    dc_metric = (_n("clearances_blocks_interceptions") + _n("tackles")) if pos == "DEF" \
        else (_n("clearances_blocks_interceptions") + _n("tackles") + _n("recoveries"))
    dc_hit = dc_metric >= DC_THRESH_POS[pos]

    positive = {
        "appearance": appearance,
        "goal_involvement": GOAL[pos] * _n("goals_scored") + ASSIST * _n("assists"),
        "clean_sheets": float(CS[pos]) if (CS[pos] and _n("clean_sheets")) else 0.0,
        "defensive_contribution": float(DC_PTS) if dc_hit else 0.0,
        "saves": float(_n("saves") // SAVES_PER_POINT) if pos == "GKP" else 0.0,
        "bonus": float(_n("bonus")),
    }
    deductions = {
        "goals_conceded": -float(_n("goals_conceded") // GC_PER_MINUS) if pos in ("GKP", "DEF") else 0.0,
        "yellow_cards": YELLOW_CARD * _n("yellow_cards"),
        "red_cards": RED_CARD * _n("red_cards"),
        "own_goals": OWN_GOAL * _n("own_goals"),
        "penalties_missed": PENALTY_MISS * _n("penalties_missed"),
    }
    return positive, deductions
