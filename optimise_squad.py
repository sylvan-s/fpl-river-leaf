#!/usr/bin/env python3
"""Exact squad optimisation — integer linear programming over expected points.

WHY THIS EXISTS. build_squad.py is GREEDY: it fills each slot with the best
available player and hopes the budget works out. Greedy is provably suboptimal
here, because the choice at one slot changes what is affordable at every later
one. This solves the same problem exactly.

    pip install pulp          # bundled CBC solver, no other dependency

    python3 optimise_squad.py                  # best 15 on a wildcard (budget = sell value + bank)
    python3 optimise_squad.py --budget 100     # same, against a fresh £100m (comparison only)
    python3 optimise_squad.py --transfers 1    # best swap FROM the current squad  <-- weekly
    python3 optimise_squad.py --transfers 2 --hits
    python3 optimise_squad.py --no-haaland --gate 0.70
    python3 optimise_squad.py --fixtures               # score on xP_adj (GW1-4)
    python3 optimise_squad.py --fixtures --transfers 1
    python3 optimise_squad.py --no-captain --transfers 1      # flat XI sum, no armband
    python3 optimise_squad.py --compare-captain --transfers 1 # flat vs XI + captain

EXOGENOUS PREFERENCES. Standing choices are applied as ILP constraints,
each overridable per run - see "THE FORMULATION" below for why constraints
(not a hardcoded pool filter) is the right mechanism, and "PRICE OF THE
PREFERENCE" for why every one of them reports its own cost.

The no-Haaland preference is OFF by default since 16 Sep 2026 (Sylvan: the
season has started, so Haaland is a candidate like anyone else, wildcard
included). It is still available as an opt-in, and still priced when held.
--haaland is kept as an accepted no-op so older callers do not break.

    python3 optimise_squad.py --no-haaland                   # opt in: exclude Haaland
    python3 optimise_squad.py --max-attackers-per-club 3      # relax: allow 3
    python3 optimise_squad.py --no-max-attackers-per-club     # disable: fall back
                                                                # to the blanket
                                                                # 3-per-club rule only

A request to RUN the optimiser (from Sylvan, or a scheduled skill) should
open with a dialogue stating the active defaults and asking whether to
proceed or clear/adjust one - see docs/agents/optimiser.md. This file only
implements the constraints; the dialogue is the calling agent's job.

ROLE_INTEL.md adjustments are ON BY DEFAULT since 13 Aug 2026 (see
build_squad.py USE_INTEL) - every run above already applies the `set stp` /
`mult` fence entries. This was flipped after finding the weekly brief's
documented command never passed --intel, so transferred/new-signing players
were scored on ROLE_INTEL-blind numbers in the actual weekly run, not just in
explicit comparisons. Pass --no-intel to see the raw, unadjusted numbers:

CONTAMINATED PRIORS are excluded by default (Tier 1 - see build_squad.py's
_contaminated()). --allow-contaminated admits them, and says so loudly on
every run that uses it:

    python3 optimise_squad.py --allow-contaminated     # admit the fenced movers

WIRED HERE 7 Sep 2026. build_squad.py's own main() has read this flag since
12 Aug, and load()'s exclusion notice has been telling the operator to "pass
--allow-contaminated to include them anyway" ever since - but THIS file, the
weekly tool, never parsed it, so the flag was silently ignored and the notice
was advice you could not act on where it was printed. Same defect as
scenario_squad.py's KNOWN_CORRECTIONS (fixed the same day): a control that
exists in one tool and not in the one actually used every week.

    python3 optimise_squad.py --no-intel                # ROLE_INTEL.md adjustments OFF
    python3 optimise_squad.py --no-intel --transfers 1
    python3 optimise_squad.py --compare-intel           # WITH vs WITHOUT, one run
    python3 optimise_squad.py --compare-intel --transfers 1

PLAYER PERFORMANCE ESTIMATOR (roadmap A0.2, revised 31 Aug 2026, extended with
`raw` 2 Sep 2026) - `--estimator {prior,raw,shrunk}`, default `shrunk` in this
file since 22 Oct 2026 (see ESTIMATOR_DEFAULT; build_squad.py still defaults to
`prior`). Governs how xg90/xa90/xgi90/xgc90/cbit90/cbirt90/sv90 are
derived (NOT stp - see METHODOLOGY_ALTERNATIVES.md A0.2 "Phase 2" for why
start rate stays out of this):

    prior  - 2025/26 prior season only. No live fetch. The default until 22 Oct 2026.
    raw    - live 2026/27 per-90 rates only, no blending toward the prior at
             all. Gated per-player at scoring.MIN_N90_RAW - below that a raw
             rate is noise (see that constant's comment), so the prior is
             used for that player/metric instead.
    shrunk - Bayesian blend of the two, weighted by how much live evidence
             exists (heavy on the prior early, shifts toward raw as the
             season accrues minutes).

`raw` and `shrunk` both need live network for build_squad.load()'s
current-season fetch; both degrade to prior-only with a warning if
unreachable (e.g. this session's sandbox). `shrunk` was planned to flip to
default-on before GW4; in this file it did so on 22 Oct 2026 (GW8):

    python3 optimise_squad.py --estimator raw --fixtures --transfers 1
    python3 optimise_squad.py --estimator prior --fixtures --transfers 1
    python3 optimise_squad.py --compare-estimators --fixtures --transfers 1   # prior vs raw vs shrunk, one run

(`--shrunk-priors` and `--compare-shrink` still work as legacy aliases for
`--estimator shrunk` and a prior-vs-shrunk-only compare.)

TEST estimator, 17 Nov 2026: `--estimator positional` uses a different
shrinkage target per position (build_squad._apply_positional; TEAM_CHANGE_LOG
proposal 5). Opt-in only - the weekly default stays `shrunk`.
`--compare-positional` runs shrunk vs positional side by side:

    python3 optimise_squad.py --estimator positional --fixtures --transfers 1
    python3 optimise_squad.py --compare-positional --fixtures --transfers 1

TWO MODES, AND THE WEEKLY ONE IS THE SECOND.

Rebuild mode answers "what is the best 15 for £100m?" - the wildcard question,
asked maybe three times a season. Transfer mode answers "given the squad I own,
£X in the bank and N free transfers, what is the best move?" - which is the
question every single week.

They are different problems. Rebuild has the whole budget free; transfer has
almost none, and the squad is a constraint rather than an output.

THE FORMULATION

  decision variables, per player i
      x_i = 1 if i is in the STARTING XI
      b_i = 1 if i is on the BENCH
      (x_i + b_i <= 1  - a player is in the XI, on the bench, or not owned)

  objective                MAXIMISE  sum( xP_i * x_i ) + sum( xP_i * c_i )
      c_i = 1 for the captain: c_i <= x_i, sum( c_i ) == 1, so the captain's
      points count twice (22 Oct 2026; --no-captain drops the second sum - see
      CAPTAIN_DEFAULT). Only the XI scores. The bench is a cost, not a benefit - which is exactly
      why the problem is interesting: every pound spent on fodder is a pound not
      spent on the XI. A naive "maximise over all 15" would buy a luxury bench.

  subject to
      budget      sum( price_i * (x_i + b_i) )  <= 100.0     all 15 are bought
      squad       sum( x_i + b_i )              == 15
      per pos     GKP 2 · DEF 5 · MID 5 · FWD 3               across XI + bench
      XI size     sum( x_i )                    == 11
      formation   1 GKP · 3-5 DEF · 2-5 MID · 1-3 FWD in the XI
      club        sum over club( x_i + b_i )    <= 3
      concentr.   sum over club, pos in {MID,FWD}( x_i + b_i )  <= 2   (default)
                  a PREFERENCE, not an FPL rule - the 3-per-club line above is
                  the real rule and never changes. This one caps how many of
                  those 3 may be attacking-returns sources from the same
                  fixture, because correlated returns (three players who all
                  score or all blank together) are a risk the flat objective
                  cannot see - it only sums expectations, never covariance.
                  Overridable/clearable per run - see EXOGENOUS PREFERENCES.
      gates       applied as a pre-filter, so an ineligible player has no variable

WHAT THIS BUYS OVER GREEDY - measured, not asserted.

At the FULL £100.0m budget the two agree exactly: 49.54 xP, identical XI. The
budget is slack enough that taking the best player at each slot happens to fit.
So on THIS instance the optimiser wins nothing, and saying otherwise would be
overselling it.

The difference appears the moment money is tight:

    budget   ILP xP   greedy
    100.0     49.54    49.54    identical
     95.0     48.77    NO FEASIBLE SQUAD
     90.0     47.79    NO FEASIBLE SQUAD
     85.0     45.85    NO FEASIBLE SQUAD

Greedy does not degrade - it FAILS. The reason is structural: it never consults
the budget while choosing. It takes the best available at each slot and checks
the total only at the end, so it works only when the unconstrained-best squad
happens to be affordable.

THIS MATTERS BECAUSE THE TIGHT CASE IS THE NORMAL CASE. A pre-season rebuild with
the whole £100m free is the one situation greedy handles. Every mid-season
transfer is made with £0.5m in the bank and a squad already fixed - precisely
where greedy has nothing to say.

Bench order is not optimised: autosub priority is a separate, much smaller
decision, and the model has no view on which starter is likeliest to be dropped.
"""
import importlib.util, json, math, os, sys

import constants

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bs", os.path.join(HERE, "build_squad.py"))
bs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bs)          # reuse the gates and the xP model verbatim

try:
    import pulp
except ImportError:
    sys.exit("PuLP not installed.  pip install pulp")

# Squad shape (architecture review candidate #4) — was hand-duplicated here
# with string position keys and again in build_squad.py with int keys. One
# representation now, in constants.py.
BUDGET, SQUAD, XI_SIZE, MAX_CLUB = (
    constants.BUDGET, constants.SQUAD_SHAPE, constants.XI_SIZE, constants.MAX_PER_CLUB)
FORMATION = constants.FORMATION
HIT_COST = 4                     # points per transfer beyond the free allowance

# --- Exogenous preferences --------------------------------------------------
# NOT FPL rules - those are constants.py (budget, squad shape, 3-per-club) and
# never change. These are Sylvan's standing choices, held as constraints so
# their cost is measurable (see PRICE OF THE PREFERENCE) rather than baked in
# silently. allow_haaland follows the same pattern via its own bool param.
MAX_ATT_PER_CLUB_DEFAULT = 2     # cap on MID+FWD owned from one club; None = off

# ROLE RIVALS — found 6 Sep 2026, Sylvan: "what would be the point of having
# both O'Reilly and Enzo — they're competing for the same place at their
# real club." Real gap, not a nitpick. The objective is
# sum(score_i * x_i) — flat and additive, so each player's score is treated
# as an INDEPENDENT draw. But two players who are genuine rivals for one
# real-world job are not independent: if one nails the role the other's
# realistic minutes collapse toward zero, and vice versa. Owning both is not
# a hedge — you don't get the sum of their two expected-points rows most
# weeks, you get roughly whichever one wins the shirt, while paying full
# price and a squad slot for the loser to sit dead. This is the same
# category of blind spot the max-attackers-per-club preference exists to
# patch for CORRELATED returns — sharper here, because this is substitution,
# not correlation.
#
# ROLE_RIVALS is a list of GROUPS; each group is a set of (name, team)
# tuples, and at most ONE player from each group may be OWNED (not just
# started — owning the loser as bench dead weight is the exact failure mode
# this exists to prevent). Empty by default: rivalries are situational
# (a specific transfer creating a specific role fight), not a standing
# preference like the two above, so there's no sensible always-on default —
# pass --role-rivals "Name:TEAM,Name2:TEAM2" (one group per flag) to set one
# for a run. Unlike the two preferences above this has NO price-of-the-
# preference report — it isn't a taste being traded off against xP, it's a
# correction to a false-independence assumption already baked into the
# scores being summed, so there's no "unconstrained" number to compare
# against that would mean anything.
ROLE_RIVALS_DEFAULT = []

# START-WEIGHTED OBJECTIVE (roadmap A0.5, built 16 Sep 2026, OFF by default).
# The default objective is xP per 90, and start rate enters only as the 75% XI
# gate - so a 76% starter and a 98% starter with equal xP/90 score the same,
# and 74.9% vs 75.1% differ by everything. --start-weighted scores each player
# at stp x xP (expected points per GAMEWEEK), keeps the per-90 value on the
# row as score_per90, and relaxes the XI gate to START_WEIGHTED_XI_FLOOR: the
# multiplier now discounts availability, so the gate only has to exclude
# genuine non-players. The bench keeps GATE_BENCH (fodder must still play).
# A0.2 (live start rate) is its precondition: a multiplier pushes stp noise
# into every score, where a gate only needed the ranking right near 75%.
# Kill criterion: GW10 predictive_backtest - if start-weighted ranking does not
# beat per-90 out of sample, delete it. Unit: every figure becomes xP/GW, so
# per-90 figures in TEAM_CHANGE_LOG.md are not comparable with it.
START_WEIGHTED_XI_FLOOR = 0.50
# ON BY DEFAULT since 16 Sep 2026, for the GW5 deadline (Sylvan's call; the
# roadmap gate was GW10). --per90 restores the old objective and 75% gate.
# Revert here if the GW10 backtest says so, and date it in TEAM_CHANGE_LOG.md.
START_WEIGHTED_DEFAULT = True
UNIT = "xP/90"                   # set to "xP/GW" by _main() when start-weighted

# PERFORMANCE ESTIMATOR - "shrunk" since 22 Oct 2026 (Sylvan's call, GW8), for
# this file only. It had defaulted to "prior" (2025/26 rates, no live data)
# while the VM runner and the weekly brief always passed --estimator shrunk, so
# a bare local run quietly answered a different question from the weekly one.
# build_squad.ESTIMATOR_DEFAULT stays "prior" - the dashboard and page builders
# read it. Every pool this file builds, compare modes included, uses this
# unless --estimator says otherwise; --estimator prior restores the old answer.
ESTIMATOR_DEFAULT = "shrunk"

# CAPTAINCY IN THE OBJECTIVE (built 22 Oct 2026, ON by default). The armband
# doubles one XI player's points every gameweek - roughly 5-7 xP/GW against a
# XI total near 50 - but the objective summed the XI flat, so the squad was
# chosen as if nobody would ever be captain and the armband was only settled
# afterwards with captaincy_odds. That undervalues having one standout captain
# option, and understates what --no-haaland costs. The term is a binary c_i per
# player: c_i <= x_i, sum(c_i) == 1, objective += score_i * c_i. Given the XI,
# the best c is simply its top scorer, so every XI total in this file is
# xi_xp(xi) = flat sum + top score - no caller needs the captain back from the
# solver. ONE captain for the whole fixture window: score is a weighted mean,
# so two premiums whose good fixtures alternate are still undervalued (per-GW
# captain variables are v2, and need per-GW xP out of fixture_adjust). The
# armband itself is still picked weekly with captaincy_odds - this only decides
# what a squad is worth. --no-captain gives the flat objective back;
# --compare-captain shows both. Kill criterion: if captain-aware squads do not
# out-score captain-blind ones in predictive_backtest (actual captain points
# included), delete it. Unit: XI totals now include the captain, so they are
# not comparable with figures logged before 22 Oct 2026.
CAPTAIN_DEFAULT = True
CAPTAIN = CAPTAIN_DEFAULT        # cleared by _main() / scenario_squad on --no-captain


def xi_xp(xi, captain=None):
    """XI value on the active objective: the flat sum, plus the top scorer's
    score again when the captain term is on."""
    captain = CAPTAIN if captain is None else captain
    flat = sum(r["score"] for r in xi)
    return flat + (max((r["score"] for r in xi), default=0.0) if captain else 0.0)


def captain_of(xi):
    """The armband the captain term implies: the XI's top scorer."""
    return max(xi, key=lambda r: r["score"]) if xi else None


def _captain_term(prob, P, x):
    """score_i * c_i, with exactly one captain who must start. Added to the
    objective it counts the captain's points twice."""
    c = {i: pulp.LpVariable(f"c{i}", cat="Binary") for i in range(len(P))}
    prob += pulp.lpSum(c.values()) == 1
    for i in range(len(P)):
        prob += c[i] <= x[i]
    return pulp.lpSum(P[i]["score"] * c[i] for i in range(len(P)))


def start_weight(pool):
    """In place: score_per90 = score; score = stp x score. Run after fixtures
    and intel, so both the opponent adjustment and any `set stp` are in it."""
    for r in pool:
        r["score_per90"] = r["score"]
        r["score"] = r["stp"] * r["score"]
    return pool


# Structured copy of what this run printed, written by --json PATH. The text
# output stays the record a human reads; this exists so the VM runner
# (vm_runner.py) can return the same answer as data without scraping stdout.
# Filled by transfer_mode() / main() - never read back by anything here.
RESULT = {}


def _pj(r, sell=None):
    """One pool row as plain JSON - the fields a caller needs to vet a name."""
    out = {k: r.get(k) for k in ("name", "team", "pos", "price", "stp", "stp_prior",
                                 "stp_raw", "stp_n", "score", "status", "chance", "ok",
                                 "contaminated", "newcomer", "stp_pre_doubt", "news")}
    out["quarantine"] = sorted({e["field"] for e in r.get("intel_applied", [])
                                if e.get("source") == "quarantine"})
    if sell is not None:
        out["sell_price"] = sell
    return out


def _apply_role_rivals(prob, own, P, role_rivals):
    """own[i] + own[j] + ... <= 1 for each rival group actually present in P.

    `own` is a dict of PuLP expressions/vars keyed by index into P (x[i] for
    optimise(), x[i]+b[i] for optimise_transfers() - either works, since
    "owned at all" is what's being capped, not "owned AND starting").
    Silently skips a group with 0 or 1 members present (e.g. after gates or
    contamination filtering removed one) - nothing to constrain.
    """
    for group in role_rivals:
        idx = [i for i, r in enumerate(P) if (r["name"], r["team"]) in group]
        if len(idx) > 1:
            prob += pulp.lpSum(own[i] for i in idx) <= 1


def _max_attackers_from_one_club(rows):
    """(club, count) for whichever club has the most MID+FWD players in
    `rows`, or (None, 0) if there are none."""
    from collections import Counter
    c = Counter(r["team"] for r in rows if r["pos"] in ("MID", "FWD"))
    if not c:
        return None, 0
    return c.most_common(1)[0]

# The live squad, from squad.json via squad_state.py - the SINGLE source of
# truth. These were hardcoded here, in build_dashboard.py and in
# fixture_adjust.py until 9 Aug 2026; keeping three copies in step was a
# standing instruction that still failed silently. Do not reintroduce a literal.
_spec = importlib.util.spec_from_file_location("squad_state",
                                               os.path.join(HERE, "squad_state.py"))
squad_state = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(squad_state)
_STATE = squad_state.load()

CURRENT_SQUAD = _STATE.names
BANK = _STATE.bank
# Purchase price per owned player, keyed by name — the OTHER half of the
# sell-price calculation (see _sell_price() below). squad.json's own "price"
# field is not reliable for this: it is sometimes hand-updated to track live
# market moves (João Pedro: bought_for 7.5, price 7.7) and sometimes not
# (Mbeumo/Thiago/Shaw held at bought_for while live price has drifted below
# it — see squad.json's own ledger-drift comment). bought_for is the one
# field that is never touched after purchase, by design.
BOUGHT_FOR = {p["name"]: float(p["bought_for"]) for p in _STATE.players}


# What FPL actually pays out for selling a player — NOT current_price: a fall
# passes through in full, a rise is only half banked. Lives in squad_state.py
# since 15 Sep 2026 so `squad_state.py --json --live` can report realisable
# sell value without importing this file (and PuLP); see its docstring for the
# rule and the 13 Sep 2026 bug it fixed.
_sell_price = squad_state.sell_price


# WILDCARD BUDGET - added 16 Sep 2026. A wildcard is unlimited free transfers,
# not a fresh start: you rebuild with what the current fifteen SELL for (full
# falls, half of any rise rounded down) plus the bank - never a reset £100m.
# Rebuild mode used constants.BUDGET (100.0) for every run until now, which
# overstated the money on hand once the squad had lost value (GW5: sell value
# £98.2m + bank £1.3m = £99.5m). A KEPT player is costed at his sell price
# too - the same rule optimise_transfers() applies - because the unbanked half
# of a rise was never spendable, so keeping a riser uses only what he sells for.
# main() sets both module globals for the rebuild path; compare modes and any
# caller that does not set them keep the old £100m / current-price behaviour.
_OWNED_COEF = None


def _tenths(v):
    return int(round(float(v) * 10))


def wildcard_budget(pool, state=None):
    """(budget, owned_coef, detail) for a wildcard played from the live squad.

    owned_coef maps (name, team) -> sell price for every owned player. The live
    price comes from the pool row for that player; if the pool has no row under
    his squad.json club but exactly one under his name (a club move), that row
    is used; otherwise squad.json's recorded price is used and the player is
    listed in detail['fallback'] so the substitution is never silent.
    """
    st = _STATE if state is None else state
    live = {(r["name"], r["team"]): r["price"] for r in pool}
    by_name = {}
    for r in pool:
        by_name.setdefault(r["name"], []).append(r)
    coef, fallback = {}, []
    for p in st.players:
        key = (p["name"], p["team"])
        now = live.get(key)
        if now is None and len(by_name.get(p["name"], [])) == 1:
            row = by_name[p["name"]][0]
            key, now = (row["name"], row["team"]), row["price"]
        if now is None:
            now = float(p["price"])
            fallback.append(p["name"])
        coef[key] = _sell_price(float(p.get("bought_for", now)), now)
    sell_tenths = sum(_tenths(v) for v in coef.values())
    budget = (sell_tenths + _tenths(st.bank)) / 10
    return budget, coef, {"sell_value": sell_tenths / 10, "bank": float(st.bank),
                          "fallback": fallback}


def _cost(r, owned_coef=None):
    """What owning row r costs against the budget: sell price if already owned."""
    oc = _OWNED_COEF if owned_coef is None else owned_coef
    if oc:
        return oc.get((r["name"], r["team"]), r["price"])
    return r["price"]


def optimise(pool, allow_haaland=True, max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT,
             verbose=True, role_rivals=(), budget=None, owned_coef=None, captain=None):
    P = [r for r in pool if r["ok"]]
    if not allow_haaland:
        P = [r for r in P if r["name"] != "Haaland"]
    # Gate 2 differs for XI and bench, so it is expressed on the variables:
    # a player below GATE_XI may still be bought as fodder, but cannot start.
    # min(): with --start-weighted the XI floor sits below the bench gate, so a
    # 50-60% starter may start but not be benched. By default GATE_XI (0.75) is
    # above GATE_BENCH and this is exactly the old `>= GATE_BENCH`.
    P = [r for r in P if r["stp"] >= min(bs.GATE_BENCH, bs.GATE_XI)]

    prob = pulp.LpProblem("fpl_squad", pulp.LpMaximize)
    x = {i: pulp.LpVariable(f"x{i}", cat="Binary") for i in range(len(P))}
    b = {i: pulp.LpVariable(f"b{i}", cat="Binary") for i in range(len(P))}

    # Primary objective: XI expected points.
    # Secondary, epsilon-weighted: among bench players the model is otherwise
    # indifferent to (bench xP contributes NOTHING), prefer the one who actually
    # plays. Without this the solver picks arbitrarily among equal-priced fodder
    # and can land on a 61%-starter, which is worthless for autosub and Bench
    # Boost. EPS is small enough that it can never alter an XI decision.
    EPS = 1e-4
    obj = (pulp.lpSum(P[i]["score"] * x[i] for i in range(len(P)))
           + EPS * pulp.lpSum(P[i]["stp"] * b[i] for i in range(len(P))))
    if CAPTAIN if captain is None else captain:
        obj += _captain_term(prob, P, x)
    prob += obj

    for i in range(len(P)):
        prob += x[i] + b[i] <= 1
        if P[i]["stp"] < bs.GATE_XI:
            prob += x[i] == 0                      # fodder-only: may not start
        if P[i]["stp"] < bs.GATE_BENCH:
            prob += b[i] == 0                      # may start, may not be fodder

    cap = BUDGET if budget is None else budget
    prob += pulp.lpSum(_cost(P[i], owned_coef) * (x[i] + b[i]) for i in range(len(P))) <= cap
    prob += pulp.lpSum(x[i] + b[i] for i in range(len(P))) == 15
    prob += pulp.lpSum(x[i] for i in range(len(P))) == XI_SIZE

    for pos, n in SQUAD.items():
        idx = [i for i in range(len(P)) if P[i]["pos"] == pos]
        prob += pulp.lpSum(x[i] + b[i] for i in idx) == n
        lo, hi = FORMATION[pos]
        prob += pulp.lpSum(x[i] for i in idx) >= lo
        prob += pulp.lpSum(x[i] for i in idx) <= hi

    for club in {r["team"] for r in P}:
        idx = [i for i in range(len(P)) if P[i]["team"] == club]
        prob += pulp.lpSum(x[i] + b[i] for i in idx) <= MAX_CLUB
        if max_att_per_club is not None:
            idx_att = [i for i in idx if P[i]["pos"] in ("MID", "FWD")]
            prob += pulp.lpSum(x[i] + b[i] for i in idx_att) <= max_att_per_club

    _apply_role_rivals(prob, {i: x[i] + b[i] for i in range(len(P))}, P, role_rivals)

    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    if pulp.LpStatus[prob.status] != "Optimal":
        sys.exit(f"solver returned {pulp.LpStatus[prob.status]}")

    xi = [P[i] for i in range(len(P)) if x[i].value() > 0.5]
    bench = [P[i] for i in range(len(P)) if b[i].value() > 0.5]
    return xi, bench, pulp.value(prob.objective)


def optimise_transfers(pool, owned_names, bank, n_transfers, allow_haaland=True,
                       max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT,
                       free_transfers=1, force=False, role_rivals=(),
                       pin_in=(), pin_out=(), bought_for=None, captain=None):
    """Best n_transfers FROM the current squad. The weekly question.

    pin_in / pin_out: (name, team) pairs to force owned=1 / owned=0 - "given
    THIS transfer is happening, what's the best use of the rest of the
    budget/transfers" (6 Sep 2026: "swap Dango for Szoboszlai, then what's my
    best second move"). This is a JOINT solve with the pin as an added
    constraint, not two sequential single-transfer solves - the second move
    can raise money that covers a pinned buy's shortfall against the current
    bank, which a naive "pretend transfer 1 already happened, recompute bank,
    solve transfer 2 alone" approach would wrongly report as infeasible.

    Differs from rebuild mode in three ways that matter:
      * the squad is a CONSTRAINT, not an output - at most n players may change
      * the budget is the sale proceeds plus the bank, which is usually tiny
      * transfers beyond the free allowance cost 4 points each

    force=False (default): AT MOST n_transfers may change - if holding is
    genuinely optimal, the solver returns the current squad unchanged. This is
    the right question for "should I make a transfer" (transfer_mode() below).

    force=True: EXACTLY n_transfers must change - the solver is not permitted
    to hand back the current squad, so it returns the next-best forced move
    even if its impact is small or negative. Answers a different question,
    "if I had to move exactly one player, which one" - useful for showing the
    next-best alternative alongside a hold recommendation, not for deciding
    whether to hold. See build_squad_page.py's Alternative 2 panel, which
    calls this with force=True and applies its own MIN_GAIN threshold to the
    result to decide what to recommend.

    bought_for: {name: purchase price} for owned players, used to compute real
    sell proceeds via _sell_price() rather than assuming a sale returns full
    current price. Defaults to the module's own BOUGHT_FOR (squad.json's
    bought_for field, the single source of truth for the live squad) - pass
    an explicit dict only for a hypothetical squad that isn't CURRENT_SQUAD.
    An owned player absent from the map (a hypothetical squad again) is
    assumed to have neither gained nor lost, i.e. sells at current price.

    FIXED 13 Sep 2026 (previously): this used raw current price as sell
    proceeds for every owned player, which FPL only pays out in full on a
    FALL. On a RISE only half is banked, rounded down to the nearest £0.1m -
    see _sell_price(). That silently overstated the budget freed by selling
    any player who had risen since purchase (by GW4, live: João Pedro
    bought_for 7.5 price 7.7 - the old code would have credited the full
    £0.2m, not the £0.1m FPL actually pays). Pre-season, when no price has
    moved, the two are identical, which is why the bug went unnoticed.
    """
    bought_for = BOUGHT_FOR if bought_for is None else bought_for
    # An owned player who is out (gate 3) stays ownable but is worth nothing. Until
    # 1 Jan 2027 he kept his full score, so an injured player was started, could be
    # captained, and the move suggested was to sell someone else.
    P = [r if r["ok"] else dict(r, score=0.0)
         for r in pool if r["ok"] or r["name"] in owned_names]
    if not allow_haaland:
        P = [r for r in P if r["name"] != "Haaland"]
    P = [r for r in P if r["stp"] >= min(bs.GATE_BENCH, bs.GATE_XI) or r["name"] in owned_names]
    idx_owned = [i for i, r in enumerate(P) if r["name"] in owned_names]
    idx_owned_set = set(idx_owned)
    missing = set(owned_names) - {P[i]["name"] for i in idx_owned}
    if missing:
        print(f"  WARNING: owned players not found in the pool: {sorted(missing)}")

    prob = pulp.LpProblem("fpl_transfer", pulp.LpMaximize)
    x = {i: pulp.LpVariable(f"x{i}", cat="Binary") for i in range(len(P))}
    b = {i: pulp.LpVariable(f"b{i}", cat="Binary") for i in range(len(P))}
    own = {i: x[i] + b[i] for i in range(len(P))}

    hits = max(0, n_transfers - free_transfers) * HIT_COST
    EPS = 1e-4
    obj = (pulp.lpSum(P[i]["score"] * x[i] for i in range(len(P)))
           + EPS * pulp.lpSum(P[i]["stp"] * b[i] for i in range(len(P))))
    if CAPTAIN if captain is None else captain:
        obj += _captain_term(prob, P, x)
    prob += obj

    for i in range(len(P)):
        prob += x[i] + b[i] <= 1
        if P[i]["stp"] < bs.GATE_XI:
            prob += x[i] == 0
        # Bench gate for BUYS only - an owned player already below it stays
        # ownable, as before, or holding the current squad could be infeasible.
        if P[i]["stp"] < bs.GATE_BENCH and i not in idx_owned_set:
            prob += b[i] == 0

    # Budget: what you can spend is what you already own plus the bank.
    # coef[i] is the price used for player i in this constraint - REAL sell
    # price (_sell_price) for currently-owned players, current market price
    # for anyone else (what buying them costs). For an owned player who ends
    # up KEPT this choice is moot - own[i]=1 on both sides of the algebra
    # below cancels it out regardless of which price is used - so it only
    # ever actually bites on players who are SOLD, which is exactly where it
    # should. See optimise_transfers' own docstring for the derivation and
    # the bug this replaced.
    def _coef(i):
        if i in idx_owned_set:
            return _sell_price(bought_for.get(P[i]["name"], P[i]["price"]), P[i]["price"])
        return P[i]["price"]
    coef = {i: _coef(i) for i in range(len(P))}
    owned_value = sum(coef[i] for i in idx_owned)
    prob += pulp.lpSum(coef[i] * own[i] for i in range(len(P))) <= owned_value + bank

    # At most n_transfers players may LEAVE (exactly, if force=True) - so at
    # least (15 - n) must be kept, or precisely (15 - n) if forced.
    kept = pulp.lpSum(own[i] for i in idx_owned)
    if force:
        prob += kept == 15 - n_transfers
    else:
        prob += kept >= 15 - n_transfers

    prob += pulp.lpSum(own[i] for i in range(len(P))) == 15
    prob += pulp.lpSum(x[i] for i in range(len(P))) == XI_SIZE
    for pos, n in SQUAD.items():
        ii = [i for i in range(len(P)) if P[i]["pos"] == pos]
        prob += pulp.lpSum(own[i] for i in ii) == n
        lo, hi = FORMATION[pos]
        prob += pulp.lpSum(x[i] for i in ii) >= lo
        prob += pulp.lpSum(x[i] for i in ii) <= hi
    for club in {r["team"] for r in P}:
        ii = [i for i in range(len(P)) if P[i]["team"] == club]
        prob += pulp.lpSum(own[i] for i in ii) <= MAX_CLUB
        if max_att_per_club is not None:
            ii_att = [i for i in ii if P[i]["pos"] in ("MID", "FWD")]
            prob += pulp.lpSum(own[i] for i in ii_att) <= max_att_per_club

    _apply_role_rivals(prob, own, P, role_rivals)

    for pname, pteam in pin_in:
        idx = [i for i, r in enumerate(P) if (r["name"], r["team"]) == (pname, pteam)]
        if not idx:
            sys.exit(f"--force-in {pname}|{pteam} — not found in the pool")
        prob += own[idx[0]] == 1
    for pname, pteam in pin_out:
        idx = [i for i, r in enumerate(P) if (r["name"], r["team"]) == (pname, pteam)]
        if idx:  # not owning him already satisfies "out" trivially - nothing to pin
            prob += own[idx[0]] == 0

    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    if pulp.LpStatus[prob.status] != "Optimal":
        return None
    xi = [P[i] for i in range(len(P)) if x[i].value() > 0.5]
    bench = [P[i] for i in range(len(P)) if b[i].value() > 0.5]
    return xi, bench, hits


def show(xi, bench, obj):
    order = ["GKP", "DEF", "MID", "FWD"]
    form = "-".join(str(sum(1 for r in xi if r["pos"] == p)) for p in order[1:])
    spend_xi = sum(_cost(r) for r in xi)
    spend = spend_xi + sum(_cost(r) for r in bench)
    xp_xi = xi_xp(xi)
    cap = captain_of(xi) if CAPTAIN else None
    print(f"formation {form}   XI £{spend_xi:.1f}m   squad £{spend:.1f}m   "
          f"bank £{BUDGET-spend:.1f}m   XI {UNIT} {xp_xi:.2f}"
          + (f" (flat {xi_xp(xi, False):.2f} + captain {cap['score']:.2f})" if cap else "")
          + f"   bench avg starts {sum(r['stp'] for r in bench)/len(bench)*100:.0f}%\n")
    for r in sorted(xi, key=lambda r: (order.index(r["pos"]), -r["score"])):
        print(f"  {r['name'][:14]:<15}{r['pos']:<5}{r['team']:<5}£{r['price']:<5.1f}"
              f"{r['stp']*100:>4.0f}%   xP {r['score']:>5.2f}"
              + ("  (C)" if r is cap else "") + _q_mark(r))
    print("  --- bench ---")
    for r in sorted(bench, key=lambda r: order.index(r["pos"])):
        print(f"  {r['name'][:14]:<15}{r['pos']:<5}{r['team']:<5}£{r['price']:<5.1f}"
              f"{r['stp']*100:>4.0f}%   xP {r['score']:>5.2f}{_q_mark(r)}")


def _short_absence(sold):
    """A warning when a suggested sale is of someone marked down by a doubtful
    flag or automatic news: the gain then partly measures a short absence, and
    benching him may be the better answer. The same for someone ruled out: he is
    worth nothing for the WHOLE window, even if he is due back inside it."""
    gone = [r["name"] for r in sold if r.get("ok") is False]
    out = (f"{', '.join(gone)} counted as out for the whole window. Check the return date: "
           f"if it is soon, compare this with benching him.") if gone else None
    hit = [f"{r['name']} ({r.get('stp_pre_doubt', r.get('stp_pre_news')):.0%}->{r['stp']:.0%})"
           for r in sold if "stp_pre_doubt" in r or "stp_pre_news" in r]
    cut = (f"start rate marked down for now: {', '.join(hit)}. Part of this gain may be a "
           f"short absence, so compare it with benching him first.") if hit else None
    return " ".join(x for x in (out, cut) if x) or None


def _q_mark(r):
    """' (quarantine: stp)' when a Trello-overlay entry touched this row - so a
    scenario result never differs from Friday's fence without saying why."""
    fields = sorted({e["field"] for e in r.get("intel_applied", [])
                     if e.get("source") == "quarantine"})
    news = r.get("news")
    return ((f"   (quarantine: {', '.join(fields)})" if fields else "")
            + (f"   (NEWS: {news['kind']} GW{news['gw']})" if news else ""))


def transfer_mode(pool, n, allow_haaland, max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT,
                   free_transfers=1, role_rivals=(), pin_in=(), pin_out=()):
    """free_transfers default is 1 to match FPL's normal weekly accrual, but
    this MUST be overridden (--free-transfers N) whenever more than one is
    actually banked - found 6 Sep 2026 doing exactly that: this function
    never threaded the parameter through to optimise_transfers() at all, so
    every past run of `--transfers 2` (or higher) silently priced a -4 hit
    even in a week where 2 free transfers had deliberately been banked (see
    TEAM_CHANGE_LOG.md's 4 Sep 2026 entry, which held the week's transfer
    for exactly this reason - the bug means that plan's own eventual payoff
    would have been under-valued by 4 points had this not been caught before
    the GW4 decision it was banked for)."""
    owned = set(CURRENT_SQUAD)
    base = [r for r in pool if r["name"] in owned]
    # Baseline: best XI from the squad already owned, AS OWNED - never run
    # through max_att_per_club. That preference governs what gets BOUGHT; a
    # squad assembled before the preference existed (or under FPL's own
    # weaker 3-per-club rule) can already breach a stricter, later-added one.
    # Forcing k=0 through the same cap would make "make no changes" itself
    # infeasible and hide the real answer - whether a transfer is worth it.
    res0 = optimise_transfers(pool, owned, BANK, 0, allow_haaland, max_att_per_club=None)
    if not res0:
        sys.exit("current squad is infeasible under the base constraints — check CURRENT_SQUAD")
    xi0 = xi_xp(res0[0])
    print(f"current squad   XI {UNIT} {xi0:.2f}   bank £{BANK:.1f}m"
          + (f"   captain (implied) {captain_of(res0[0])['name']}" if CAPTAIN else "") + "\n")
    owned_rows = {r["name"]: r for r in res0[0] + res0[1]}
    RESULT.update(mode="transfers", current_xi_xp=round(xi0, 4), bank=BANK,
                  free_transfers=free_transfers, transfers=[],
                  pinned={"in": [list(p) for p in pin_in], "out": [list(p) for p in pin_out]})

    if max_att_per_club is not None:
        club_b, breach = _max_attackers_from_one_club(res0[0] + res0[1])
        if breach > max_att_per_club:
            print(f"  NOTE: current squad already holds {breach} attackers from "
                  f"{club_b} - over the {max_att_per_club}/club preference. Options "
                  f"below still enforce the cap on the resulting squad, so clearing "
                  f"the breach may be forced into whichever move is shown, or may "
                  f"need more transfers than are free this week.\n")

    if free_transfers != 1:
        print(f"  free transfers this week: {free_transfers} (overridden from the "
              f"1-per-week default via --free-transfers)\n")

    if role_rivals:
        for group in role_rivals:
            already_own = [f"{pn}|{pt}" for pn, pt in group if pn in owned]
            print(f"  ROLE RIVALS (at most 1 may be owned): "
                  f"{[f'{pn}|{pt}' for pn, pt in group]}"
                  + (f" — currently own {already_own}" if already_own else "") + "\n")

    if pin_in or pin_out:
        print(f"  PINNED: force IN {list(pin_in)}, force OUT {list(pin_out)} — "
              f"the remaining budget/transfers are optimised around this\n")
    # A pin the current squad breaks (sell someone owned, buy someone not
    # owned) rules holding out, so every k is a FORCED move and a gain below
    # MIN_GAIN is its cost, not a tie. Found 22 Oct 2026: --force-out
    # B.Fernandes printed "HOLD ... a tie, not an upgrade" for a -1.66 xP/GW
    # sale, hiding the one number the run was asked for.
    forced = (any(pn in owned for pn, _ in pin_out)
              or any(pn not in owned for pn, _ in pin_in))

    for k in range(1, n + 1):
        res = optimise_transfers(pool, owned, BANK, k, allow_haaland, max_att_per_club,
                                  free_transfers=free_transfers, role_rivals=role_rivals,
                                  pin_in=pin_in, pin_out=pin_out)
        if not res:
            print(f"  {k} transfer(s): infeasible"
                  + (f" — {max_att_per_club}/club cap cannot be met in {k} move(s)"
                     if max_att_per_club is not None else ""))
            RESULT["transfers"].append({"k": k, "verdict": "INFEASIBLE"})
            continue
        xi, bench, hits = res
        gain = xi_xp(xi) - xi0
        out = sorted(owned - {r["name"] for r in xi + bench})
        inn = sorted({r["name"] for r in xi + bench} - owned)
        new_rows = {r["name"]: r for r in xi + bench}
        sells = {n: _sell_price(BOUGHT_FOR.get(n, owned_rows[n]["price"]),
                                owned_rows[n]["price"]) for n in out}
        rec = {"k": k, "gain_xp90": round(gain, 4), "hits": hits,
               "out": [_pj(owned_rows[n], sells[n]) for n in out],
               "in": [_pj(new_rows[n]) for n in inn],
               "bank_after": round(BANK + sum(sells.values())
                                   - sum(new_rows[n]["price"] for n in inn), 1),
               "captain": captain_of(xi)["name"] if CAPTAIN else None}
        RESULT["transfers"].append(rec)

        # MIN_GAIN guards against the epsilon bench tiebreak surfacing as a
        # "transfer". A swap worth 0.00 xP is not a recommendation - it is the
        # solver breaking a tie, and reporting it as a move would be noise.
        MIN_GAIN = 0.01
        if not inn or (gain < MIN_GAIN and not forced):
            print(f"  {k} transfer(s): no gain above {MIN_GAIN} {UNIT} — HOLD")
            if inn:
                print(f"      (solver is indifferent between {out} and {inn};"
                      f" a tie, not an upgrade)")
            rec["verdict"] = "HOLD"
            continue
        if gain < MIN_GAIN:
            # Forced by the pin: the least-bad version of a move holding can't avoid.
            print(f"  {k} transfer(s): {gain:+.2f} {UNIT}"
                  + (f"  (hit −{hits})" if hits else "  (free)")
                  + "  — FORCED by the pin, a cost against holding, not a recommendation")
            print(f"      OUT {out}  ->  IN {inn}"
                  + (f"   captain (implied) {rec['captain']}" if rec["captain"] else ""))
            print(f"      over a 5-GW hold: {gain*5 - hits:+.1f} pts net vs holding — never breaks even")
            print(f"      bank after: £{rec['bank_after']:.1f}m")
            rec.update(verdict="FORCED", net_5gw=round(gain * 5 - hits, 2), breakeven_gws=None)
            continue

        print(f"  {k} transfer(s): +{gain:.2f} {UNIT}"
              + (f"  (hit −{hits})" if hits else "  (free)"))
        print(f"      OUT {out}  ->  IN {inn}"
              + (f"   captain (implied) {rec['captain']}" if rec["captain"] else ""))
        rec["note"] = _short_absence([owned_rows[n] for n in out])
        if rec["note"]:
            print(f"      CHECK: {rec['note']}")
        rec.update(verdict="MOVE", net_5gw=round(gain * 5 - hits, 2),
                   breakeven_gws=round(hits / gain, 2) if hits else 0.0)
        if hits:
            be = hits / gain
            print(f"      breakeven after {be:.1f} gameweeks held — "
                  f"{'worth it' if be <= 5 else 'NOT worth the hit on a normal hold'}")
        print(f"      over a 5-GW hold: {gain*5 - hits:+.1f} pts net")
        print(f"      bank after: £{rec['bank_after']:.1f}m")

    _price_transfer_preferences(pool, owned, n, allow_haaland, max_att_per_club,
                                free_transfers, role_rivals, pin_in, pin_out)


def _price_transfer_preferences(pool, owned, n, allow_haaland, max_att_per_club,
                                free_transfers, role_rivals, pin_in, pin_out):
    """PRICE OF THE PREFERENCE for transfer mode - rebuild mode's two blocks
    in main() had no transfer-mode equivalent, so the weekly run never said
    what the standing preferences cost. Each axis is relaxed alone, holding
    the other fixed, at the largest move count asked for: the best XI xP/90
    reachable in up to n transfers with the preference held vs relaxed."""
    def best(ah, cap):
        res = optimise_transfers(pool, owned, BANK, n, ah, cap,
                                 free_transfers=free_transfers, role_rivals=role_rivals,
                                 pin_in=pin_in, pin_out=pin_out)
        return None if not res else (xi_xp(res[0]), res[0] + res[1])

    held = best(allow_haaland, max_att_per_club)
    costs = {}
    print(f"\n--- PRICE OF THE PREFERENCES (transfer mode, up to {n} transfer(s)) ---")
    if held is None:
        print("  not priced - the held problem is infeasible")
        RESULT["preference_costs"] = costs
        return
    for key, label, active, relaxed_args in (
            ("no_haaland", "no Haaland", not allow_haaland, (True, max_att_per_club)),
            ("max_attackers_per_club", f"max {max_att_per_club} attackers/club",
             max_att_per_club is not None, (allow_haaland, None))):
        if not active:
            print(f"  {label:<26}: not active this run")
            costs[key] = {"active": False}
            continue
        relaxed = best(*relaxed_args)
        if relaxed is None:
            print(f"  {label:<26}: relaxed problem infeasible - not priced")
            costs[key] = {"active": True, "cost_xp90": None}
            continue
        cost = relaxed[0] - held[0]
        forgone = sorted({r["name"] for r in relaxed[1]} - {r["name"] for r in held[1]})
        print(f"  {label:<26}: {cost:.2f} {UNIT}  (relaxed {relaxed[0]:.2f} vs held "
              f"{held[0]:.2f})" + (f"  relaxed would own {forgone}"
                                   if cost > 1e-6 and forgone else ""))
        costs[key] = {"active": True, "cost_xp90": round(cost, 4),
                      "relaxed_xp90": round(relaxed[0], 4), "held_xp90": round(held[0], 4),
                      "relaxed_would_own": forgone}
    RESULT["preference_costs"] = costs


def _fixture_scale(pool):
    """Apply fixture_adjust and swap the objective to xP_adj. Mutates pool."""
    import importlib.util as _il
    _sp = _il.spec_from_file_location("fa", os.path.join(HERE, "fixture_adjust.py"))
    fa = _il.module_from_spec(_sp); _sp.loader.exec_module(fa)
    fa.refresh_if_stale()
    fa.adjust(pool)
    for r in pool:
        r["score"] = r["xp_adj"]
    return fa


def compare_intel(allow_haaland, season_starts, use_fixtures, n_transfers,
                   max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT):
    """WITH vs WITHOUT ROLE_INTEL.md adjustments, in one run.

    Mirrors the "PRICE OF THE PREFERENCE" pattern already used for the
    no-Haaland preference below - report the cost/gain of a choice rather than
    silently baking it in. Two independent pools are built (bs.load(intel=...)
    takes an explicit override for exactly this) so nothing here duplicates
    the adjustment logic itself - that stays in intel_adjust.py, single source.
    """
    print("=== INTEL COMPARISON — WITH vs WITHOUT ROLE_INTEL.md adjustments ===\n")
    pool_off = bs.load(season_starts=season_starts, intel=False, estimator=ESTIMATOR_DEFAULT)
    pool_on = bs.load(season_starts=season_starts, intel=True, estimator=ESTIMATOR_DEFAULT)
    if use_fixtures:
        _fixture_scale(pool_off)
        _fixture_scale(pool_on)
        print(f"objective: xP_adj (opponent-adjusted, GW1-4)\n")

    if n_transfers is not None:
        print("--- WITHOUT intel ---")
        transfer_mode(pool_off, n_transfers, allow_haaland, max_att_per_club)
        print("\n--- WITH intel ---")
        transfer_mode(pool_on, n_transfers, allow_haaland, max_att_per_club)
        return

    xi_off, bench_off, _ = optimise(pool_off, allow_haaland, max_att_per_club)
    xi_on, bench_on, _ = optimise(pool_on, allow_haaland, max_att_per_club)
    xp_off = xi_xp(xi_off)
    xp_on = xi_xp(xi_on)
    out = sorted({r["name"] for r in xi_off + bench_off}
                 - {r["name"] for r in xi_on + bench_on})
    inn = sorted({r["name"] for r in xi_on + bench_on}
                 - {r["name"] for r in xi_off + bench_off})
    print(f"XI {UNIT} WITHOUT intel: {xp_off:.2f}")
    print(f"XI {UNIT} WITH intel:    {xp_on:.2f}   ({xp_on - xp_off:+.2f})")
    if out or inn:
        print(f"  OUT (without -> with): {out}")
        print(f"  IN  (without -> with): {inn}")
    else:
        print("  Same 15 players either way — intel moved rates but not who "
              "gets picked at this budget.")


def compare_estimators(allow_haaland, season_starts, use_fixtures, n_transfers,
                        max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT,
                        estimators=("prior", "raw", "shrunk")):
    """prior vs raw vs shrunk (or any subset/order of them), in one run.

    Generalises compare_intel()'s WITH/WITHOUT pattern to three options
    instead of two - one independent pool per estimator (bs.load(estimator=...)
    takes an explicit override for exactly this), diffed against the first
    named estimator as baseline. This is the sanity-check tool for the GW3
    dry run and the GW5 review (see METHODOLOGY_ALTERNATIVES.md A0.2
    "Phase 2"). If the live bootstrap-static fetch fails (no network - true
    in this session's sandbox), raw/shrunk both fall back to prior-only and
    this will correctly report no difference from prior; that is
    build_squad.load()'s designed degrade-safe behaviour, not a bug in the
    comparison.
    """
    print(f"=== ESTIMATOR COMPARISON — {' vs '.join(estimators)} ===\n")
    pools = {e: bs.load(season_starts=season_starts, estimator=e) for e in estimators}
    if use_fixtures:
        for p in pools.values():
            _fixture_scale(p)
        print(f"objective: xP_adj (opponent-adjusted, GW1-4)\n")

    if n_transfers is not None:
        for e in estimators:
            print(f"--- {e} ---")
            transfer_mode(pools[e], n_transfers, allow_haaland, max_att_per_club)
            print()
        return

    picks = {}
    for e in estimators:
        xi, bench, _ = optimise(pools[e], allow_haaland, max_att_per_club)
        picks[e] = (xi, bench)
        print(f"XI {UNIT} [{e:>6}]: {xi_xp(xi):.2f}")

    base = estimators[0]
    base_names = {r["name"] for r in picks[base][0] + picks[base][1]}
    for e in estimators[1:]:
        names = {r["name"] for r in picks[e][0] + picks[e][1]}
        out, inn = sorted(base_names - names), sorted(names - base_names)
        if out or inn:
            print(f"\n{base} -> {e}:")
            print(f"  OUT: {out}")
            print(f"  IN:  {inn}")
        else:
            print(f"\n{base} -> {e}: same 15 players — the estimator moved "
                  f"rates but not who gets picked at this budget (or the "
                  f"live fetch found nothing to move - check for a "
                  f"fetch-failed warning above).")


def compare_shrink(allow_haaland, season_starts, use_fixtures, n_transfers,
                    max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT):
    """Legacy alias for compare_estimators(estimators=("prior", "shrunk")) -
    kept so the --compare-shrink flag documented in METHODOLOGY_ALTERNATIVES.md
    keeps working unchanged."""
    compare_estimators(allow_haaland, season_starts, use_fixtures, n_transfers,
                        max_att_per_club, estimators=("prior", "shrunk"))


def compare_start_weighted(allow_haaland, season_starts, use_fixtures, n_transfers,
                           max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT, estimator=ESTIMATOR_DEFAULT,
                           intel=True, stp_estimator=None):
    """--compare-start-weighted: the per-90 objective (75% XI gate) against
    stp x xP per gameweek (START_WEIGHTED_XI_FLOOR), same pool otherwise. The
    two XI totals are in different units - compare the moves, not the numbers."""
    global UNIT
    import copy
    print("=== OBJECTIVE COMPARISON — xP/90 with 75% gate vs start-weighted xP/GW (A0.5) ===\n")
    base = bs.load(season_starts=season_starts, estimator=estimator, intel=intel,
                   stp_estimator=stp_estimator)
    if use_fixtures:
        _fixture_scale(base)
    weighted = start_weight(copy.deepcopy(base))
    gate_keep = bs.GATE_XI
    try:
        for label, pool, gate, unit in (("per-90, 75% XI gate", base, gate_keep, "xP/90"),
                                        ("start-weighted, per GW", weighted,
                                         START_WEIGHTED_XI_FLOOR, "xP/GW")):
            bs.GATE_XI, UNIT = gate, unit
            print(f"--- {label} (XI gate {gate:.0%}) ---")
            if n_transfers is not None:
                transfer_mode(pool, n_transfers, allow_haaland, max_att_per_club)
            else:
                xi, bench, _ = optimise(pool, allow_haaland, max_att_per_club)
                show(xi, bench, None)
            print()
    finally:
        bs.GATE_XI, UNIT = gate_keep, "xP/90"


def compare_stp(allow_haaland, season_starts, use_fixtures, n_transfers,
                max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT, estimator=ESTIMATOR_DEFAULT,
                intel=True):
    """--compare-stp: start rate on the 2025/26 prior vs shrunk with live
    2026/27 starts (roadmap A0.2), same everything else. stp only moves the
    XI/bench gates, so any difference here is who became eligible or not."""
    print("=== START-RATE COMPARISON — prior vs shrunk (A0.2) ===\n")
    pools = {m: bs.load(season_starts=season_starts, estimator=estimator, intel=intel,
                        stp_estimator=m) for m in ("prior", "shrunk")}
    if use_fixtures:
        for p in pools.values():
            _fixture_scale(p)
    if n_transfers is not None:
        for m in ("prior", "shrunk"):
            print(f"--- stp {m} ---")
            transfer_mode(pools[m], n_transfers, allow_haaland, max_att_per_club)
            print()
        return
    picks = {}
    for m in ("prior", "shrunk"):
        xi, bench, _ = optimise(pools[m], allow_haaland, max_att_per_club)
        picks[m] = {r["name"] for r in xi + bench}
        print(f"XI {UNIT} [stp {m:>6}]: {xi_xp(xi):.2f}")
    out, inn = sorted(picks["prior"] - picks["shrunk"]), sorted(picks["shrunk"] - picks["prior"])
    print(f"\nprior -> shrunk: OUT {out}  IN {inn}" if out or inn
          else "\nprior -> shrunk: same 15 players.")


def _armband_value(pool, names):
    """(best XI value with an armband, that XI) for a FIXED 15 - the yardstick
    --compare-captain scores both answers on. n=0, so the budget cannot bind
    and the solve only picks the XI and the captain."""
    res = optimise_transfers(pool, set(names), 0.0, 0, allow_haaland=True,
                             max_att_per_club=None, captain=True)
    return (xi_xp(res[0], True), res[0]) if res else (None, None)


def compare_captain(pool, n_transfers, allow_haaland, max_att_per_club=MAX_ATT_PER_CLUB_DEFAULT,
                    role_rivals=(), free_transfers=1, pin_in=(), pin_out=()):
    """--compare-captain: the flat XI objective (--no-captain) against the
    captain-aware one, on the pool _main() built - same estimator, fixtures,
    start weighting, gates and preferences. The two runs print in their own
    units (flat vs incl. captain), so the summary re-scores BOTH squads the
    same way - best XI from that 15 with an armband - and the gap is what
    choosing the squad with captaincy in mind is worth, not a unit change."""
    global CAPTAIN
    keep = CAPTAIN
    squads = {}
    print("=== OBJECTIVE COMPARISON — flat XI sum vs XI + captain ===\n")
    try:
        for label, flag in (("captain-blind (flat XI sum, --no-captain)", False),
                            ("captain-aware (XI sum + captain, default)", True)):
            CAPTAIN = flag
            print(f"--- {label} ---")
            if n_transfers is not None:
                transfer_mode(pool, n_transfers, allow_haaland, max_att_per_club,
                              free_transfers=free_transfers, role_rivals=role_rivals,
                              pin_in=pin_in, pin_out=pin_out)
                squads[flag] = {}
                for k in range(1, n_transfers + 1):
                    res = optimise_transfers(pool, set(CURRENT_SQUAD), BANK, k, allow_haaland,
                                             max_att_per_club, free_transfers=free_transfers,
                                             role_rivals=role_rivals, pin_in=pin_in,
                                             pin_out=pin_out)
                    squads[flag][k] = res and {r["name"] for r in res[0] + res[1]}
            else:
                xi, bench, obj = optimise(pool, allow_haaland, max_att_per_club,
                                          role_rivals=role_rivals)
                show(xi, bench, obj)
                squads[flag] = {None: {r["name"] for r in xi + bench}}
            print()
    finally:
        CAPTAIN = keep

    print("--- SUMMARY: both squads scored the same way (best XI + armband, "
          f"{UNIT}) ---")
    if n_transfers is not None:
        v0, xi0 = _armband_value(pool, CURRENT_SQUAD)
        print(f"  hold (current squad)        : {v0:.2f}   captain {captain_of(xi0)['name']}")
    for k in squads[True]:
        blind, aware = squads[False][k], squads[True][k]
        tag = "wildcard" if k is None else f"{k} transfer(s)"
        if not blind or not aware:
            print(f"  {tag}: infeasible under one objective - nothing to compare")
            continue
        vb, xb = _armband_value(pool, blind)
        va, xa = _armband_value(pool, aware)
        print(f"  {tag:<28}: captain-blind {vb:.2f} (C {captain_of(xb)['name']})   "
              f"captain-aware {va:.2f} (C {captain_of(xa)['name']})   "
              f"worth {va - vb:+.2f}")
        if blind == aware:
            print(f"      same 15 players - the captain term changes nothing here.")
        else:
            print(f"      captain-blind only: {sorted(blind - aware)}")
            print(f"      captain-aware only: {sorted(aware - blind)}")


def _load_tq():
    _sp = importlib.util.spec_from_file_location("tq", os.path.join(HERE, "trello_quarantine.py"))
    mod = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(mod)
    return mod


def _install_quarantine(allow_fallback):
    """Fetch + parse the board and install the overlay on build_squad's OWN
    intel_adjust instance (bs.ia) - importlib gives every loader a separate
    module object, so installing it anywhere else would silently do nothing."""
    tq = _load_tq()
    try:
        board = tq.fetch_board()
    except tq.QuarantineUnavailable as e:
        if not allow_fallback:
            sys.exit(f"QUARANTINE UNAVAILABLE: {e}\n"
                     f"Refusing to run fence-only while --quarantine is set - the "
                     f"output would look like an overlay answer and not be one. "
                     f"Pass --allow-fence-only-fallback to run fence-only anyway.")
        print("=" * 70)
        print("QUARANTINE REQUESTED BUT NOT APPLIED (--allow-fence-only-fallback)")
        print(f"  {e}")
        print("Everything below is FENCE-ONLY, identical to a run without --quarantine.")
        print("=" * 70 + "\n")
        return
    entries, warnings = tq.parse_board(board, bs.ia.MULT_FIELDS, bs.ia.SET_FIELDS)
    for w in warnings:
        print(f"  {w}", file=sys.stderr)
    bs.ia.set_overlay(entries, resolver=tq.resolve)
    import auto_news
    news_line = auto_news.install(bs.ia, board)
    print("=" * 70)
    print(f"QUARANTINE OVERLAY ACTIVE (--quarantine) - {len(entries)} ticked Trello "
          f"decision(s) read live, layered on ROLE_INTEL.md for THIS RUN ONLY.")
    print("Nothing is written anywhere. Rows it touches are marked (quarantine).")
    print(news_line)
    print("=" * 70 + "\n")


def _print_quarantine_status():
    tq = _load_tq()
    fence, gw = bs.ia.load_adjustments(), bs.ia._current_gw()
    entries = bs.ia.overlay_entries()
    if not entries:
        print("QUARANTINE: nothing ticked - apart from any automatic news above, this "
              "run is identical to fence-only.\n")
        return
    print(f"QUARANTINE vs fence, target GW{gw}:")
    for e in entries:
        print(f"  {e['player'][:14]:<15}{e['team']:<5}{e['field']:<8}"
              f"{tq._effect_str(e):<12}GWs {e['gws_raw']:<6}{tq.status(e, fence, gw)}")
    print()


def _parse_pins(flag):
    """--force-in / --force-out "Name:TEAM", repeatable - same syntax as
    scenario_squad.py, which had these while this file (the weekly tool) did not."""
    out = []
    for i, a in enumerate(sys.argv):
        if a == flag:
            pname, _, pteam = sys.argv[i + 1].partition(":")
            if not pteam:
                sys.exit(f"{flag} entry {sys.argv[i+1]!r} must be Name:TEAM")
            out.append((pname, pteam))
    return out


def main():
    """--json PATH writes RESULT after a normal run (single-mode runs only;
    the --compare-* modes print several answers and leave RESULT partial)."""
    json_path = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    _main()
    if json_path:
        with open(json_path, "w", encoding="utf-8") as fh:
            json.dump(RESULT, fh, indent=1, default=list)


def _main():
    global BUDGET, _OWNED_COEF, UNIT, CAPTAIN
    # Haaland is allowed by default since 16 Sep 2026; --no-haaland opts back
    # in to the old preference. --haaland is accepted and ignored.
    allow_haaland = "--no-haaland" not in sys.argv
    if "--budget" in sys.argv and "--transfers" in sys.argv:
        sys.exit("--budget applies to wildcard/rebuild mode only - transfer mode's "
                 "budget is always the sale proceeds plus the bank.")
    if "--gate" in sys.argv:
        bs.GATE_XI = float(sys.argv[sys.argv.index("--gate") + 1])
    # A0.5 - see START_WEIGHTED_XI_FLOOR. --gate still wins if given. Default
    # on; --per90 opts out; --start-weighted is accepted and changes nothing.
    start_weighted = START_WEIGHTED_DEFAULT and "--per90" not in sys.argv
    gate_xi_per90 = bs.GATE_XI                    # for --compare-start-weighted
    # Captain term - see CAPTAIN_DEFAULT. Set before every dispatch so the
    # compare modes below value a XI the same way the main run does.
    if "--no-captain" in sys.argv and "--compare-captain" in sys.argv:
        sys.exit("--compare-captain already runs both objectives; drop --no-captain.")
    CAPTAIN = CAPTAIN_DEFAULT and "--no-captain" not in sys.argv
    if start_weighted:
        UNIT = "xP/GW"
        if "--gate" not in sys.argv:
            bs.GATE_XI = START_WEIGHTED_XI_FLOOR

    # Concentration preference: same treatment as --haaland above - overridable
    # (--max-attackers-per-club N) or clearable (--no-max-attackers-per-club),
    # never silently different from what gets printed and reported below.
    if "--no-max-attackers-per-club" in sys.argv:
        max_att_per_club = None
    elif "--max-attackers-per-club" in sys.argv:
        max_att_per_club = int(sys.argv[sys.argv.index("--max-attackers-per-club") + 1])
    else:
        max_att_per_club = MAX_ATT_PER_CLUB_DEFAULT

    # Role rivals: repeatable flag, one group per occurrence -
    # --role-rivals "Name:TEAM,Name2:TEAM2" - see ROLE_RIVALS_DEFAULT's
    # comment for why this has no standing default. No price-of-the-
    # preference report, unlike the two above - see that comment for why.
    role_rivals = []
    for i, a in enumerate(sys.argv):
        if a == "--role-rivals":
            group = set()
            for entry in sys.argv[i + 1].split(","):
                pname, _, pteam = entry.strip().partition(":")
                if not pteam:
                    sys.exit(f"--role-rivals entry {entry!r} must be Name:TEAM")
                group.add((pname, pteam))
            role_rivals.append(group)

    # TRELLO QUARANTINE OVERLAY - see trello_quarantine.py. Handled before
    # every dispatch below so the compare modes see the same overlay too.
    if "--quarantine-report" in sys.argv:
        tq = _load_tq()
        try:
            tq.report(bs.ia, bs)
        except tq.QuarantineUnavailable as e:
            sys.exit(f"QUARANTINE UNAVAILABLE: {e}")
        return
    if "--quarantine" in sys.argv:
        if "--no-intel" in sys.argv:
            sys.exit("--quarantine layers ticked Trello decisions ON TOP of the "
                     "ROLE_INTEL fence; it cannot combine with --no-intel.")
        _install_quarantine("--allow-fence-only-fallback" in sys.argv)

    if "--compare-intel" in sys.argv:
        n_transfers = (int(sys.argv[sys.argv.index("--transfers") + 1])
                       if "--transfers" in sys.argv else None)
        compare_intel(allow_haaland, "--season-starts" in sys.argv,
                      "--fixtures" in sys.argv, n_transfers, max_att_per_club)
        return

    if "--compare-shrink" in sys.argv:
        n_transfers = (int(sys.argv[sys.argv.index("--transfers") + 1])
                       if "--transfers" in sys.argv else None)
        compare_shrink(allow_haaland, "--season-starts" in sys.argv,
                       "--fixtures" in sys.argv, n_transfers, max_att_per_club)
        return

    if "--compare-start-weighted" in sys.argv:
        n_transfers = (int(sys.argv[sys.argv.index("--transfers") + 1])
                       if "--transfers" in sys.argv else None)
        est = sys.argv[sys.argv.index("--estimator") + 1] if "--estimator" in sys.argv else ESTIMATOR_DEFAULT
        stp = (sys.argv[sys.argv.index("--stp-estimator") + 1]
               if "--stp-estimator" in sys.argv else None)
        bs.GATE_XI = gate_xi_per90
        compare_start_weighted(allow_haaland, "--season-starts" in sys.argv,
                               "--fixtures" in sys.argv, n_transfers, max_att_per_club,
                               estimator=est, intel="--no-intel" not in sys.argv,
                               stp_estimator=stp)
        return

    if "--compare-stp" in sys.argv:
        n_transfers = (int(sys.argv[sys.argv.index("--transfers") + 1])
                       if "--transfers" in sys.argv else None)
        est = sys.argv[sys.argv.index("--estimator") + 1] if "--estimator" in sys.argv else ESTIMATOR_DEFAULT
        compare_stp(allow_haaland, "--season-starts" in sys.argv, "--fixtures" in sys.argv,
                    n_transfers, max_att_per_club, estimator=est,
                    intel="--no-intel" not in sys.argv)
        return

    if "--compare-estimators" in sys.argv:
        n_transfers = (int(sys.argv[sys.argv.index("--transfers") + 1])
                       if "--transfers" in sys.argv else None)
        compare_estimators(allow_haaland, "--season-starts" in sys.argv,
                            "--fixtures" in sys.argv, n_transfers, max_att_per_club)
        return

    if "--compare-positional" in sys.argv:       # TEST estimator, 17 Nov 2026
        n_transfers = (int(sys.argv[sys.argv.index("--transfers") + 1])
                       if "--transfers" in sys.argv else None)
        compare_estimators(allow_haaland, "--season-starts" in sys.argv,
                            "--fixtures" in sys.argv, n_transfers, max_att_per_club,
                            estimators=("shrunk", "positional"))
        return

    # Parses its own argv now (architecture review candidate #3) rather than
    # relying on build_squad's ambient USE_INTEL default — this file IS the
    # entry point, so this was already correct in practice, but an explicit
    # local variable is the real fix, not a coincidence of shared argv.
    use_intel = "--no-intel" not in sys.argv
    # Tier-1 override, so it is parsed here rather than left to build_squad's
    # ambient USE_CONTAM_FILTER - same reasoning as use_intel above.
    exclude_contam = "--allow-contaminated" not in sys.argv
    if "--no-newcomers" in sys.argv:          # see build_squad.USE_NEWCOMERS
        bs.USE_NEWCOMERS = False
    if "--no-doubt-rule" in sys.argv:         # see build_squad.USE_DOUBT_RULE
        bs.USE_DOUBT_RULE = False
    # --estimator {prior,raw,shrunk} is the primary interface; --shrunk-priors
    # kept as a legacy alias for --estimator shrunk (see the module docstring).
    if "--estimator" in sys.argv:
        estimator = sys.argv[sys.argv.index("--estimator") + 1]
    elif "--shrunk-priors" in sys.argv:
        estimator = "shrunk"
    else:
        estimator = ESTIMATOR_DEFAULT             # "shrunk" since 22 Oct 2026
    if estimator not in bs.ESTIMATOR_CHOICES:
        sys.exit(f"--estimator must be one of {bs.ESTIMATOR_CHOICES}, got {estimator!r}")
    # Start rate (roadmap A0.2) - its own switch, separate from --estimator,
    # which governs the per-90 rates only. See build_squad.STP_ESTIMATOR_DEFAULT.
    stp_estimator = (sys.argv[sys.argv.index("--stp-estimator") + 1]
                     if "--stp-estimator" in sys.argv else bs.STP_ESTIMATOR_DEFAULT)
    if stp_estimator not in bs.STP_ESTIMATOR_CHOICES:
        sys.exit(f"--stp-estimator must be one of {bs.STP_ESTIMATOR_CHOICES}, got {stp_estimator!r}")
    pool = bs.load(season_starts="--season-starts" in sys.argv, intel=use_intel,
                   estimator=estimator, exclude_contaminated=exclude_contam,
                   stp_estimator=stp_estimator)
    if not exclude_contam:
        # Loud, and above the intel line, because this is not a tuning knob -
        # it readmits players whose rates describe a club they have left. The
        # numbers below are not wrong for those players, they are
        # INAPPLICABLE (SELECTION_FRAMEWORK.md Tier 1).
        print("=" * 70)
        print("CONTAMINATED PRIORS ADMITTED (--allow-contaminated)")
        print("The fenced movers are back in the pool. Their rates describe the")
        print("club they LEFT, so any xP shown for them is not a weaker estimate")
        print("- it is inapplicable. Use this to see what a player would be")
        print("worth if his record transferred, never as a recommendation.")
        print("=" * 70 + "\n")
    if use_intel:
        print("INTEL: ROLE_INTEL.md `adjustments` fence is ACTIVE (default since "
              "13 Aug 2026 - pass --no-intel to disable)\n")
        if bs.ia.overlay_active():
            _print_quarantine_status()
    else:
        print("INTEL: DISABLED (--no-intel) - stp/xg90/etc. are the raw, "
              "ROLE_INTEL-blind numbers\n")
    est_note = {
        "prior": "PRIOR — 2025/26 season only (--estimator prior). Not the default "
                 "since 22 Oct 2026; shrunk is.",
        "raw": f"RAW — live 2026/27 per-90 rates only, gated at "
               f"{bs.scoring.MIN_N90_RAW:.1f} n90, no blending (--estimator raw).",
        "shrunk": "SHRUNK — Bayesian blend of the 2025/26 prior and live "
                  "2026/27 rates (default since 22 Oct 2026). See METHODOLOGY_ALTERNATIVES.md "
                  "A0.2 'Phase 2'. --estimator prior for 2025/26 rates only.",
        "positional": "POSITIONAL — TEST estimator (17 Nov 2026), opt-in: per-position "
                      "shrinkage targets (DEF attacking rates -> team x position, MID "
                      "sparse -> team x position, else own-last-season blend). See "
                      "build_squad._apply_positional / TEAM_CHANGE_LOG proposal 5. "
                      "A comparison, not the weekly answer.",
    }[estimator]
    print(f"ESTIMATOR: {est_note}\n")
    print("START RATE: " + ({
        "prior": "PRIOR — last 16 GWs of 2025/26 only (--stp-estimator prior). The "
                 "default is shrunk since 16 Sep 2026 (roadmap A0.2).",
        "shrunk": "SHRUNK — 2025/26 last-16 prior blended with 2026/27 starts per team "
                  "match, k per position (default since 16 Sep 2026, roadmap A0.2). Moves "
                  "the XI/bench gates only, not xP. --stp-estimator prior to compare."}[stp_estimator]) + "\n")
    RESULT["meta"] = {
        "estimator": estimator, "stp_estimator": stp_estimator, "intel": use_intel,
        "quarantine": bool(use_intel and bs.ia.overlay_active()),
        "quarantine_entries": len(bs.ia.overlay_entries()) if use_intel else 0,
        "allow_contaminated": not exclude_contam, "fixtures": "--fixtures" in sys.argv,
        "live_gw": bs._live_gw_cache, "gate_xi": bs.GATE_XI,
        "preferences": {"no_haaland": not allow_haaland,
                        "max_attackers_per_club": max_att_per_club},
        "role_rivals": [sorted(g) for g in role_rivals],
    }
    if "--fixtures" in sys.argv:
        # Swap the objective from flat xP to opponent-adjusted xP over the
        # window. Everything else - gates, constraints, bench rule - is
        # unchanged, so any difference in the squad is attributable to fixtures
        # and nothing else.
        import importlib.util as _il
        _sp = _il.spec_from_file_location("fa", os.path.join(HERE, "fixture_adjust.py"))
        fa = _il.module_from_spec(_sp); _sp.loader.exec_module(fa)
        fa.refresh_if_stale()
        fa.adjust(pool)
        for r in pool:
            r["score"] = r["xp_adj"]
        # The window's own stamp, not a hardcoded "GW1" — see
        # fixture_adjust.window_label().
        print(f"OBJECTIVE: xP_adj over {fa.window_label()}, {fa.weights_label()} "
              f"(opponent-adjusted; workload scaling "
              f"{'on' if fa.SCALE_WORKLOAD else 'off'})")
        RESULT["meta"]["window"] = {"label": fa.window_label(),
                                    "generated_for_gw": fa.window_gws()[0],
                                    "horizon": fa.window_gws()[1],
                                    "gw_weights": (fa.active_window()[2] or {}).get("gw_weights")}
        RESULT["meta"]["live_gw"] = bs._live_gw_cache
    if start_weighted:
        start_weight(pool)
        print(f"OBJECTIVE UNIT: START-WEIGHTED (A0.5, default since 16 Sep 2026) - score = "
              f"start rate x {'xP_adj' if '--fixtures' in sys.argv else 'xP'}, in xP per "
              f"GAMEWEEK; XI gate is a {bs.GATE_XI:.0%} floor, bench {bs.GATE_BENCH:.0%}. Not "
              f"comparable with xP/90 figures; --per90 for the old objective.")
    else:
        print("OBJECTIVE UNIT: xP/90 with the 75% XI gate (--per90). Not the default since "
              "16 Sep 2026.")
    print("OBJECTIVE TERM: " + ("XI + CAPTAIN (default since 22 Oct 2026) - the XI's top "
                                "scorer counts twice; one armband for the whole window. "
                                "--no-captain for the flat XI sum." if CAPTAIN else
                                "FLAT XI SUM (--no-captain) - no armband in the objective."))
    RESULT["meta"]["objective"] = "per_gw" if start_weighted else "per90"
    RESULT["meta"]["captain"] = CAPTAIN
    RESULT["meta"]["unit"] = UNIT
    RESULT["meta"]["gate_xi"] = bs.GATE_XI
    att_note = ("" if max_att_per_club is None
                else f" · max {max_att_per_club} attackers/club")
    n_new = sum(bool(r.get("newcomer")) for r in pool)
    RESULT["meta"]["newcomers"] = n_new
    RESULT["meta"]["doubt_rule"] = bs.USE_DOUBT_RULE
    print(f"pool {len(pool)} players · gates: {bs.MIN_MINUTES}+ mins last season"
          + (f", or {bs.NEWCOMER_MIN_MINUTES}+ this season ({n_new} newcomers)" if n_new else "") + " · "
          f"starts >={bs.GATE_XI:.0%} XI / {bs.GATE_BENCH:.0%} bench"
          + ("" if allow_haaland else " · no Haaland") + att_note + "\n")

    if "--compare-captain" in sys.argv:
        n_transfers = (int(sys.argv[sys.argv.index("--transfers") + 1])
                       if "--transfers" in sys.argv else None)
        if n_transfers is None:
            set_wildcard_budget(pool)
        compare_captain(pool, n_transfers, allow_haaland, max_att_per_club,
                        role_rivals=role_rivals,
                        free_transfers=(int(sys.argv[sys.argv.index("--free-transfers") + 1])
                                        if "--free-transfers" in sys.argv else 1),
                        pin_in=_parse_pins("--force-in"), pin_out=_parse_pins("--force-out"))
        return

    if "--transfers" in sys.argv:
        n = int(sys.argv[sys.argv.index("--transfers") + 1])
        free_transfers = (int(sys.argv[sys.argv.index("--free-transfers") + 1])
                           if "--free-transfers" in sys.argv else 1)
        print("=== TRANSFER MODE — best moves from the CURRENT squad ===")
        transfer_mode(pool, n, allow_haaland, max_att_per_club, free_transfers=free_transfers,
                      role_rivals=role_rivals, pin_in=_parse_pins("--force-in"),
                      pin_out=_parse_pins("--force-out"))
        return

    if "--force-in" in sys.argv or "--force-out" in sys.argv:
        sys.exit("--force-in/--force-out need --transfers N (they pin a move FROM "
                 "the current squad; rebuild mode has no squad to pin against)")
    budget_info = set_wildcard_budget(pool)
    xi, bench, obj = optimise(pool, allow_haaland, max_att_per_club, role_rivals=role_rivals)
    print("=== OPTIMAL (ILP)" + ("" if allow_haaland else " — WITH THE NO-HAALAND PREFERENCE APPLIED") + " ===")
    show(xi, bench, obj)
    cost = round(sum(_tenths(_cost(r)) for r in xi + bench) / 10, 1)
    RESULT.update(mode="rebuild", xi=[_pj(r, _cost(r) if _is_owned(r) else None) for r in xi],
                  bench=[_pj(r, _cost(r) if _is_owned(r) else None) for r in bench],
                  xi_xp=round(xi_xp(xi), 4),
                  captain=captain_of(xi)["name"] if CAPTAIN else None,
                  squad_cost=cost, budget=budget_info,
                  bank_after=round(budget_info["value"] - cost, 1),
                  kept=sorted(r["name"] for r in xi + bench if _is_owned(r)),
                  preference_costs={})

    # PRICE THE PREFERENCE. Excluding Haaland is a Tier 5 preference under
    # SELECTION_FRAMEWORK.md, not a finding. A preference is entirely legitimate
    # to hold - but it must never be silently baked into something labelled
    # "optimal". Always report what it costs.
    if not allow_haaland:
        # Relax ONLY this preference - hold max_att_per_club fixed at its
        # current value - so the cost reported is this preference's alone,
        # not conflated with the concentration cap.
        fxi, fbench, _ = optimise(pool, allow_haaland=True, max_att_per_club=max_att_per_club)
        free = xi_xp(fxi)
        held = xi_xp(xi)
        cost = free - held
        print(f"\n--- PRICE OF THE PREFERENCE (no Haaland) ---")
        print(f"  unconstrained optimum : {free:.2f} {UNIT}"
              + ("  (includes Haaland)" if any(r["name"] == "Haaland" for r in fxi) else ""))
        print(f"  with no-Haaland held  : {held:.2f} {UNIT}")
        print(f"  COST OF THE PREFERENCE: {cost:.2f} {UNIT}  (~{cost*38:.0f} pts/season)")
        RESULT["preference_costs"]["no_haaland"] = {"active": True, "cost_xp90": round(cost, 4)}
        if cost < 0.30:
            print(f"  -> Small enough to be inside model error. The preference is"
                  f" effectively free.")
        else:
            print(f"  -> Material. This preference is costing real points; revisit it.")
        gone = {r["name"] for r in fxi} - {r["name"] for r in xi}
        gained = {r["name"] for r in xi} - {r["name"] for r in fxi}
        if gone:
            print(f"  holding it gives up : {sorted(gone)}")
            print(f"  and starts instead  : {sorted(gained)}")

    if max_att_per_club is not None:
        # Same treatment, other axis: relax the concentration cap only, hold
        # allow_haaland fixed at its current value.
        rxi, rbench, _ = optimise(pool, allow_haaland, max_att_per_club=None)
        relaxed = xi_xp(rxi)
        held2 = xi_xp(xi)
        cost2 = relaxed - held2
        club_m, m = _max_attackers_from_one_club(rxi + rbench)
        print(f"\n--- PRICE OF THE CONCENTRATION PREFERENCE "
              f"(max {max_att_per_club} attackers/club) ---")
        print(f"  unconstrained on this axis : {relaxed:.2f} {UNIT}"
              + (f"  (uses {m} attackers from one club — {club_m})"
                 if m > max_att_per_club else ""))
        print(f"  with the cap held          : {held2:.2f} {UNIT}")
        print(f"  COST OF THE PREFERENCE     : {cost2:.2f} {UNIT}  (~{cost2*38:.0f} pts/season)")
        RESULT["preference_costs"]["max_attackers_per_club"] = {"active": True,
                                                                "cost_xp90": round(cost2, 4)}
        if cost2 < 0.30:
            print(f"  -> Small enough to be inside model error. The preference is"
                  f" effectively free.")
        else:
            print(f"  -> Material. This preference is costing real points; revisit it.")
        gone2 = {r["name"] for r in rxi} - {r["name"] for r in xi}
        gained2 = {r["name"] for r in xi} - {r["name"] for r in rxi}
        if gone2:
            print(f"  holding it gives up : {sorted(gone2)}")
            print(f"  and starts instead  : {sorted(gained2)}")

    if max_att_per_club is not None:
        print(f"\n(NOTE: greedy below is blind to the max-{max_att_per_club}-"
              f"attackers-per-club preference — build_squad.py never applies it, "
              f"so any gap it shows against the ILP is not purely a methodology "
              f"gap; some of it may be the ILP paying for a constraint greedy "
              f"never had to satisfy.)")

    # Same gates, same xP, greedy slot-filling - the difference is the method.
    best = None
    for form in ((3,4,3),(3,5,2),(4,4,2),(4,3,3),(5,3,2),(4,5,1),(5,4,1)):
        ok, gxi, gsq, gxs, gtot = bs.build(pool, form, allow_haaland, bs.GATE_XI)
        if ok and gtot <= BUDGET:
            m = xi_xp(gxi)
            if best is None or m > best[0]:
                best = (m, gxi, gsq, gxs, gtot)
    if best:
        gm, gxi, gsq, gxs, gtot = best
        print(f"\n=== GREEDY (build_squad.py) ===  XI {UNIT} {gm:.2f}   squad £{gtot:.1f}m")
        gap = xi_xp(xi) - gm
        same = {r["name"] for r in xi} & {r["name"] for r in gxi}
        diff = {r["name"] for r in xi} - {r["name"] for r in gxi}
        if abs(gap) < 1e-6:
            print(f"\n  Identical XI ({len(same)}/11). At the full budget greedy IS optimal —")
            print(f"  the constraint is slack, so slot-by-slot picking happens to fit.")
        else:
            print(f"\n  Greedy leaves {gap:.2f} {UNIT} on the table "
                  f"(~{gap*38:.0f} pts/season). XI overlap {len(same)}/11.")
            if diff:
                print(f"  optimiser starts instead: {sorted(diff)}")
    else:
        print("\n=== GREEDY (build_squad.py) ===  NO FEASIBLE SQUAD at this budget.")
        print("  Greedy never consults the budget while choosing — it takes the best")
        print("  at each slot and checks the total afterwards. The optimiser still")
        print(f"  finds a squad worth {xi_xp(xi):.2f} {UNIT}.")

    print("\nBudget sensitivity — where the method starts to matter:")
    print(f"  {'budget':>7}{'ILP xP':>9}   greedy")
    for B in sorted({round(BUDGET, 1), 100.0, 95.0, 90.0, 85.0}, reverse=True):
        keep, BUDGET = BUDGET, B
        try:
            oxi, _ob, _oo = optimise(pool, allow_haaland)
            oil = f"{xi_xp(oxi):.2f}"
        except SystemExit:
            oil = "infeasible"
        gok = any(bs.build(pool, f_, allow_haaland, bs.GATE_XI)[0]
                  and bs.build(pool, f_, allow_haaland, bs.GATE_XI)[4] <= B
                  for f_ in ((3,4,3),(3,5,2),(4,4,2),(4,3,3),(5,3,2),(4,5,1),(5,4,1)))
        BUDGET = keep
        print(f"  {B:>7.1f}{oil:>9}   {'ok' if gok else 'NO FEASIBLE SQUAD'}")


def _is_owned(r):
    return bool(_OWNED_COEF) and (r["name"], r["team"]) in _OWNED_COEF


def set_wildcard_budget(pool, argv=None):
    """Set BUDGET / _OWNED_COEF for a rebuild run and print where the number
    came from. Returns the RESULT['budget'] block. Shared with scenario_squad.py."""
    global BUDGET, _OWNED_COEF
    argv = sys.argv if argv is None else argv
    if "--budget" in argv:
        BUDGET = float(argv[argv.index("--budget") + 1])
        _OWNED_COEF = None
        print(f"WILDCARD BUDGET: £{BUDGET:.1f}m (--budget override - owned players "
              f"costed at current price; a real wildcard uses sell value + bank)\n")
        return {"value": BUDGET, "basis": "override"}
    budget, coef, det = wildcard_budget(pool)
    BUDGET, _OWNED_COEF = budget, coef
    print(f"WILDCARD BUDGET: £{budget:.1f}m = squad selling value £{det['sell_value']:.1f}m "
          f"+ bank £{det['bank']:.1f}m. A wildcard does not reset to £100m; kept "
          f"players count at their sell price. Pass --budget 100 to compare.")
    if det["fallback"]:
        print(f"  WARNING: no live price for {det['fallback']} - used squad.json's price.")
    print()
    return {"value": budget, "basis": "sell_value_plus_bank",
            "sell_value": det["sell_value"], "bank": det["bank"],
            "fallback": det["fallback"]}


if __name__ == "__main__":
    main()
