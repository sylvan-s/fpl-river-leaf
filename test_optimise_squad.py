#!/usr/bin/env python3
"""Offline tests for optimise_squad.py — no network required.

Covers _sell_price() (the FPL half-profit-on-a-rise rule) and its wiring
into optimise_transfers()'s budget constraint. squad_state.load() reads the
real squad.json at import time (local disk only, no network), so this
imports fine offline; the integration test below builds its own fully
synthetic 15-man pool rather than depending on the live squad's shape.

Run:  python3 test_optimise_squad.py   (needs the `pulp` package — it lives
in the base conda env on this Mac, not the fpl-mcp env test_fpl_mcp.py uses)
"""
import optimise_squad as opt

FAILS = []


def check(label, cond, detail=""):
    if cond:
        print(f"  PASS  {label}")
    else:
        print(f"  FAIL  {label}  {detail}")
        FAILS.append(label)


print("== _sell_price ==")
check("a fall passes through in full", opt._sell_price(5.0, 4.8) == 4.8)
check("flat price sells at cost", opt._sell_price(5.0, 5.0) == 5.0)
check("even rise: half banked exactly (5.0->5.4, +0.4 -> sells 5.2)",
      opt._sell_price(5.0, 5.4) == 5.2)
check("odd rise: half rounds DOWN (5.0->5.3, +0.3 -> sells 5.1, not 5.15)",
      opt._sell_price(5.0, 5.3) == 5.1)
check("float-drift guard: 5.5->5.7 (raw float diff is 0.19999999999999973)",
      opt._sell_price(5.5, 5.7) == 5.6)
check("bigger rise: 4.0->4.9, +0.9 -> floor(9/2)=4 tenths -> sells 4.4",
      opt._sell_price(4.0, 4.9) == 4.4)
check("a bought_for above current price never returns MORE than current",
      opt._sell_price(6.0, 5.0) == 5.0)


print("\n== optimise_transfers: sell price feeds the budget constraint ==")


def _row(name, pos, team, price, score, stp=0.95, ok=True):
    return {"name": name, "pos": pos, "team": team, "price": price,
            "score": score, "stp": stp, "ok": ok}


# A fully synthetic, legal 15-man squad (2 GKP / 5 DEF / 5 MID / 3 FWD,
# every player on a distinct club so MAX_CLUB=3 can never bind and the test
# is purely about the budget constraint). XI is 1-4-4-2 (11 starters),
# matching FORMATION's allowed ranges for every position.
OWNED = [
    _row("G1", "GKP", "T1", 4.5, 3.0),
    _row("G2", "GKP", "T2", 4.0, 2.5),
    _row("D1", "DEF", "T3", 4.5, 3.5),
    _row("D2", "DEF", "T4", 4.5, 3.4),
    _row("D3", "DEF", "T5", 4.0, 3.3),
    _row("D4", "DEF", "T6", 4.0, 3.2),
    _row("D5", "DEF", "T7", 4.0, 1.9),
    _row("M1", "MID", "T8", 6.0, 4.5),
    _row("M2", "MID", "T9", 6.0, 4.4),
    _row("M3", "MID", "T10", 5.5, 4.3),
    _row("M4", "MID", "T11", 5.5, 4.2),
    _row("M5", "MID", "T12", 4.5, 1.5),
    # F1 is the RISER: bought at 5.0, now worth 5.4 (+0.4m). True sell
    # proceeds are 5.2 (half the rise, rounded down) — not the 5.4 the old
    # code (pre-fix) would have credited.
    _row("F1", "FWD", "T13", 5.4, 4.0),
    _row("F2", "FWD", "T14", 5.0, 3.5),
    _row("F3", "FWD", "T15", 4.5, 1.0),
]
OWNED_NAMES = {r["name"] for r in OWNED}

# The only transfer candidate in the pool: a better FWD than F1, priced so
# that whether the swap is affordable hinges EXACTLY on which sell price F1
# is credited at.
#   real sell proceeds  5.2  -> 5.3 is NOT affordable (bank 0)         -> HOLD
#   old-bug sell price  5.4  -> 5.3 WOULD have been affordable          -> BUY
CANDIDATE = _row("RiserTarget", "FWD", "T16", 5.3, 4.5)
POOL = OWNED + [CANDIDATE]

BANK = 0.0


def _swapped_in(res):
    xi, bench, hits = res
    return {r["name"] for r in xi + bench} - OWNED_NAMES


# Correct bought_for: F1 really did rise from 5.0 to 5.4.
bf_real = {r["name"]: r["price"] for r in OWNED}
bf_real["F1"] = 5.0

res_real = opt.optimise_transfers(POOL, OWNED_NAMES, BANK, 1, allow_haaland=True,
                                   max_att_per_club=None, bought_for=bf_real)
check("feasible squad returned (real sell price)", res_real is not None)
if res_real:
    check("with the REAL sell price (5.2), the 5.3 upgrade is unaffordable -> HOLD",
          "RiserTarget" not in _swapped_in(res_real),
          f"bought in: {_swapped_in(res_real)}")

# Same scenario, but bought_for says F1 has NOT moved (bought_for == current
# price) — this is what every owned player looked like under the pre-fix
# code, which always used current price as sell proceeds. Same pool, same
# bank, same candidate: only the sell-price input changes, and it should
# flip the answer, proving the constraint is actually driven by bought_for
# rather than being coincidentally right either way.
bf_flat = {r["name"]: r["price"] for r in OWNED}  # F1: bought_for == 5.4
res_flat = opt.optimise_transfers(POOL, OWNED_NAMES, BANK, 1, allow_haaland=True,
                                   max_att_per_club=None, bought_for=bf_flat)
check("feasible squad returned (flat/no-rise bought_for)", res_flat is not None)
if res_flat:
    check("if F1 hadn't actually risen, full current price WOULD cover the "
          "5.3 upgrade -> BUY (proves the outcome genuinely depends on "
          "bought_for, not a fluke)",
          "RiserTarget" in _swapped_in(res_flat),
          f"bought in: {_swapped_in(res_flat)}")

# A kept (non-transferred) player's own bought_for must never matter — the
# sell-price/current-price choice cancels out algebraically for anyone who
# stays. Regression-proofs that _coef()'s branch on idx_owned_set doesn't
# accidentally constrain players who were never going to move.
bf_missing = {}  # no entries at all -> every owned player falls back to
                  # "current price" (assumed flat) per the documented default
res_default = opt.optimise_transfers(POOL, OWNED_NAMES, BANK, 0, allow_haaland=True,
                                      max_att_per_club=None, bought_for=bf_missing)
check("0-transfer hold is feasible even with an empty bought_for map "
      "(missing entries fall back to current price, not a crash)",
      res_default is not None)

print("\n== A0.5 start weighting ==")
_pool = [dict(name="A", stp=0.8, score=5.0), dict(name="B", stp=1.0, score=4.5)]
opt.start_weight(_pool)
check("score becomes stp x xP, per-90 kept as score_per90",
      _pool[0]["score"] == 4.0 and _pool[0]["score_per90"] == 5.0 and _pool[1]["score"] == 4.5)
check("the reliable 100% starter now outranks the 80% starter with more xP/90",
      _pool[1]["score"] > _pool[0]["score"])

# A 55% starter, the best FWD in the pool by a distance: the 75% gate makes
# him bench-ineligible too (below 60%), so he is never owned; the 50% floor
# lets him START, but never sit on the bench as fodder.
ROTATOR = _row("Rotator", "FWD", "T17", 4.5, 9.0, stp=0.55)
_gate = opt.bs.GATE_XI
try:
    res = opt.optimise_transfers(OWNED + [ROTATOR], OWNED_NAMES, 5.0, 1, allow_haaland=True,
                                 max_att_per_club=None, bought_for=bf_real)
    check("per-90 default (75% XI gate): a 55% starter is not bought", res
          and "Rotator" not in _swapped_in(res))
    opt.bs.GATE_XI = opt.START_WEIGHTED_XI_FLOOR
    res = opt.optimise_transfers(OWNED + [ROTATOR], OWNED_NAMES, 5.0, 1, allow_haaland=True,
                                 max_att_per_club=None, bought_for=bf_real)
    check("50% floor: the 55% starter can be bought to START", res
          and "Rotator" in {r["name"] for r in res[0]}, res and [r["name"] for r in res[0]])
    weak = _row("Rotator", "FWD", "T17", 4.5, 0.1, stp=0.55)
    res = opt.optimise_transfers(OWNED + [weak], OWNED_NAMES, 5.0, 1, allow_haaland=True,
                                 max_att_per_club=None, bought_for=bf_real)
    check("...but never bought as bench fodder (bench gate 60% still applies to buys)",
          res and "Rotator" not in {r["name"] for r in res[1]})
    low_owned = [dict(r) for r in OWNED]
    low_owned[-1]["stp"] = 0.30          # F3, an owned bench FWD, collapses to 30%
    res = opt.optimise_transfers(low_owned, OWNED_NAMES, BANK, 0, allow_haaland=True,
                                 max_att_per_club=None, bought_for=bf_real)
    check("an OWNED player below the bench gate stays ownable (hold is feasible)", res is not None)
finally:
    opt.bs.GATE_XI = _gate

print("\n== wildcard_budget: sell value + bank, not a fresh £100m ==")
class _St:
    bank = 1.3
    players = [
        {"name": "Riser", "team": "AAA", "price": 5.0, "bought_for": 5.0},   # live 5.3 -> sells 5.1
        {"name": "Faller", "team": "BBB", "price": 6.0, "bought_for": 6.0},  # live 5.8 -> sells 5.8
        {"name": "Mover", "team": "CCC", "price": 4.5, "bought_for": 4.5},   # club changed in pool
        {"name": "Gone", "team": "DDD", "price": 4.0, "bought_for": 4.0},    # not in pool at all
    ]
_pool = [{"name": "Riser", "team": "AAA", "price": 5.3},
         {"name": "Faller", "team": "BBB", "price": 5.8},
         {"name": "Mover", "team": "EEE", "price": 4.6}]
_b, _coef, _det = opt.wildcard_budget(_pool, _St())
check("riser counted at sell price (half the rise, rounded down)", _coef[("Riser", "AAA")] == 5.1, _coef)
check("faller counted at full current price", _coef[("Faller", "BBB")] == 5.8, _coef)
check("club move resolved by unique name", _coef.get(("Mover", "EEE")) == 4.5, _coef)
check("missing player falls back to squad.json price and is reported",
      _coef[("Gone", "DDD")] == 4.0 and _det["fallback"] == ["Gone"], _det)
check("budget = sell value + bank, exact in tenths",
      _b == 20.7 and _det["sell_value"] == 19.4, (_b, _det))
check("_cost uses the sell price only for owned rows",
      opt._cost({"name": "Riser", "team": "AAA", "price": 5.3}, _coef) == 5.1
      and opt._cost({"name": "Other", "team": "AAA", "price": 5.3}, _coef) == 5.3)

print("\n== captain term (22 Oct 2026) ==")
_xi = [dict(name="A", score=5.0), dict(name="B", score=3.0), dict(name="C", score=7.0)]
check("xi_xp with the captain on: flat sum + top score", opt.xi_xp(_xi, True) == 22.0)
check("xi_xp with the captain off: flat sum only", opt.xi_xp(_xi, False) == 15.0)
check("captain_of is the XI's top scorer", opt.captain_of(_xi)["name"] == "C")
check("CAPTAIN_DEFAULT is on", opt.CAPTAIN_DEFAULT is True and opt.CAPTAIN is True)

# Two transfers out of F1 (4.0, sells 5.4) and F2 (3.5, sells 5.0), bank 0.1.
#   A: FA 5.0 + FB 4.5, both £5.2     flat +2.0   captain M1 4.5 -> FA 5.0: +0.5  = +2.5
#   B: Star 7.0 £6.4 + Cheap 2.0 £4.0  flat +1.5   captain M1 4.5 -> Star 7.0: +2.5 = +4.0
# Flat prefers A; with the armband in the objective B wins. Every other
# combination is unaffordable (worked through when the case was built).
_CAP_POOL = OWNED + [_row("FA", "FWD", "T16", 5.2, 5.0), _row("FB", "FWD", "T17", 5.2, 4.5),
                     _row("Star", "FWD", "T18", 6.4, 7.0), _row("Cheap", "FWD", "T19", 4.0, 2.0)]
_kw = dict(allow_haaland=True, max_att_per_club=None, bought_for=bf_flat, free_transfers=2)
res_flat_cap = opt.optimise_transfers(_CAP_POOL, OWNED_NAMES, 0.1, 2, captain=False, **_kw)
res_cap = opt.optimise_transfers(_CAP_POOL, OWNED_NAMES, 0.1, 2, captain=True, **_kw)
check("flat objective takes the two mid-priced upgrades (A)",
      res_flat_cap and _swapped_in(res_flat_cap) == {"FA", "FB"},
      res_flat_cap and _swapped_in(res_flat_cap))
check("captain-aware objective takes the premium + enabler (B)",
      res_cap and _swapped_in(res_cap) == {"Star", "Cheap"}, res_cap and _swapped_in(res_cap))
check("...and the premium STARTS and is the implied captain",
      res_cap and opt.captain_of(res_cap[0])["name"] == "Star")
check("captain-aware value of B beats A by exactly 1.5",
      res_cap and res_flat_cap
      and abs(opt.xi_xp(res_cap[0], True) - opt.xi_xp(res_flat_cap[0], True) - 1.5) < 1e-9)
_keep_cap = opt.CAPTAIN
try:
    opt.CAPTAIN = False                  # what --no-captain sets
    res = opt.optimise_transfers(_CAP_POOL, OWNED_NAMES, 0.1, 2, **_kw)
    check("captain=None follows the module switch (--no-captain -> A)",
          res and _swapped_in(res) == {"FA", "FB"})
finally:
    opt.CAPTAIN = _keep_cap
_v, _vxi = opt._armband_value(_CAP_POOL, OWNED_NAMES)
check("_armband_value of a fixed 15: its best XI flat + the top scorer again "
      "(current squad: 41.3 + M1 4.5)", abs(_v - 45.8) < 1e-9, _v)

print("\n== transfer_mode: a forced sale reports its cost (22 Oct 2026) ==")
import contextlib, io
# Selling M1 (4.5, the captain) for the only MID on offer, WeakMid (3.0):
# flat -1.5, captain M1 -> M2 4.4 a further -0.1, so -1.6 xP/GW.
_FORCE_POOL = OWNED + [_row("WeakMid", "MID", "T20", 4.0, 3.0)]
_saved = (opt.CURRENT_SQUAD, opt.BANK, opt.BOUGHT_FOR)
opt.CURRENT_SQUAD, opt.BANK, opt.BOUGHT_FOR = sorted(OWNED_NAMES), 0.0, bf_flat


def _tm(**kw):
    opt.RESULT.clear()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        opt.transfer_mode(_FORCE_POOL, 1, True, max_att_per_club=None, **kw)
    return buf.getvalue(), opt.RESULT["transfers"][0]


try:
    txt, rec = _tm(pin_out=[("M1", "T8")])
    check("pinned sale of an owned player is FORCED, not HOLD", rec["verdict"] == "FORCED", rec)
    check("...with its real negative gain (-1.6) and 5-GW cost (-8.0)",
          abs(rec["gain_xp90"] + 1.6) < 1e-9 and rec["net_5gw"] == -8.0, rec)
    check("...and the printout says so instead of calling it a tie",
          "-1.60" in txt and "FORCED" in txt and "a tie" not in txt, txt)
    _, rec = _tm()
    check("same pool, no pin: still HOLD (nothing improves on the squad)",
          rec["verdict"] == "HOLD", rec)
    _, rec = _tm(pin_out=[("WeakMid", "T20")])
    check("a pin the squad already satisfies (sell someone not owned) is not forced -> HOLD",
          rec["verdict"] == "HOLD", rec)
finally:
    opt.CURRENT_SQUAD, opt.BANK, opt.BOUGHT_FOR = _saved
    opt.RESULT.clear()

print("\n== estimator default (22 Oct 2026) ==")
check("optimise_squad defaults to the shrunk estimator", opt.ESTIMATOR_DEFAULT == "shrunk")
check("...without moving build_squad's shared default (dashboard/pages)",
      opt.bs.ESTIMATOR_DEFAULT == "prior")

print("\n== suspension-aware status gate (8 Nov 2026) ==")
# On 8 Nov 2026 the GW11 1-transfer run recommended Evanilson -> Thiago, whom
# FPL listed "Suspended until 5 Dec": banned for GW11-13 of the GW11-14 window
# (BRE's GW14 kickoff IS 5 Dec, the first match he is eligible for). Status 's'
# was reported but never excluded. These are build_squad's pure helpers, fed
# the real dates of that day, then the optimiser end to end.
from datetime import date
bs = opt.bs
REF = date(2026, 11, 8)
check("parses 'Suspended until 5 Dec' to 5 Dec of the reference year",
      bs.parse_suspension_end("Suspended until 5 Dec", REF) == date(2026, 12, 5))
check("a January date read in November is NEXT year's",
      bs.parse_suspension_end("Suspended until 3 Jan", REF) == date(2027, 1, 3))
check("news with no 'until' date -> None (left to the old reported-only path)",
      bs.parse_suspension_end("Knee injury - 75% chance of playing", REF) is None)
# Brentford's real kickoffs, GW11-14, as /fixtures/ listed them on 8 Nov 2026.
KO = {("BRE", 11): [date(2026, 11, 23)], ("BRE", 12): [date(2026, 11, 28)],
      ("BRE", 13): [date(2026, 12, 2)], ("BRE", 14): [date(2026, 12, 5)]}
W = (0.4, 0.3, 0.2, 0.1)
DL = {11: date(2026, 11, 21), 12: date(2026, 11, 27), 13: date(2026, 12, 1), 14: date(2026, 12, 5)}
cov = bs.suspension_cover(date(2026, 12, 5), "BRE", 11, 4, W, KO, {})
check("until 5 Dec blanks GW11-13 and is back for GW14 (10% of window weight)",
      cov is not None and cov[0] == [11, 12, 13] and abs(cov[1] - 0.1) < 1e-9, cov)
cov = bs.suspension_cover(date(2026, 12, 12), "BRE", 11, 4, W, KO, {})
check("a ban past the last window kickoff blanks every GW -> 0% available",
      cov == ([11, 12, 13, 14], 0.0), cov)
cov = bs.suspension_cover(date(2026, 11, 21), "BRE", 11, 4, W, KO, {})
check("a ban ending on/before the first kickoff blanks nothing -> 100%",
      cov == ([], 1.0), cov)
check("no club kickoffs AND no deadlines -> None (undeterminable, never guessed)",
      bs.suspension_cover(date(2026, 12, 5), "XXX", 11, 4, W, {}, {}) is None)
cov = bs.suspension_cover(date(2026, 12, 5), "XXX", 11, 4, W, {}, DL)
check("GW-deadline fallback gives the same GW11-13 answer",
      cov is not None and cov[0] == [11, 12, 13] and abs(cov[1] - 0.1) < 1e-9, cov)
check("no start GW (no window, no live GW) -> None",
      bs.suspension_cover(date(2026, 12, 5), "BRE", None, 4, W, KO, DL) is None)
cov = bs.suspension_cover(date(2026, 12, 5), "BRE", 11, 4, None, KO, {})
check("without weights the share is a plain fixture count (1 of 4)",
      cov is not None and abs(cov[1] - 0.25) < 1e-9, cov)

# Row level: the gate is_available() reads, and the start-rate scaling.
thiago = {"name": "Thiago", "team": "BRE", "status": "s", "stp": 0.9, "chance": None}
v = bs._apply_suspension(thiago, "Suspended until 5 Dec", (11, 4, W), KO, {}, ref=REF)
check("Thiago is PARTIAL: still selectable, stp 0.90 -> 0.09, blanks recorded",
      v == "partial" and bs.is_available(thiago) and abs(thiago["stp"] - 0.09) < 1e-9
      and thiago["susp_blank"] == [11, 12, 13] and thiago["susp_out"] is False, thiago)
long_ban = {"name": "LongBan", "team": "BRE", "status": "s", "stp": 0.9, "chance": None}
v = bs._apply_suspension(long_ban, "Suspended until 12 Dec", (11, 4, W), KO, {}, ref=REF)
check("a ban covering the whole window is OUT: ok=False, stp 0",
      v == "out" and not bs.is_available(long_ban) and long_ban["stp"] == 0.0
      and long_ban["susp_out"] is True, long_ban)
unread = {"name": "Unread", "team": "BRE", "status": "s", "stp": 0.9, "chance": None}
v = bs._apply_suspension(unread, "Suspended - club awaiting FA decision", (11, 4, W), KO, {}, ref=REF)
check("unreadable news -> 'unknown', row untouched and still selectable (old behaviour)",
      v == "unknown" and bs.is_available(unread) and unread["stp"] == 0.9, unread)

# End to end: a FWD better than anyone owned, on the 8 Nov pattern. With the
# gate (ok=False) he is never bought; with the pre-fix ok=True he is - the
# same pool, so the outcome is the gate's and nothing else's.
BANNED = _row("BannedFwd", "FWD", "T17", 5.0, 6.0, ok=False)
res = opt.optimise_transfers(OWNED + [BANNED], OWNED_NAMES, 5.0, 1, allow_haaland=True,
                             max_att_per_club=None, bought_for=bf_flat)
check("a status-'s' player whose ban covers the window is never bought",
      res is not None and "BannedFwd" not in _swapped_in(res),
      _swapped_in(res) if res else res)
res = opt.optimise_transfers(OWNED + [dict(BANNED, ok=True)], OWNED_NAMES, 5.0, 1,
                             allow_haaland=True, max_att_per_club=None, bought_for=bf_flat)
check("...and the same player with ok=True WOULD be (the 8 Nov 2026 Thiago failure)",
      res is not None and "BannedFwd" in _swapped_in(res), _swapped_in(res) if res else res)

print("\n== a sale that rests on a short absence ==")
_sold = lambda **kw: opt._short_absence([dict(name="X", stp=0.6, **kw)])
check("doubtful or news: says so, from his normal start rate",
      "X (98%->60%)" in _sold(stp_pre_doubt=0.98) and "X (95%->60%)" in _sold(stp_pre_news=0.95)
      and "X (98%->60%)" in _sold(stp_pre_doubt=0.98, stp_pre_news=0.7))
check("anyone else: no warning", _sold() is None)
check("ruled out: says to check the return date", "return date" in _sold(ok=False))

print("\n== an owned player who is injured is worth nothing ==")
_hurt = [dict(r, ok=False) if r["name"] == "M1" else r for r in OWNED]
_cover = _row("Cover", "MID", "T17", 6.0, 4.0)
_was = opt.optimise_transfers(OWNED + [_cover], OWNED_NAMES, 0.0, 0, max_att_per_club=None, bought_for={})
_hold = opt.optimise_transfers(_hurt + [_cover], OWNED_NAMES, 0.0, 0, max_att_per_club=None, bought_for={})
_move = opt.optimise_transfers(_hurt + [_cover], OWNED_NAMES, 0.0, 1, max_att_per_club=None, bought_for={})
check("fit, he is the captain", opt.captain_of(_was[0])["name"] == "M1")
check("injured, he is not, and holding loses his points",
      opt.captain_of(_hold[0])["name"] != "M1" and opt.xi_xp(_hold[0]) < opt.xi_xp(_was[0]))
check("the suggested move now sells him, not someone else",
      OWNED_NAMES - {r["name"] for r in _move[0] + _move[1]} == {"M1"})
check("the caller's pool is not changed", next(r for r in _hurt if r["name"] == "M1")["score"] == 4.5)

print("\n" + ("ALL TESTS PASSED" if not FAILS else f"{len(FAILS)} FAILURE(S): {FAILS}"))
import sys
sys.exit(1 if FAILS else 0)
