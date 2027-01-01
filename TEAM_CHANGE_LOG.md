# River Leaf FC — Team & Strategy Change Log

Entry **1041614**. Manager **aSyd Reigns**.

**Why this file exists.** The FPL API only exposes a squad *after* a gameweek
deadline has passed. A team still being edited is private. So this log is the
only record of the current pre-deadline squad and the reasoning behind it.
Read it before advising on any mid-week change; append to it after every change.

**Pruned 9 Aug 2026.** This file had accumulated a full narrative of every
methodology correction made while the model was being built — useful in the
moment, dead weight now that it's stable. Closed watchlist items, superseded
scoring debates, and pre-rebuild transfer rationale were cut or condensed to a
one-line record. What remains is what actually governs a decision today.

---

## CURRENT STATE — as at Fri 1 Jan 2027 (GW19 locked, logged automatically from FPL)

**Formation:** 3-4-3 · **Bank:** £0.3m · **Captain Haaland · Vice Tavernier**

Free Hit played in GW19. Its squad lasted that gameweek only; this is the one that came back.

- Free Hit played GW19

**XI:** Raya · Hill · Gabriel · Haaland (C) · Tavernier (V) · Wirtz · Calvert-Lewin · Barnes · Barry · O.Dango · De Cuyper. **Bench:** Leno, Justin, Groß, Mitchell.

Written by `squad_sync.py`. It records what changed, not why.

---

## CURRENT STATE — as at Fri 1 Jan 2027 (GW18 locked, logged automatically from FPL; superseded above)

**Formation:** 3-4-3 · **Bank:** £0.3m · **Captain Haaland · Vice Tavernier**

- Vice Calvert-Lewin -> Tavernier
- Line-up 3-4-3: Tavernier in, Groß to the bench

**XI:** Raya · Hill · Gabriel · Haaland (C) · Tavernier (V) · Wirtz · Calvert-Lewin · Barnes · Barry · O.Dango · De Cuyper. **Bench:** Leno, Justin, Groß, Mitchell.

Written by `squad_sync.py`. It records what changed, not why.

---

## CURRENT STATE — as at Sat 26 Dec 2026 (GW17 pre-deadline; superseded above)

**Deadline:** Sat 26 Dec 2026, 11:00 UTC · **Formation:** 3-4-3

**Last change: lineup + vice-captain, Sat 26 Dec 2026 (GW17). No transfers, no chip.**
Bank **£0.3m (unchanged)**. **Captain Haaland · Vice Calvert-Lewin** (was De Cuyper).
Calvert-Lewin into the XI for Tavernier. **ACTIONED LIVE, confirmed 26 Dec 2026, via
Claude-in-Chrome** at Sylvan's request: 'Your Team has been Saved', XI, bench order and C/V
verified after a fresh reload. The fifteen are unchanged since the GW14 wildcard.

**XI:** Raya · Gabriel, De Cuyper, Hill · O.Dango, Barnes, Groß, Wirtz ·
Calvert-Lewin (V), Haaland (C), Barry. **Bench:** Leno, Tavernier, Justin, Mitchell.

**Back-filled from the public FPL API (Sylvan's own changes, not logged at the time):**

| GW | Points | Transfers | Captain / vice | Bench (after Leno) | Chip |
|---|---|---|---|---|---|
| 14 | 48 | wildcard, cost 0 | Tavernier / Calvert-Lewin (as logged below) | as logged below | Wildcard |
| 15 | 50 | 0 | Haaland / Barnes | Tavernier, Hill, Mitchell | none |
| 16 | 107 | 0 | Haaland / De Cuyper | Calvert-Lewin, Justin, Mitchell | **Triple Captain** |

Total after GW16: 961 points.

**Why no transfer.** VM optimiser, 26 Dec (HEAD 9efc299; shrunk, start-weighted xP/GW, intel ON,
fixtures GW17-20 weighted 40/30/20/10, 3 free transfers assumed, not read off the site). With
Mbeumo and B.Fernandes excluded (Sylvan's standing view) 1, 2 and 3 transfers are all HOLD.
With Mbeumo allowed the best is +0.18 xP/GW.

**Why this XI.** captaincy_odds GW17: Haaland NEW(A) 5.79 top. Hill over Justin: that tool omits
defensive-contribution points (Hill 10+ CBIT in 10 of 16 games, Justin 4 of 16); with them they
are level this week, and the optimiser prefers Hill (4.30 v 3.59 xP/GW). Groß over Tavernier:
near coin-flip, Sylvan wanted Groß starting; Tavernier has the worse fixture (TOT(A)), 1, 2, 2, 3
in his last four and a predicted 80% start.

**Risks accepted.** Maresca says Haaland 'cannot play every game' (predicted 90% to start).
De Cuyper, Groß and Tavernier one yellow from a one-match ban in GW18. Mitchell 50% (knee).

**Chips left:** set 1 **Free Hit** only, expiring at the GW19 deadline, **Fri 1 Jan 2027,
18:30 UTC** (corrected 26 Dec from the FPL API; earlier entries say 2 Jan). Pencilled in for GW19
on fixtures alone, no Free Hit squad modelled yet. Set 2: all four, from GW20.

---

## CURRENT STATE — as at Fri 4 Dec 2026 (GW14 pre-deadline, WILDCARD played; superseded above)

**Deadline:** Sat 5 Dec 2026, 11:00 UTC · **Formation:** 3-4-3

**Last change: WILDCARD (set 1) + 5 transfers + lineup + armband, Fri 4 Dec 2026 (GW14).**
**0 pts cost.** Bank £3.3m -> **£0.3m**. **Captain Tavernier · Vice Calvert-Lewin** (was Wirtz).
**ACTIONED LIVE, confirmed 4 Dec 2026, via Claude-in-Chrome** at Sylvan's request: 'Confirm
Transfers' listed the 5 transfers, total cost 0 pts, Wildcard Active, and was confirmed with
'Confirm (and play Wildcard)'. Pick Team then showed Wildcard **Active**. Lineup saved ('Team
Saved'); XI, bench order and C/V verified after a fresh reload. Sylvan asked for the chip
explicitly rather than 5 separate transfers.

| Out | Sold | In | Bought |
|---|---|---|---|
| B.Fernandes (MUN) | £11.6m (bought £12.0m) | Haaland (MCI) | £15.7m |
| Evanilson (BOU) | £6.6m (bought £6.5m) | Barnes (NEW) | £6.2m |
| Calafiori (ARS) | £5.7m (bought £5.8m) | Hill (BOU) | £5.8m |
| Virgil (LIV) | £6.5m | O.Dango (BRE) | £6.2m |
| Sadiki (SUN) | £4.8m (bought £5.0m) | Mitchell (CRY) | £4.3m |

Realised loss of team value: £0.6m (ledger squad value + bank £99.2m -> £98.6m).

**XI:** Raya · Justin, De Cuyper, Hill · Tavernier (C), Barnes, O.Dango, Wirtz ·
Haaland, Calvert-Lewin (V), Barry. **Bench:** Leno, Gabriel, Groß, Mitchell.

**Why.** VM optimiser, 4 Dec (HEAD 7125564; shrunk estimator and start rate, start-weighted
xP/GW, intel ON, fixtures GW14-17 weighted 40/30/20/10, max 2 attackers/club). Sylvan's
constraints: **Mbeumo and B.Fernandes excluded** (Mbeumo used as an impact sub; FPL team news
4 Dec: Pochettino explained why Mbeumo and Cunha haven't started the last two matches; Sylvan
has lost faith in B.Fernandes), and **one Brentford player**. Wildcard scenario 62.4 xP/GW v
58.7 for the GW13 squad (+3.7/GW). Next best: B.Fernandes + Evanilson -> Haaland +
Lewis-Potter at -4 (+2.6/GW, 5-GW net +8.8); free Calafiori -> Hill (+0.5/GW). The set-1
wildcard expires at the GW19 deadline (2 Jan 2027) and does not carry over.
O.Dango cost 0.0 xP/GW against the unconstrained wildcard. Thiago could not be priced
(stale GW11-13 fence row in ROLE_INTEL.md still blocks him: **review that row**).

**Captain.** captaincy_odds GW14: Tavernier HUL(H) E[pts] 5.77, P(blank) 31.8%;
Calvert-Lewin IPS(H) 5.58 and Haaland BRE(A) 5.50 tied behind. Haaland is the optimiser's
window captain from GW15.

**Risks accepted.** O.Dango start rate ~76%. Mitchell a 75% doubt (3rd sub). Tavernier,
De Cuyper and Groß one yellow from a ban. Hill + Tavernier double up on BOU v HUL.

**Chips left:** set 1 Free Hit and Triple Captain (to GW19); set 2 all four.

---

## CURRENT STATE — as at Fri 4 Dec 2026 (GW14 pre-deadline; last change GW13, superseded above)

**Next deadline:** Sat 5 Dec 2026, 11:00 UTC (GW14) · **Formation (GW13):** 4-3-3

**Last change: 1 transfer + lineup + armband, Tue 1 Dec 2026 (GW13): `Mbeumo -> Wirtz`.**
Free transfer, **0 pts cost**. Bank **£3.3m (unchanged)**. **Captain Tavernier** (was Mbeumo) ·
**Vice Wirtz** (was De Cuyper). Sylvan's own move on the FPL site, not made in a session.
**Back-filled 4 Dec 2026** from the public FPL API: `entry/1041614/transfers` (event 13,
1 Dec 13:43 UTC, in Wirtz £7.7m, out Mbeumo £7.7m) and the GW13 picks (Transfers 1, cost 0,
bank £3.3m). The 3 Dec quick run found this log a week stale, still at GW12.

| Out | Sold | In | Bought |
|---|---|---|---|
| Mbeumo (MUN) | £7.7m (bought £8.0m, a realised £0.3m loss) | Wirtz (LIV) | £7.7m |

**XI (GW13):** Raya · Calafiori, Gabriel, De Cuyper, Virgil · Tavernier (C), B.Fernandes,
Wirtz (V) · Calvert-Lewin, Evanilson, Barry. **Bench:** Leno, Groß, Justin, Sadiki.
GW13 score: 33 pts.

**Why (Sylvan, 3 Dec):** Mbeumo is being used as an impact sub rather than a starter.
The model's data doesn't show that yet (11 starts from 12 MUN matches, shrunk start rate
91%), and it rates Wirtz and Mbeumo level (5.05 v 5.14 xP/GW over GW14-17), so the
swap cost nothing.

**GW14 position:** 1 free transfer. Chips: set 1 wildcard / free hit / triple captain
available (expire GW19, 2 Jan 2027).

**Planned, NOT actioned (3 Dec quick runs, VM HEAD 4d75abe, window GW14-17):**
Sylvan also wants B.Fernandes out. Wildcard rebuild with Mbeumo and B.Fernandes excluded:
63.0 xP/GW against about 60.0 for the current squad. 4 changes: B.Fernandes -> Haaland,
Evanilson -> Gibbs-White, Calafiori -> Bogle, Virgil -> Kayode. Captain Tavernier for GW14
(HUL at home), Haaland after that. Without the wildcard: Sadiki -> Gibbs-White (free,
+0.7 xP/GW), or B.Fernandes + Evanilson -> Haaland + Lewis-Potter (-4, +1.6 xP/GW).
**Update this section if the wildcard is played.**

---

## CURRENT STATE — as at Fri 27 Nov 2026 (GW12 pre-deadline, superseded above)

**Deadline:** Fri 27 Nov 2026, 18:30 GMT (18:30 UTC) · **Formation:** 3-4-3

**Last change: 1 transfer + lineup + armband, Fri 27 Nov 2026 (GW12) — `E.Le Fée -> Groß`.**
Free transfer, **0 pts cost**. Bank £3.9m -> **£3.3m**. **Captain Mbeumo** (was
Tavernier) · **Vice De Cuyper** (was Mbeumo). **ACTIONED LIVE, confirmed 27 Nov 2026, via
Claude-in-Chrome browser automation**: 'Confirm Transfers' showed E.Le Fée -> Groß, total
cost 0 pts, active for Gameweek 12; budget £3.3m, 15/15. Lineup saved ('Your Team has been
Saved') and the XI, bench order and C/V badges verified after a fresh reload.

**Price drift, flagged not reconciled.** Site sell values Raya £6.1m, De Cuyper £5.5m,
Tavernier £6.4m against 6.0/5.4/6.1 here: unrealised, not spendable. Live bank £3.3m
matches this file.

| Out | Sold | In | Bought |
|---|---|---|---|
| E.Le Fée (SUN) | £5.7m (bought £5.7m) | Groß (BHA) | £6.3m |

**XI:** Raya · De Cuyper, **Justin**, Calafiori · Mbeumo (C), Tavernier, B.Fernandes,
**Groß** · Calvert-Lewin, Barry, Evanilson. **Bench:** Leno, **Gabriel**, Virgil, Sadiki.

**Why this move.** VM optimiser (HEAD `eed605f`; start-weighted xP/GW, estimator shrunk,
start rate shrunk, intel ON, quarantine ON with 1 ticked item, fixtures GW12-15 weighted
40/30/20/10, no Haaland, max 2 attackers/club): **Le Fée -> Groß +0.39 xP/GW free, 5-GW
net +1.9**, breakeven 0 GW. No-Haaland preference cost 0.0 xP/GW. captaincy_odds GW12:
Groß NEW(H) E[pts] 4.49 vs Le Fée TOT(H) 4.15.

**Lineup.** Gabriel benched (first sub) to cut Arsenal exposure v MCI(H): Raya, Gabriel
and Calafiori share one clean sheet and ARS has the second-worst DEF x of the window
(1.20). Gabriel E[pts] 4.01 v Evanilson 3.92 is a tie, so the swap is free. Justin starts
(E[pts] 5.24, COV at home; Virgil at EVE 3.60).

**Captain.** Mbeumo BRE(H): E[pts] 5.32, P(haul) 13.4%, the best haul odds in the squad.
De Cuyper NEW(H) leads on E[pts] (5.46, P(haul) 9.4%) and takes the vice. Tavernier 4.75.

**Risks accepted.** Groß is on 4 yellows (~30% chance of a fifth this GW = GW13 ban).
B.Fernandes is an illness doubt for BRE(H) (missed training Fri 27 Nov; Pochettino: decision
Saturday, no risks); held, with Gabriel first sub as cover. A cameo would block the autosub.
Raya (shoulder, FPL 75%) unconfirmed for MCI on Sunday; Leno autosubs if he misses.

**Alternatives rejected.** Hold and roll the transfer (costs c. 0.4 xP/GW). Selling
B.Fernandes: not priced (the forced-out optimiser run was refused on a calibration-log
sync block) and not wanted for a one-match illness.

**Predictions logged** for GW12 before the deadline (captain changed after logging:
Tavernier -> Mbeumo).

---

## CURRENT STATE — as at Sun 8 Nov 2026 (GW11 pre-deadline, superseded above)

**Deadline:** Sat 21 Nov 2026, 11:00 GMT (11:00 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: 1 transfer, Sun 8 Nov 2026 (GW11) — `Thiago -> Evanilson`.** Free
transfer, **0 pts cost**. Bank £2.6m -> **£3.9m**. **Captain Tavernier · Vice Mbeumo**
(unchanged). Actioned on the live site via Claude in Chrome at Sylvan's request: the
"Confirm Transfers" dialog showed Thiago -> Evanilson, total cost 0 pts, "active for
Gameweek 11"; Pick Team then showed Evanilson in Thiago's XI slot with bench and armband
as before, so no lineup save was needed. One free transfer now banked for GW12.

| Out | Sold | In | Bought |
|---|---|---|---|
| Thiago (BRE) | £7.8m (bought £8.0m) | Evanilson (BOU) | £6.5m |

**XI:** Raya · Calafiori, Gabriel, De Cuyper · B.Fernandes, E.Le Fée, Tavernier (C),
Mbeumo (VC) · Calvert-Lewin, **Evanilson**, Barry. **Bench:** Leno, Virgil, Justin, Sadiki.

**Why this move.** Thiago was sent off in GW10 and FPL lists him suspended until 5 Dec,
so he blanks GW11-13 (3-match ban; back for GW14). Sold the day the news broke, before the next price fall (he had
already dropped £8.0m -> £7.8m, a £0.2m realised loss). Optimiser ran **locally** again
(Oracle VM still offline): weekly defaults (shrunk estimator and start rate, fixtures
GW11-14 weighted 40/30/20/10, intel ON, captain term on, max 2 attackers/club),
**quarantine NOT applied** (no Trello credentials locally; fence-only fallback), Thiago
forced out, 1 FT. Evanilson was the pick: start-weighted xP_adj 4.19/GW at 99% starts,
exp xGI 2.20 over GW11-15, fixtures NFO(H) FUL(a) BHA(H) HUL(H). The optimiser's headline
"-0.65 xP/GW vs holding" prices Thiago as if he plays; against a three-blank Thiago the
move is the whole of his slot (c. +4.2 xP/GW).

**Alternatives rejected.** Haaland £15.8m, £5.4m out of reach in one move. Brobbey (SUN)
blocked by the 2-attackers-per-club cap (Le Fée, Sadiki). Mateta suspended until 2 Dec.
Gyökeres (17%), Solanke (57%), Nmecha, Isidor all under or near the 50% start gate.
Two transfers (Sadiki -> Wirtz on a -4 hit) never breaks even over 5 GWs; the second
free transfer stays in hand.

**Price drift, flagged not reconciled.** Site squad value £95.9m against £95.6m here
(Raya and others up since purchase): unrealised, not spendable. Ledger total £99.5m
(value £95.6m + bank £3.9m), down £0.2m on the Thiago loss.

**Watch:** Calvert-Lewin (foot, was 75%) and Mbeumo/Fernandes at Liverpool (A) in GW11.

---

## PREVIOUS STATE — as at Fri 6 Nov 2026 (GW10 pre-deadline, superseded above)

**Deadline:** Fri 6 Nov 2026, 18:30 GMT (18:30 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: 1 transfer, Fri 6 Nov 2026 (GW10) — `Botman -> De Cuyper`.** Free
transfer, **0 pts cost**. Bank £3.0m -> **£2.6m**. **Captain Tavernier · Vice Mbeumo**
(both unchanged from GW9). Actioned on the live site via Claude in Chrome at Sylvan's
request: the "Confirm Transfers" dialog showed Botman -> De Cuyper, total cost 0 pts,
"active for Gameweek 10"; after confirming, Pick Team already showed the wanted XI, bench
and armband, so no lineup save was needed.

| Out | Sold | In | Bought |
|---|---|---|---|
| Botman (NEW) | £5.0m | De Cuyper (BHA) | £5.4m |

**XI:** Raya · Calafiori, Gabriel, **De Cuyper** · B.Fernandes, E.Le Fée, Tavernier (C),
Mbeumo (VC) · Calvert-Lewin, Thiago, Barry. **Bench:** Leno, Virgil, Justin, Sadiki.

**Price drift, flagged not reconciled.** Botman sold at £5.0m, matching this ledger. The
site shows Raya at £6.1m against £6.0m here: unrealised, not spendable. Ledger total stays
£99.7m (value £97.1m + bank £2.6m).

**Why this move.** The Oracle VM was offline, so the optimiser ran **locally** (local
HEAD `780e94f`, 9 behind origin on price-history commits only; fixture window stamped
GW10 at 08:09 UTC). Settings: start-weighted xP/GW, estimator shrunk, start rate shrunk,
intel ON, fixtures GW10-13 weighted 40/30/20/10, captain term on, Haaland allowed, max 2
attackers/club. **Quarantine overlay NOT applied** (no Trello credentials in the local
shell; `--allow-fence-only-fallback`), so any ticked board decisions are not reflected.

- **1 FT:** Botman -> De Cuyper **+0.24 xP/GW, 5-GW net +1.2**, bank £2.6m. Forcing
  Virgil or Justin out instead gives the identical XI gain (De Cuyper takes the eleventh
  slot either way); Virgil out would bank £1.4m more but he has the best clean-sheet run
  of the three (exp CS GW10-13: Virgil 1.23, De Cuyper 0.95, Botman 0.58), so Botman,
  with the worst run (FUL a, ARS H, BHA a, MUN H), went.
- **De Cuyper's case is attacking returns, not defending:** exp xGI 1.54 over GW10-13 vs
  Virgil 0.53; 9/9 starts this season against a 31% prior (shrunk to 90%). Fixtures
  BRE (H), HUL (a), NEW (H), BOU (a).
- **Rejected:** Le Fée -> Wirtz (+0.17, 5-GW +0.9); De Cuyper + Wirtz for -4 (breakeven
  9.6 GWs, 5-GW net -1.9); Calvert-Lewin out despite 75% doubtful (forced best
  replacement Evanilson costs 0.45 xP/GW). Full rebuild at £99.1m scores 60.95 vs
  current 60.10 xP/GW: no wildcard case.

**Captaincy (GW10)** — `captaincy_odds`, shrunk, intel ON, neutral:

| Player | Fixture | E[pts] | P(haul) | P(blank) |
|---|---|---|---|---|
| Calafiori | HUL (H) | 5.72 | 11.8% | 34.0% |
| **Tavernier** | IPS (A) | 5.65 | 11.5% | 31.0% |
| Mbeumo | AVL (H) | 5.59 | 14.9% | 37.9% |
| B.Fernandes | AVL (H) | 5.42 | 14.5% | 35.9% |
| Gabriel | HUL (H) | 5.21 | 7.8% | 37.4% |

Tavernier kept: 0.07 behind Calafiori on E[pts] is noise, lowest blank risk, and both
GW10 opponents are promoted sides with no opponent data (assumed average). Thiago is on
4 yellows: a booking this week bans him for GW11.

**Watch before 18:30:** Calvert-Lewin (foot, 75%). If ruled out, Justin autosubs; no
manual change made.

---

## CURRENT STATE — as at Fri 30 Oct 2026 (GW9 pre-deadline, superseded above)

**Deadline:** Sat 31 Oct 2026, 11:00 GMT (11:00 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: 1 transfer, Wed 28 Oct 2026 (GW9) — `João Pedro -> Barry`.** Free
transfer, **0 pts cost**. Bank £1.0m -> **£3.0m**. Lineup and armband set Fri 30 Oct.
**Captain Tavernier** (was Calafiori) · **Vice Mbeumo** (was Gabriel). All actioned on
the live site via Claude in Chrome at Sylvan's request; the lineup was saved ("Your team
has been saved") and verified after a fresh reload.

| Out | Sold | In | Bought |
|---|---|---|---|
| João Pedro (CHE, injured) | £7.6m | Barry (EVE) | £5.6m |

**PRICE DRIFT, flagged not reconciled.** João Pedro was on this ledger at £7.7m and sold
live at £7.6m after an overnight fall: a real £0.1m loss of team value (ledger total
£99.8m -> £99.7m). The site shows squad value £96.4m against this ledger's £96.7m: that
£0.3m is unrealised drift across other players and is **not spendable**. The live bank
£3.0m matches this file.

**XI:** Raya · Calafiori, Gabriel, **Botman** · B.Fernandes, E.Le Fée, Tavernier (C),
Mbeumo (VC) · Calvert-Lewin, Thiago, **Barry**. **Bench:** Leno, Virgil, Justin, Sadiki.

**Why João Pedro out.** FPL flag injured, 0%. Alonso (27 Oct, before the Carabao Cup tie
at Liverpool): thigh, "a few weeks — let's see how many"; creators read it as missing at
least GW9 (MUN H) and GW10 (SUN A). He had already missed GW8 with fluid on the knee.

**Why Barry.** VM optimiser (origin `f68b375`; start-weighted xP/GW, estimator shrunk,
start rate shrunk, intel ON with an **empty fence**, quarantine ON with nothing ticked,
fixtures GW9-12, no Haaland, max 2 attackers/club), João Pedro forced out: **Barry +0.41
xP/GW free, 5-GW net +2.0**. Raw (2026/27-only) estimator: +0.85, 5-GW net +4.3. Barry
xG/90 0.67, xGI 5.25 from 3 G+A (delta -2.25, due goals), 8/8 starts this season but 44%
last season, so the case leans on 2026/27 data.

**Alternatives rejected (28 Oct).**
- **N.Jackson (AVL, £6.8m)** — the creators' #1 replacement. xGI/90 0.44 vs Barry 0.69;
  4 goals from 1.83 xG (delta +1.30); no penalties. Better GW9 fixture (FUL H, E[pts] 4.17
  vs Barry 3.93) but Villa's GW9-12 attack multiplier is only 1.08x vs Everton 1.02x.
  **Not scoreable by the optimiser** (under 900 PL minutes in 2025/26) — compared on raw
  per-90 data and captaincy_odds instead.
- **Evanilson (BOU, £6.2m)** — +0.18 xP/GW, 5-GW net +0.9; delta +2.91.
- **Isak (LIV, £9.1m)** — over the £8.6m available; needs a second sale and a hit.
- **J.Pedro + B.Fernandes -> Barry + Palmer (-4)** — 5-GW net -4.7 (shrunk); -1.7 raw
  (with Groß). Bruno still projects highest in the squad.
- **J.Pedro + B.Fernandes + Virgil -> Haaland + Groß + Bogle (-8)** — 5-GW net -1.8.
- **Roll the transfer** (FPL Tom) — João Pedro blanks GW9; Gabriel already owned.

**Lineup, 30 Oct.** `captaincy_odds` GW9 (shrunk, intel ON, neutral), whole squad:
Tavernier 5.48 · Mbeumo 4.65 · B.Fernandes 4.48 · Thiago 4.34 · Gabriel 4.17 ·
Calvert-Lewin 3.96 · Le Fée 3.95 · Barry 3.93 · Calafiori 3.62 · Botman 3.53 · Raya 3.48 ·
Virgil 3.30 · Justin 3.28 · Leno 3.03 · Sadiki 2.79. Botman over Justin (EVE H vs BOU A).
Calafiori (75%, hip) kept over Botman by 0.09 — noise; his 75% is already in the figure.

| Captaincy (GW9) | Fixture | E[pts] | P(haul) | P(blank) |
|---|---|---|---|---|
| **Tavernier** | LEE (H) | 5.48 | 10.5% | 38.7% |
| Mbeumo | CHE (A) | 4.65 | 9.4% | 53.1% |
| B.Fernandes | CHE (A) | 4.48 | 8.8% | 50.8% |
| Thiago | NFO (H) | 4.34 | 10.4% | 54.6% |

**Risks accepted.**
- **Bruno start** — benched GW8 after criticising Carrick's tactics. Carrick staying for
  Chelsea; clear-the-air talks; The Athletic and The Guardian expect him to start;
  Carrick 29 Oct: "Bruno is fully committed to this football club, there's absolutely no
  issues with that." Trello quarantine card (8E1j3SYn) proposes stp -> 70% GWs 9-10,
  default Decline.
- **Three Arsenal defenders/GK at Anfield** (Raya, Gabriel, Calafiori) share one
  clean-sheet outcome.
- **Thiago on 4/5 yellows** — ~38% chance of a booking this GW, which bans him for GW10.
- **Calafiori 75%.** If he misses Sunday, Virgil (bench 1) comes on. Note Newcastle v
  Everton is **Mon 2 Nov 20:00** — Botman and Barry play last.

**Predictions logged** for GW9 on 28 Oct (8 players, captain Tavernier); merged to the
repo by the VM log sync (`f68b375`).

---

## CURRENT STATE — as at Fri 23 Oct 2026 (GW8 pre-deadline, superseded above)

**Deadline:** Fri 23 Oct 2026, 18:30 BST (17:30 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: 1 transfer + Bench Boost, Fri 23 Oct 2026 (GW8) — `Shaw -> Botman`.**
Free transfer, **0 pts cost**. Bank £1.7m -> **£1.0m**. **Bench Boost 1 (set 1) PLAYED
for GW8.** Sylvan's call; actioned on the live site via Claude in Chrome at his request,
and both verified after a hard reload (chip shows Active, Botman in the squad, bank £1.0m).
**Captain Calafiori** (was Tavernier) · **Vice** Gabriel (unchanged).

**Captain changed, 23 Oct 2026 — Sylvan's call: Tavernier -> Calafiori.** Set via Claude in
Chrome; the armband needs "Save Your Team" (POST /api/my-team returned 200, "Your team has
been saved"), then verified after a reload, with Bench Boost still Active. `captaincy_odds`
(GW8 fixtures, shrunk, intel ON, neutral):

| Player | Fixture | E[pts] | P(haul) | P(blank) | Own% |
|---|---|---|---|---|---|
| Calafiori | EVE (H) | 5.55 | 10.8% | 37.4% | 54% |
| Mbeumo | BOU (H) | 5.22 | 12.1% | 43.5% | 21% |
| João Pedro | TOT (H) | 5.00 | 12.2% | 55.2% | 73% |
| B.Fernandes | BOU (H) | 4.88 | 10.9% | 42.9% | 28% |
| Tavernier | MUN (A) | 4.55 | 6.4% | 53.7% | 11% |

Calafiori is top on E[pts] and lowest P(blank) (the protect pick); Mbeumo was the
higher-ceiling, lower-owned alternative put to Sylvan. Calafiori's start rate is 88%, and
vice Gabriel is the same club and fixture - if Arsenal rotate Calafiori out, Gabriel still
covers. Thiago is on 4/5 yellows (ban risk for GW9, not GW8).

| Out | Sold | In | Bought |
|---|---|---|---|
| Shaw (MUN, injured) | £4.3m | Botman (NEW) | £5.0m |

**XI:** Raya · Calafiori, Gabriel, Justin · B.Fernandes, E.Le Fée, Tavernier, Mbeumo ·
Calvert-Lewin, Thiago, João Pedro. **Bench (all score in GW8):** Leno, Virgil, Sadiki,
Botman. The site put Botman in Shaw's bench slot; the optimiser would start him over
Justin, which does not matter this week with Bench Boost on.

**Why.** Optimiser (local, origin `23e8235`; start-weighted xP/GW, estimator shrunk,
start rate shrunk, intel ON, quarantine OFF, fixtures GW8-11, captain term ON, Haaland
allowed, max 2 attackers/club): `Shaw -> Botman` was the best single move, **+0.15 xP/GW
free**; Shaw flagged injured, unknown return. The 2-transfer option (`Sadiki, Virgil ->
Botman, Stach`, +0.29) failed the -4 hit (-2.5 pts over 5 GWs). A full wildcard (budget
£99.0m) was worth only +1.04 xP/GW — held. Forcing out B.Fernandes cost -1.66 xP/GW (1
move) or -0.02 after a hit via Haaland; forcing out E.Le Fée gained only +0.10 (Stach) —
both kept.

**Bench Boost timing.** `bench_boost_forecast()` per GW for the optimiser's post-transfer
bench (Leno, Justin, Virgil, Sadiki, with Botman starting): GW8 **15.02** vs
best GW12 15.15 and GW8-17 average 14.26 — timing was a wash, and the wildcard bench was
no better, so the 'after WC1' plan condition was dropped. The case for holding was only a
possible pre-GW19 double gameweek, none scheduled for these teams as of 23 Oct.

**Ledger.** Shaw sold £0.2m below his £4.5m bought_for — a real loss of team value (the
drift this file already flagged), so squad value + bank moves £100.0m -> £99.8m.
Squad value (ledger) £98.8m · Bank £1.0m.

**Chips left in set 1:** Wildcard, Free Hit, Triple Captain (expire GW19, 2 Jan 2027).

## CURRENT STATE — as at Sun 18 Oct 2026 (GW7 locked, GW8 pre-deadline, superseded above)

**Deadline:** Fri 23 Oct 2026, 18:30 BST (17:30 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: 2 transfers, Fri 16 Oct 2026 23:36 BST (GW7) — `Szoboszlai -> E.Le Fée`
and `Schade -> Tavernier`.** Both free, **0 pts cost**. Bank £0.5m -> **£1.7m**.
Sylvan's own moves, made directly on the FPL site — **not run through the brief and
not recorded here at the time.** Back-filled 18 Oct 2026 from the FPL API transfer
history (`/api/entry/1041614/transfers/`) and the locked GW6/GW7 picks.
**Captain Tavernier** · **Vice** Gabriel.

| Out | Sold | In | Bought |
|---|---|---|---|
| Szoboszlai (LIV) | £6.9m | E.Le Fée (SUN) | £5.7m |
| Schade (BRE) | £6.1m | Tavernier (BOU) | £6.1m |

**XI:** Raya · Calafiori, Gabriel, Justin · B.Fernandes, E.Le Fée, Tavernier, Mbeumo ·
Calvert-Lewin, Thiago, João Pedro. **Bench:** Leno, Virgil, Sadiki, Shaw.

**Squad value** (ledger) £98.3m · **Bank** £1.7m (matches the live site exactly).
Szoboszlai sold £0.1m below his recorded £7.0m — a real loss of team value, not a
bookkeeping error. Unrealised drift on held players is still not reconciled into the
ledger (roadmap B1) — check `squad_state` sell value before planning a move.

**Why it matters.** With this file stuck at GW5 the VM optimiser was scoring a stale
squad: on 18 Oct it recommended `Schade -> Tavernier`, a move already made. **Every
change made on the live site needs recording here and in `squad.json` the same day.**

**GW6 (no transfers, for the record):** captain Mbeumo, vice Gabriel; Virgil in the XI,
Szoboszlai benched (injured, 0%).

## CURRENT STATE — as at Thu 17 Sep 2026 (GW5 pre-deadline, superseded above)

**Deadline:** Fri 18 Sep 2026, 18:30 BST (17:30 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: 1 transfer, 17 Sep 2026 — `Van de Ven -> Calafiori`.** Free
transfer, **0 pts cost**. Bank £1.3m -> **£0.5m**. Sylvan's call.
**Captain Mbeumo** (was João Pedro, DOUBTFUL 75%) · **Vice** Gabriel (unchanged).

**Squad value** (ledger) £99.5m · **Bank** £0.5m · realisable sell value is
lower than the ledger (squad_state: −£0.5m before this move) — not spendable.

**Why.** VM runner, HEAD 0a7a709, window GW5-8, estimator shrunk, quarantine ON
(7 ticked items), start-weighted objective: the free-transfer answer is
`Van de Ven -> Calafiori`, **+0.95 xP/GW, 5-GW net +4.7**. First answer under
the new units (xP/GW) — not comparable with Tuesday's xP/90 `Virgil -> Mukiele`.
The difference is A0.2 + A0.5 (see CHANGE HISTORY, 16 Sep).

**Risks accepted.** Calafiori's 83% start rate is blended from 4 of 4 starts
this season (38% last season); those starts may be Saliba cover. Third Arsenal
player (Raya, Gabriel, Calafiori). Captain: captaincy_odds had Mbeumo E 5.49,
P(blank) 38.5% v B.Fernandes E 5.48, P(haul) 13.5% — effectively tied; Sylvan
chose Mbeumo. **Alternative rejected:** the two-transfer −4 line
`Schade + Van de Ven -> Calafiori + Tavernier` (+1.88 xP/GW, 5-GW net +5.4,
breakeven 2.12) — marginal over the free move.

## CURRENT STATE — as at Mon 7 Sep 2026 (GW4 pre-deadline, superseded above)

**Deadline:** Sat 12 Sep 2026, 13:30 BST (12:30 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: 2 transfers, 7 Sep 2026 — `O'Reilly -> Van de Ven` and
`O.Dango -> Szoboszlai`.** Both banked free transfers used (the GW3 hold
paid for exactly this), **0 pts cost**. Bank £0.4m -> **£1.3m**. Sylvan's
call on the brief's Option 2. Also clears the 3-Brentford-attacker soft
breach the optimiser has flagged since GW3.

**Squad value** £98.7m · **Bank** £1.3m · **Captain** João Pedro ·
**Vice** Gabriel

**Why these two out, when the standing fence said otherwise.** On the live
`ROLE_INTEL.md` fence alone the optimiser did *not* want this move: forcing
O'Reilly and O.Dango out is worth **+0.14 xP/90 (+0.7 pts over a 5-GW
hold)**, essentially noise, and the unconstrained recommendation was
`Schade, Virgil -> Szoboszlai, Van de Ven` (+1.93 xP/90). The case rests
entirely on **two Trello news bites that are not yet fence rows**, priced
here as a `scenario_squad.py` run (hypothetical, wrote nothing to
`ROLE_INTEL.md`):

- **O'Reilly** — `OReilly-MCI` card, 6 Sep evening sweep: first *sourced*
  timeline for the back strain, mild ~2 weeks (misses the CL opener v Porto
  and the derby at Old Trafford), severe up to 4 weeks. **Both estimates run
  past the 12 Sep deadline.** `injury_report` still lags at DOUBTFUL 75%.
  Modelled at `stp 0.10`.
- **O.Dango** — `Dango-BRE-stp-20260901-1`: started GW1, dropped for Anthony
  GW2, started GW3 and was **hooked at half-time**. Andrews does not trust
  him for 90 minutes even when he starts him. The card proposes **no**
  magnitude; `stp 0.65` is my own sizing for this run only, not a card
  value and not approved.

With those priced in the same move becomes the optimiser's own top choice:
**+3.33 xP/90, +16.6 pts over a 5-GW hold**, free.

**That +16.6 is a conditional upper bound, not a forecast — flagged before
the decision, accepted knowingly.** `xP_adj` is points *per 90* and is blind
to start rate; `stp` enters only as the **75% XI gate**. Dropping O'Reilly to
10% and O.Dango to 65% simply makes both ineligible for the XI, and the model
swaps in the best available. So the number is the value of replacing two
players who do not play, and it decays back toward **+0.14** if the news is
wrong. This is exactly the hole roadmap **A0.5** (start-weighted objective,
gate GW5-6) is meant to close.

**Why Van de Ven and Szoboszlai specifically, and why not more money.**
Sylvan asked whether to spend up. The answer from the scored pool
(GW4-7 window, `--estimator shrunk`, intel on) is no:

- **Van de Ven** (TOT, £5.0m) is the **second-best defender in the entire
  248-player pool** on xP_adj (4.61), behind only the £8.0m Gabriel already
  owned. Nothing more expensive beats him — Virgil is 3.71. TOT carry the
  2nd-best defensive run in the window (DEF x 0.85). 100% available, 3.8%
  owned, E[pts] 5.05 on `captaincy_odds`.
- **Szoboszlai** (LIV, £7.0m) xP_adj 5.68. The next midfielder up is
  **Palmer at £9.6m for 5.70** — £2.6m for +0.02 xP_adj, and unaffordable
  anyway (£14.6m needed against £13.3m available).
- The ILP deliberately left **£1.3m unspent**: there was nothing better to
  buy with it.

**Konsa was considered and rejected — and exposed a data bug.** Sylvan's own
suggestion. He is a **contaminated prior the sweep MISSED**: absent from both
`docs/data/club_changes.json` and `provenance.json`'s `unmatched` list, so
`build_squad.load()` still returns him as **AVL** and `fixture_adjust.py` was
scoring him on Aston Villa's fixture run. Correcting his club by hand and
setting `stp 0.90` (full Arsenal debut at CB alongside Gabriel, 6 Sep, 2-1 v
Chelsea; Mosquera omitted from the 20-man squad entirely) still gives
**xP_adj 2.88 against Van de Ven's 4.61** — outside the top 14 defenders. The
live screen has him at **0.00 expected xGI over GW4-8**; all his value is
clean sheets, which the squad already owns through Gabriel. Note his CBIT/90
and start rate *still* describe Villa even after the club fix, so 2.88 is
itself only approximately right. **Background task queued** to fix the sweep,
and to fix the fact that `scenario_squad.py`'s `KNOWN_CORRECTIONS` (Enzo
CHE->MCI, Muñoz CRY->NFO) never reach `optimise_squad.py` — the weekly tool is
still scoring Muñoz on Crystal Palace's fixtures.

**Captain: B.Fernandes -> João Pedro. Vice: Thiago -> Gabriel.** Sylvan's
call. `captaincy_odds` (shrunk, intel on, neutral): João Pedro **5.50**
E[pts] v HUL(H), Gabriel 5.42 v SUN(a), B.Fernandes 5.21 — Bruno drops
because **United host City** in GW4. The trade-off is real and was taken
knowingly: **João Pedro's P(blank) is 48.8% against Gabriel's 26.3%** — this
is a ceiling pick over a floor pick, not a free upgrade. Gabriel was
presented as the floor alternative and not taken. Note also that **every
transfer resets the armband** on the live site, so this must be re-set and
verified there, not assumed.

**Chips:** all four set-1 chips available, 116 days to the GW19 expiry. No
trigger — `escalation_check` scores **0/4** over GW4-7, no doubles, no
blanks, one flagged squad player (O'Reilly, now sold).

**Ledger drift, flagged not absorbed.** O.Dango was recorded at £6.5m and
sold **live at £6.4m** — a real price fall, so squad_value+bank moves
100.1 -> 100.0. Two *unrealised* drifts remain and were deliberately not
reconciled: **Mbeumo and Thiago are both recorded at £8.0m but price £7.9m
live**, so live team value is ~£0.2m below this file's figure. **Do not treat
that £0.2m as spendable.** Root cause is roadmap **B1** (price forecasting),
gate GW3 — **now overdue**.

**Fixture window** refreshed to **GW4-7** this session (`fixture_window.json`
stamped `generated_for_gw: 4`, 7 Sep 15:36 UTC). Note `optimise_squad.py:714`
prints the header as "GW1-4" — a hardcoded `GW1-{HORIZON}` label bug, not a
stale window. Included in the queued background task, because the runbook
tells the operator to abort on a mismatched stamp and this label trains
distrust of a correct window.

**Predictions logged** for GW4 (8 players) before the deadline, via
`log_predictions`. Logged *before* the captaincy change was actioned, so the
armband recorded there is the model's own ranking, not the final pick —
`log_predictions` is deliberately intel-blind and scores the model, not
model+intel.

**ACTIONED LIVE, confirmed 7 Sep 2026, via Claude-in-Chrome browser
automation.** The Confirm Transfers panel read exactly
`O'Reilly -> Van de Ven 0 pts`, `O.Dango -> Szoboszlai 0 pts`,
`Total cost 0 pts`, active for Gameweek 4. After a **fresh reload** the site
shows 15/15, Gameweek transfers 2, **In the bank £1.3m**, and zoomed badges
confirm **João Pedro C / Gabriel V**.

**The armband save failed silently on the first attempt — third occurrence.**
Both checkboxes were ticked and the C/V badges appeared on the pitch, but a
hard reload had reverted them to B.Fernandes C / Thiago V. The transfers had
persisted; only the captaincy had not. It took a second pass, the
**"Save Your Team"** button, and the **"Your team has been saved."** banner
before it stuck. `FPL_LIVE_TRANSFER_STEPS.md`'s reload check is what caught
it — again. Do not skip it, and do not trust the on-screen badge.

**Live price drift now VERIFIED against the site, not just inferred.** The
site reports **Squad value £98.4m** against this file's £98.7m. Three held
players account for the full £0.3m: **Mbeumo £8.0m→£7.9m, Thiago
£8.0m→£7.9m, Shaw £4.5m→£4.4m**. The live **bank matched exactly at £1.3m**,
so nothing in the GW4 transfer was mispriced — the gap is entirely players
whose price has fallen since purchase. Not reconciled into `squad.json` (the
ledger is bought_for-based by design); **do not treat that £0.3m as
spendable.** Roadmap B1, gate GW3, still overdue.

---

## CURRENT STATE — as at Fri 4 Sep 2026 (GW3 pre-deadline, superseded above)

**Deadline:** Fri 4 Sep 2026, 18:30 BST (17:30 UTC) · **Formation:** 3-4-3 (unchanged)

**Last change: NO TRANSFER, 4 Sep 2026 — Sylvan's own call.** Holding the
free transfer to bank two and apply as a double transfer next week, rather
than spending it now. Ran the full Step 2f process first — fixture window
refreshed to GW3-6, `optimise_squad.py --fixtures --transfers 1` (intel ON
by default): the only 1-transfer move on the table was `Schade -> Scott`
(BOU MID, £6.0m) at **+0.11 xP/90 (+0.5 pts over a 5-GW hold)** — inside/at
the ~0.10 xP/90 noise floor, so nothing material was left on the table by
holding. A 2-transfer/-4 hit line (`Schade, Virgil -> Canvot, Rice`) was
also surfaced and the optimiser's own numbers say it's a losing move
(-1.0 pts net over 5 GWs, breakeven 6.6 gameweeks) — not actioned. That
`Schade -> Scott` move would also have cleared a soft breach the optimiser
flagged (3 BRE attackers — O.Dango, Schade, Thiago — against its own max-2
-per-club preference); still not enough on its own to justify spending the
transfer this week.

**Captain changed, 4 Sep 2026 — Sylvan's own call: Gabriel -> B.Fernandes.**
`captaincy_odds` (with intel, neutral mode) actually had **O'Reilly** ahead
of the whole squad on all three measures — E[pts] 6.60, P(haul) 16.0%,
P(blank) 19.3% (vs B.Fernandes 5.99/15.6%/39.1%) — driven partly by City
hosting a promoted Coventry side and partly by three `ROLE_INTEL.md`
adjustments-fence rows (cbit90, xgi90, stp), two extended and one brand new
that same morning's Friday review, all Sylvan's own unsourced estimates
rather than proven in-season form. With intel off, O'Reilly's E[pts] drops
to 6.32 (still highest) - so the lead is real but partly model-internal.
B.Fernandes was presented as the fully data-driven alternative with no
ROLE_INTEL dependency (2nd on E[pts], strong P(haul)), and that's the pick
Sylvan went with. **Vice left at Thiago** - not explicitly revisited this
week; note for next time that Mbeumo (E[pts] 5.62) is the model's actual
current runner-up, ahead of Thiago (4.78).

**Not yet actioned live** on fantasy.premierleague.com. This log and
`squad.json` record the decision; live-site submission is a separate,
explicit-ask-only step per the weekly-brief runbook.

**Chips:** all four set-1 chips still available, no trigger this week -
`escalation_check` confirms a routine GW3-6 lookahead, no doubles/blanks.
Bench Boost's own tracker still points to GW14 as the best remaining week
for the current bench.

**Data caveat this run.** The sandboxed shell used to run
`optimise_squad.py`/`fixture_adjust.py` gets a 403 from the live FPL API
(a known, standing limitation, not new this week) - prices are the frozen
8 Aug pre-season snapshot and rates use the PRIOR (2025/26-only) estimator.
The `fpl-research` MCP tools (`captaincy_odds`, `compare_players`, etc.) do
have live access and were used for the captaincy comparison and player
lookups above.

**Predictions logged** for GW3 before the deadline (2 new, 4 already on
file from earlier in the week).

---

## CURRENT STATE — as at Fri 28 Aug 2026 (GW2 pre-deadline, superseded above)

**Deadline:** Fri 28 Aug 2026, 18:30 BST (17:30 UTC) · **Formation:** 3-4-3 (unchanged)
**Last change:** **1 free transfer, 28 Aug** — `Sarr -> Schade`, via
`optimise_squad.py --fixtures --transfers 1` (intel ON by default).
**ACTIONED LIVE on fantasy.premierleague.com, 28 Aug 2026, via Claude-in-Chrome
browser automation:** transfer submitted (0 pts cost), captain/vice set to
João Pedro/Thiago and saved via the "Save Your Team" button, confirmed 15/15
players and correct bank on the site, captain/vice armbands verified by a
zoomed screenshot after a fresh page reload.

**Price drift found live, not previously tracked.** Sarr actually sold for
**£6.4m**, not the £6.5m `squad.json` had recorded as his price — a real
market movement this repo doesn't yet track (roadmap B1, price forecasting,
not built). Live bank on the site is therefore **£0.4m**, one below this
file's internal £0.5m (squad.json keeps its own bought_for-based £99.5m +
£0.5m = £100.0m ledger self-consistent rather than silently absorbing the
drift). **Do not treat that phantom £0.1m as spendable** — check the live
site's actual bank before the next transfer.
**Previous change:** FULL REBUILD, 6 transfers, 12 Aug (see below)
**Squad value** £99.5m · **Bank** £0.5m · **Captain** Gabriel · **Vice** Thiago
(**armband moved João Pedro → Gabriel later 28 Aug, Sylvan's own call** — see
Captaincy below)

**Captain changed again, later 28 Aug — Sylvan's own call, actioned by Sylvan
directly on the live site.** Villa's leaky defence/attack plus a poor GW1
made him want the clean-sheet floor over João Pedro's haul ceiling; moved
the armband to Gabriel himself. First attempt didn't save — ran into the
same checkbox-vs-"Save Your Team" bug documented in
`FPL_LIVE_TRANSFER_STEPS.md`, caught when I re-checked the live site and
found João Pedro still carrying the C badge. Sylvan redid it and a second
check (zoomed screenshot) confirmed Gabriel C / Thiago V. Worth noting:
`captaincy_odds` (with intel) actually agrees on expected points, not just
downside protection — Gabriel 5.93 vs João Pedro 4.77 vs Thiago 4.04,
almost entirely down to P(blank) (17.8% vs ~60% for the forwards) off the
Arsenal-at-Villa fixture. The trade-off is real, though: João Pedro's
P(haul) is still higher (10.0% vs Gabriel's 8.5%), so this is a genuine
floor-over-ceiling choice, not a free upgrade.

**Governance gap found and closed, 28 Aug 2026.** Sylvan flagged that the
dashboard's adjustments panel included players never routed through the
Trello Take Action gate. Five `adjustments` fence rows — Szoboszlai (xg90
×1.35), Ndiaye (xg90 ×1.25), Anderson (xgi90 ×1.15), Dubravka (stp 0.05),
Rice (stp 0.69) — predated the Trello board (created same day) and were
agreed directly in chat 7–12 Aug with no card behind them. Sylvan's call:
pull them from the live fence until each is re-approved through a Take
Action card + Friday review; Backlog cards were created for all five so
that can happen. **No effect on this squad** — none of the five are
currently owned, so the Sarr→Schade transfer and captaincy call above are
unchanged. Sanity-checked with a fresh `optimise_squad.py --fixtures
--transfers 1` run post-pull: top suggestion is now `Virgil -> Mosquera`
(+0.15 xP/90, +0.7 pts/5-GW), unrelated to the pull and not actioned here —
flagged for a future review, not this transfer.

**Why the transfer.** Ran per Step 2f of the weekly process: refreshed the
fixture window (`fixture_difficulty(next_n=4)` -> `fixture_adjust.py --update
--gw 2`), then `optimise_squad.py --fixtures --transfers 1` with intel
confirmed ACTIVE in the output banner — carrying the 8 bites Sylvan accepted
via the Trello board's Take Action swimlane earlier the same day (see
`ROLE_INTEL.md`'s `adjustments` fence: Mosquera's `stp` window extended
1-3 -> 1-8; O'Reilly split into `cbit90 mult 0.8` + `xgi90 mult 1.2`; 13 AVL
pool players at `xgi90 mult 0.7`). None of those eight changed the top
recommendation — the transfer the optimiser actually surfaced is driven by
Sarr's own live `injury_report` status (INJURED, 0% chance of playing,
unknown return date), which was itself accepted narrative-only in that same
Friday review (no `field_affected` — his availability flows through live
status directly, not a fence entry).

**The numbers.** `Sarr -> Schade`: +0.22 xP/90, +1.1 pts over a 5-GW hold.
Clears the ~0.10 xP/90 noise floor but is a real, not a blowout, edge. Free
transfer, no points cost. Sarr sells at £6.5m (bought for £6.5m, no rise
yet), Schade costs £6.0m — **bank moves £0.0m -> £0.5m.**

**Risk accepted:** Schade's own start rate/role at Brentford this season is
itself only lightly tested (GW1-2 data), and he sits behind Thiago in BRE's
penalty order (2nd) — this transfer trades a confirmed-out injury doubt for
a fresh, thinly-verified pick, not a like-for-like swap of certainties.

**Alternatives rejected:** holding Sarr on a 75% chance he clears late fitness
tests was the only alternative the optimiser considered — rejected because a
free transfer with no hit cost and a positive (if modest) xP/90 gain removes
that uncertainty at zero cost.

**Captaincy re-confirmed, 28 Aug 2026, post-transfer.** Per the "every
transfer resets the armband" rule, ran `captaincy_odds` (with intel, neutral
mode) fresh against the new squad's front-runners: **João Pedro** now leads
both **E[pts] (4.77)** and **P(haul) (10.0%)**, against Thiago's **4.04 /
8.6%** — a real change from the 12 Aug pick, not a formality. Armband moves
to João Pedro (CHE, home to BHA), Thiago to vice. **Captaincy is free until
the deadline** — re-confirm again if fresh GW2 team news lands before 17:30
UTC.

**HOLDING THE FIXTURE-WINDOW CAVEAT.** These figures use the GW2-5 window
stamped today. The objective remains xP per 90, still blind to how often a
player starts (roadmap A0.5, not yet built).

---

## CURRENT STATE — as at Wed 12 Aug 2026 (GW1 pre-deadline, superseded above)

**Deadline:** Fri 21 Aug 2026, 18:30 BST · **Formation:** 3-4-3 (was 3-5-2)
**Last change:** **FULL REBUILD, 6 transfers, 12 Aug** — via `optimise_squad.py`'s
exact ILP (`--fixtures --intel`), 0 pts (unlimited free pre-deadline). **Not yet
actioned live on the FPL site** — this file and `squad.json` record the decision;
Sylvan still needs to submit it on fantasy.premierleague.com before it counts.
**Previous change:** 1 transfer, 11 Aug — Botman → Van den Berg
**Squad value** £100.0m · **Bank** £0.0m · **Captain** Thiago · **Vice** B.Fernandes
(**armband swapped** — see Captaincy below)

**Why the rebuild.** Two corrections landed together on 12 Aug and neither had
been run through a full rebuild before today: **roadmap A1** (`xbonus90` —
bonus points, previously entirely absent from the model, shrunk the same
empirical-Bayes way as every other rate, plus a bounded adjustment for the
2026/27 BPS rule change) and a fix for a standing gap — `build_squad.py`'s
`load()` never applied the `contaminated`-prior exclusion the live screens do,
which the 9-10 Aug rebuild had already worked around by hand but a fresh
full-pool search would not. Both are documented in `METHODOLOGY_ALTERNATIVES.md`
and `SELECTION_FRAMEWORK.md`. XI xP/90 (fixture-adjusted, intel applied):
**56.87** — not directly comparable to the pre-12-Aug figures, which didn't
include bonus at all.

| Pos | Player | Club | Price | st% | xbonus90 | Selected on |
|---|---|---|---|---|---|---|
| GK | Raya | ARS | £6.0m | 94% | 0.30 | 19 CS, best xGC (0.74). Unchanged. |
| DEF | Gabriel | ARS | £8.0m | 94% | 0.82 | xGC 0.72, 18 CS, 3rd-highest DEF xbonus90 in the pool. Unchanged. |
| DEF | O'Reilly | MCI | £6.5m | 81% | — | xP_adj 4.67 with intel vs Mosquera's 4.28 (Mosquera's own intel boost included) |
| DEF | Virgil | LIV | £6.5m | **100%** | — | Liverpool's GW1-4 DEF x is 0.69, the best defensive run in the league |
| MID | B.Fernandes | MUN | £12.0m | **100%** | 1.11 | xGI/90 0.68, highest in game, xbonus90 2nd-highest in the pool · **VICE (was captain)** |
| MID | Mbeumo | MUN | £8.0m | 88% | 0.55 | xGI/90 0.58, delta −3.0. Unchanged. |
| MID | O.Dango | BRE | £6.5m | 81% | — | xP_adj 5.23 with intel — the cheaper route the ILP found once Palmer's budget was reallocated |
| MID | Sarr | CRY | £6.5m | 75% | 0.33 | flat xP 4.78, delta −1.1. Unchanged. |
| FWD | Thiago | BRE | £8.0m | **100%** | 0.63 | xGI/90 0.62, 22 goals · **CAPTAIN** — highest E[pts]/P(haul) on `captaincy_odds`, 12 Aug |
| FWD | João Pedro | CHE | £7.5m | 75% | **0.97** | xbonus90 4th-highest in the ENTIRE 248-player pool. Delta +7.13 remains unresolved, but bonus is a second route not riding on his finishing |
| FWD | Calvert-Lewin | LEE | £6.0m | 94% | 0.68 | 14 goals, delta −0.6. Unchanged. |
| BEN | Leno | FUL | £4.5m | **100%** | — | GK cover, effectively tied with Verbruggen (xP_adj 3.36 v 3.47) — a coin-flip, not a finding |
| BEN | Justin | LEE | £4.5m | **100%** | — | bench 1 · the autosub that matters. Unchanged. |
| BEN | Shaw | MUN | £4.5m | **100%** | — | bench 2. Unchanged. |
| BEN | Sadiki | SUN | £5.0m | **100%** | — | bench 3, replaces Evanilson — a real autosub-value downgrade the objective can't see (A0.6 not built), accepted to fund João Pedro |

**Club counts:** MUN 3 (B.Fernandes, Mbeumo, Shaw — at the cap) · ARS 2 (Raya,
Gabriel) · BRE 2 (O.Dango, Thiago) · LEE 2 (Calvert-Lewin, Justin) · LIV 1
(Virgil) · MCI 1 (O'Reilly) · CHE 1 (João Pedro) · CRY 1 (Sarr) · FUL 1 (Leno)
· SUN 1 (Sadiki). Only MUN is at the 3-per-club cap.

**Trade-offs stated, not hidden — the reconciliation this rebuild required:**

- **Mosquera's minutes-opening thesis was not wrong, it was outbid.** The
  ROLE_INTEL intel boost (stp set to 0.85, GW1-3) is still active and still
  correctly raises his score — 4.28 xP_adj with intel vs 4.02 flat without —
  but that isn't enough to beat O'Reilly (4.67) or, once Liverpool's fixture
  run is counted, Virgil (4.48). A single 1-for-1 swap search (what ran on
  11 Aug) had already found this: Mosquera → Muñoz showed +0.70 xP/90
  *without* intel, closing to a HOLD *with* intel. A full-budget rebuild can
  reach further than a 1-for-1 search — it can also drop Palmer's £9.5m
  entirely and fund two defensive upgrades plus João Pedro at once, a move no
  single swap could price. Both readings are correct; they're answering
  different questions (SELECTION_FRAMEWORK.md's transfer-mode-vs-rebuild-mode
  distinction).
- **Palmer (xP_adj 5.51, individually one of the best midfielders in the
  pool) was dropped anyway.** Not because his own number is weak — because
  freeing his £9.5m, combined with Schade's £6.0m, is what pays for O'Reilly,
  Virgil and João Pedro together. A real trade, not a free upgrade.
- **Evanilson → Sadiki is a genuine downgrade in bench value** (94% → 100%
  starts sounds like an upgrade, but Evanilson's xP_adj 3.91 beats Sadiki's
  2.79) — bench autosub value isn't in the objective at all (roadmap A0.6,
  not built), so this loss doesn't show up in the 56.87 headline number.
  Accepted as the cost of the reallocation above, not unnoticed.

### Squad shape — the archetype each position is bought for

*Added 11 Aug 2026.* This is the qualitative read behind the xP formula in
`SELECTION_FRAMEWORK.md` — what a good pick actually looks like at each
position, and the trap to avoid. Restated whenever a transfer is argued, so
"why does this player fit" has a fixed answer rather than a fresh one each week.

| Pos | Buy for | The trap |
|---|---|---|
| **GK** | Undisputed #1 at his club first — everything else is void if he's benched. Then low season xGC (his side doesn't concede good chances) and save volume as a distant second. | A keeper with strong save stats who is one bad week from losing the gloves. Starts is gate 2 for a reason. |
| **DEF** | **Both** legs at once: a side with a genuinely low xGC/team CS rate, **and** the player's own CBIT volume clearing the 10+ per-match threshold reliably (his real hit-rate, not a season average sitting near the line — see the `KNOWN FRAGILITY` note on band edges). | Either leg alone. A great individual defender on a leaky side rarely banks the 4pt clean sheet. A defender racking up CBIT on a leaky side is often busy *because* his side is under siege, not because he's a good defender — high CBIT is not automatically good news. |
| **MID** | Attacking output first (xGI/90 — a goal pays 5, an assist 3, nearly forward money), **plus** the 1pt clean sheet sitting on top for free if his side is also tight at the back. Best case is both at once, not a trade between them. | Rarer, lower-reliability route: a genuinely defensive midfielder clearing 12+ CBIRT — worth knowing exists, not worth building a pick around. |
| **FWD** | Pure goals + assists + minutes. No clean sheet credit at all, and the DC threshold is not a real route — 2025/26 data shows forwards essentially never clear 10+ CBIT in a match (0% hit-rate across every matched forward in the pool). | Treating a forward's CBIT/90 average as if it predicts anything — there's no variance to explain, so a defensive-work argument for a forward is not a real argument. Availability matters more here precisely because there's no defensive floor under a blank. |

### The 5 transfers, and why

| Out | In | Reason |
|---|---|---|
| **Lacroix** (CHE) | **O'Reilly** (MCI) | Lacroix's 57% DC was already scored generously at 0.55 by the old model, so A4 barely moved him while it raised others past him. He also carries a **Crystal Palace** record — see the contaminated fence. |
| **Dubravka** (TOT) | **Verbruggen** (BHA) | Dubravka is a **Burnley** record *and* reported second choice at Spurs. Verbruggen is a genuine first-choice keeper at the same price. |
| **João Pedro** (CHE) | **O.Dango** (BRE) | delta **+7.1** — one of the largest overperformances in the game, and unlikely to persist. |
| **Tavernier** (BOU) | **Evanilson** (BOU) | Tavernier could not start (69%, below the 75% gate). Evanilson starts 94% and is worth more as the first substitute. |
| **Kayode** (BRE) | **Justin** (LEE) | Club cap: BRE was full. Justin is the same price with 100% starts. |

**Both contaminated players fell out on their own.** The corrected DC estimator
dropped Lacroix and Dubravka without being told anything about club changes —
two independent lines of evidence landing on the same two players.

**Captaincy is provisional, and it moved on 12 Aug.** `captaincy_odds` run
against the new squad's front-runners has Thiago ahead on both E[pts] (5.15)
and P(haul) (15.1%), narrowly ahead of B.Fernandes (5.05, 9.9%) — armband
swapped, B.Fernandes to vice. **Captaincy is free until the deadline** —
re-confirm with `captaincy_odds` on team news before Fri 21 Aug, not on this
table.

**HOLDING THE FIXTURE-WINDOW CAVEAT.** These figures use the GW1–4 window stamped
for GW1. The objective remains **xP per 90**, so it is blind to how often a
player starts (roadmap A0.5 — the availability haircut is ~11%).

## CHIP STRATEGY — SET 1 (expires GW19 deadline, Fri 1 Jan 2027 18:30 GMT)

*Last reviewed: Fri 7 Aug 2026. **Review every week as part of the brief.***

**Status:** all four unused. 18 gameweeks (GW1–18) to place four chips.

### The governing constraint

Doubles and blanks are created by cup rescheduling and land overwhelmingly in
the **second half**. Confirmed from live fixture data: **GW1–6 contain no
doubles and no blanks — all 20 teams play exactly six times.**

So set 1 must be spent in a window where the ideal conditions largely don't
exist. **The bar for a "good enough" first-half chip is deliberately lower than
instinct suggests.** The failure mode to avoid is holding out for a perfect week
that never arrives and panic-dumping in GW17–18. Be precious with set 2, not set 1.

### Plan

| Chip | Target window | Trigger | Hard backstop |
|---|---|---|---|
| **Wildcard 1** | GW6–9 | Once ~6 GWs of 2026/27 xGI exist and the delta rule has real signal | GW12 |
| **Bench Boost 1** | 1–2 GWs after WC1 | Only after a bench has been deliberately built on the wildcard | GW17 |
| **Triple Captain 1** | GW10–16 | Best available Thiago/Bruno home fixture vs bottom-six, or any confirmed DGW | GW16 |
| **Free Hit 1** | Held as insurance | Injury crisis, or a blank/fixture swing if one emerges | GW18 |

### Reasoning

**Wildcard 1 is the most valuable chip in set 1.** The current squad was built on
2025/26 data — the deltas driving it are last season's. By GW6 there will be real
current-season signal, and the squad will likely need restructuring. GW6 also
follows a long break (GW5 is 18 Sep, GW6 is 10 Oct), giving time to plan.

**Wildcard 1's original priority list (from 7 Aug) is fully superseded.** The
9 Aug rebuild addressed all of it — bench rebuilt, weak defenders replaced —
while transfers were still free. **New WC1 purpose: whatever the first 6 GWs
of 2026/27 data say**, once `A0.2`/`A0.3` exist and the delta rule has live
meaning.

**Bench Boost is no longer chip-starved.** The rebuilt bench averages **92.8%
start rate**, so BB1 is no longer strictly chained to WC1 — though a *good*
bench still beats a *playing* one, so review both together at GW6.

**Triple Captain is structurally weaker without Haaland.** Most managers triple
the 74%-owned nailed premium; the realistic targets here are Thiago or Bruno —
good, not explosive. Thiago's GW1 numbers (15.1% haul, 97% starts) make him the
current front-runner, and **TC is purely a P(haul) maximisation.** Because a pre-GW19 double is not guaranteed, do not hold TC1
hostage to one. Deploy on the best home fixture against weak opposition by GW16.
Both sit on reasonable runs, but note the spread is narrow: league-wide
attacking multipliers span only ~0.89–1.11, so **player quality dominates
fixtures** when choosing a TC target.

**Free Hit is the hardest to place** in a first half with no blanks. Hold it as
insurance against an injury cluster or congestion pile-up. If nothing has
triggered it by GW17, spend it on the best available fixture swing rather than
losing it.

### Review checklist (run weekly)

1. Has a double or blank gameweek appeared in the lookahead? → re-plan immediately
2. Is any chip inside 4 gameweeks of its backstop? → escalate to a decision
3. Has the squad changed enough to alter the WC1 case?
4. Is the bench now worth boosting?
5. `escalation_check` flags chip pressure from 6 gameweeks out — treat that as the alarm

### Decisions taken

- **GW1: no chip.** Nothing to boost, no double to triple, squad freshly shaped
  with free pre-season transfers. Wildcard would be redundant while transfers
  are unlimited and free.

### External validation — 11 Aug 2026

Checked the set-1 plan above against official PL guidance and community
consensus (Fantasy Football Scout, Fantasy Football Hub) for 2026/27. Our plan
is more conservative and more sequenced than generic advice, deliberately so —
recorded here so the divergence isn't mistaken for an oversight later.

- **Bench Boost.** Consensus default is GW1 or GW2, on the logic that pre-season
  predictability beats a deliberately-built bench. We explicitly rejected GW1
  (nothing to boost, WC1 would be redundant) and chain BB1 to 1–2 GWs after WC1
  instead. Correct call given the bench already runs 92.8% starts — no reason
  to trade a good bench for an early one.
- **Wildcard.** Consensus range GW4–8, sometimes GW6. Our GW6–9 window
  (backstop GW12) overlaps but is trigger-driven — ~6 GWs of live 2026/27 xGI
  before the delta rule has real signal — rather than a fixed calendar date.
  No change indicated.
- **Triple Captain — new concrete data.** Official PL fixture list gives exact
  home dates vs promoted sides in the first half: **Bruno** hosts Ipswich GW2
  and **Coventry GW14** (inside our GW10–16 window); **Haaland** hosts Coventry
  GW3, Ipswich GW7, and **Hull GW16** (lines up with our TC1 backstop, relevant
  only if Haaland re-enters the squad). Bruno/GW14 is now the concrete
  candidate to check against `captaincy_odds` as it comes into range, rather
  than a generic "best fixture by GW16" placeholder.
- **Free Hit.** Full agreement — insurance chip, not scheduled, hold for an
  injury cluster or fixture swing. No change.
- **DGW/BGW timing.** Consensus confirms blanks/doubles won't firm up until FA
  Cup rounds resolve, typically GW26+ — consistent with roadmap **B4**'s GW12
  gate. Confirms the gate is well-placed, not arbitrary.

---

## STANDING PREFERENCES — confirmed, priced, do not re-litigate

**Haaland exclusion LIFTED, 16 Sep 2026 (Sylvan).** "Now that the season has
started we should remove the constraint ... and he should be included in the
wildcard assessment." Haaland is a candidate by default in every mode;
`--no-haaland` still excludes him and still prices the choice. The 9 Aug record
below is kept as history.

**No Haaland (superseded 16 Sep 2026).** Confirmed by Sylvan 9 Aug 2026 *after* being shown the price —
the exclusion had previously been a hardcoded name filter, and the result was
reported as "optimal" without ever being tested.

| | xP/90 |
|---|---|
| Unconstrained optimum — Haaland is in it | 49.60 |
| With the preference held | 49.54 |
| **Cost** | **0.06** (~2 pts/season) |

**Well inside model error, so effectively free.** The reverse finding matters
more than the number: **£15.5m on Haaland buys almost exactly what £12.0m on
B.Fernandes plus squad depth buys** — holding the preference gives up Haaland,
Scott and Calvert-Lewin to start B.Fernandes, Thiago and João Pedro.
`optimise_squad.py` reprices the preference on every run and prints the cost,
so it can't be silently baked into something labelled "optimal" again.
**Trigger to revisit: cost above ~0.30 xP/90** — not before.

*Squad depth over one nailed premium* — the same preference, stated differently.

---

## OVERRIDES

*Governed by `SELECTION_FRAMEWORK.md`. **Max 3 active Tier 2–3 at any time**;
Tier 1 uncapped. Every entry needs a falsification test and a scoring date — an
override without one is invalid and the model stands.*

**Active: 0 of 3.** The 9 Aug rebuild used zero overrides — every pick came
from the gates. Three candidates were considered and all three failed the
evidence standard:

- `[T2] Isak` — model excludes him (694 mins, 21% starts, baseline falls back to
  `pos+price`). **Invalid as it stands** — no representative-window rate
  supplied. Excluded, and should not be captain.
- `[T2] Cherki` — 50% starts. Legitimate candidate; needs a post-settling per-90
  split. Falsifies if he starts fewer than 3 of GW1–4.
- `[T2] Mateta` — 66% starts, fails the availability gate. Defending the 8 Aug
  swap on any other basis would be Tier 5 sunk cost. Supply a T2 number or drop it.

Tier 1 (uncapped, model inapplicable): **van Ewijk** — no PL data at all;
**Guéhi** — contaminated Palace/City prior; **Fofana** — banned to 6 Sep.

---

## OPEN METHODOLOGY ITEMS

Live gaps and standing technical notes — not resolved, not urgent unless flagged.

- **Suspensions now gate the optimiser pool (8 Nov 2026).** `build_squad.py` reads FPL's "Suspended until D Mon" against the fixture window (the until-date is the first eligible match, checked against BRE/CRY/ARS kickoffs): a ban covering every window GW sets ok=False, one ending inside it scales the start rate by the available share of window weight and is reported as STATUS SUSPENDED (partial); the GW11 run that proposed Evanilson -> Thiago (10% of GW11-14 available, back for GW14 on 5 Dec, not GW15) now proposes Sadiki -> Wirtz. Covered in `test_optimise_squad.py`; VM_OPTIMISER_TOOLS A4 closed.
- **Screens sort on season-total, not per-90.** `midfielder_screen(sort_by="xgi")`
  ranks by total xGI while displaying xGI/90, so high-rate/low-minutes players
  (Cherki, Palmer) sink out of a small `limit` and are never seen, not
  rejected. `analyze_players(names=...)` also ignores its own name filter.
  **NOT YET FIXED.**
- **Price forecasting — decide at ~GW3.** Not built; price/transfer fields
  are zero pre-season. If built: price belongs in *timing* ("is a player
  about to move"), never in *ranking* ("who to buy"). Check whether FPL's own
  Price Change Predictor is API-accessible first.
- **Goalkeeper methodology still undefined.** One real finding so far:
  saves/90 and clean sheets are anti-correlated for keepers (corr −0.58,
  n=19) — the opposite of defenders, so the GK screen can't reuse the
  defender archetype logic. Flag if GK selection comes up.
- **Midfielder clean-sheet and bonus routes are not modelled.**
  `midfielder_screen` misses value from clean sheets/bonus in a dominant
  defence — the reason Rice (184 pts, best value in his band last season)
  reads weak on the xGI screen alone. Bruno is held as vice partly *because*
  of this gap: he posts 29.6 BPS/90 while failing the CBIRT threshold, so the
  bonus route says more about him than the screen shows.
- **Roadmap staged by evidence gates, not dates** — see
  `METHODOLOGY_ALTERNATIVES.md`. The GW10 backtest is the decisive gate;
  bonus/BPS and goalkeeper methodology are the two highest-value blind spots
  found so far. Empirical-Bayes shrinkage (not full hierarchical Bayesian
  modelling) is the recommended next step, and it's what the GW10 backtest
  actually tests — it would also fix captaincy, currently a point-estimate
  decision when it's really a variance one.
- **SQLite lives at `~/.fpl-mcp/`, not in the Google Drive folder** — a sync
  client can corrupt a database mid-write. Text files stay in the folder; the
  live DB doesn't.

---

## RESULT — METHODOLOGY BACKTEST, GW10 (run Tue 17 Nov 2026)

**Scheduled: Tue 10 Nov 2026, 09:00** (task `fpl-methodology-backtest-gw10`, one-off).
**The scheduled task did not fire / left no result; run by hand Tue 17 Nov 2026,
06:05 GMT, at Sylvan's request** (VM runner, repo HEAD 03b2fcd).

Tests the xGI-first framework against real 2026/27 data rather than borrowed
literature. Splits GW1–5 and GW6–10 and asks which period-1 metric better
predicts period-2 goals+assists: **period-1 xGI, or period-1 actual G+A**.

Runs via the `predictive_backtest` MCP tool. Verified against a positive control
(xGI-driven synthetic data → correctly SUPPORTED) and a **negative control**
(goal-driven synthetic data where xGI is pure noise → correctly NOT SUPPORTED),
so the test is capable of failing.

**Pre-committed interpretation, recorded before the result is known:**
- Difference under 0.05 → inconclusive, not a refutation
- A negative result gets logged and acted on, not explained away
- The skill is not rewritten unilaterally — the case goes to Sylvan

### Results (recorded 17 Nov 2026)

**1. xGI-first framework — SUPPORTED.** `predictive_backtest(compare_shrinkage=True)`,
GW1–5 vs GW6–10, n = 83 MID/FWD (270/180 min floors). Period-1 xGI → period-2
G+A r = +0.341; period-1 G+A → period-2 G+A r = +0.269; difference **+0.072**,
above the pre-committed 0.05 inconclusive band. Persistence: xGI→xGI r = +0.514
(chance creation repeats), delta→delta r = +0.092 (finishing over-performance
does not — as expected; published ~0.63 / ~0.12). Single 5-GW split, so modest power.

**2. Per-90 shrinkage — KEEP; shrinkage TARGET is the open question.**
- D4 bake-off (n = 119, p1 floor 45 min, k estimated 8.8): MSE vs raw control
  1.753 raw · 1.541 own-last-season · **1.355 team x position** · 1.434
  position x price · 1.434 position overall. Reduction vs control by period-1
  sample: sparse (<180 min) +39.1%, moderate +20.9%, rich (450+) +3.8%, all
  +22.7% — the James-Stein pattern. Tool verdict: ADOPT (team x position).
- Walk-forward (`docs/data/priors_payload.json`, generated 10 Nov 19:38),
  mean weekly RMSE GW6–10, raw / prior / shrunk: xg90 .224/.212/**.208**;
  xa90 .131/.126/**.125**; xgc90 .856/.813/**.800**; cbirt90 3.70/3.63/**3.57**;
  cbit90 3.60/**3.30**/3.34 (the one metric where prior-only edges shrunk).
- Reading: the live estimator (own 2025/26 rate blended with 2026/27) beats both
  raw and prior-only, but a **team x position** shrinkage target beat the
  own-last-season target in the bake-off (1.355 vs 1.541). Not adopted — proposal
  to Sylvan (below).

**3. Start-rate shrinkage (A0.2) — KEEP. Kill criterion NOT met.** Walk-forward
`stp` mean RMSE GW6–10: last-16 prior **0.486**, raw 0.385, shrunk **0.372**
(−23.6% vs prior, −3.4% vs raw). Shrunk start rate beats the last-16 prior out
of sample as required. Caveat: by GW6+ the mean raw weight is 0.75–0.82, so
shrunk ≈ raw for most players; GKP k is still fixed at 8 (degenerate estimate).

**4. Start-weighted objective (A0.5) — UNDECIDED.** No existing tool compares
start-weighted ranking against per-90 ranking out of sample, so its kill
criterion cannot yet be evaluated. Needs a small backtest build. The objective
stays live in the meantime; this is a gap, not a pass.

**Captaincy calibration (`score_calibration`, gate for full Bayesian model) — FAILS,
low power.** n = 80 scored predictions (8 awaiting results). Reliability:
P(haul) 0–5% → predicted 2.9% / observed 0.0% (n 11); 5–10% → 7.9% / 15.6% (n 32);
10–20% → 12.8% / 18.9% (n 37). Brier 0.1280 vs base rate 0.1275 — **skill −0.4%**
(no better than predicting the average haul rate). E[pts] MAE 3.80, bias +0.15;
P(blank) 49.3% predicted vs 53.8% observed. Verdict **UNDER-CONFIDENT** (haul gap
+5.5%). n = 80 is small and the Brier gap tiny, but the direction is consistent
across both populated bins. Per the harness: try a lower k before a bigger model.
**The full Bayesian build is NOT justified by this result.**

### Proposals for Sylvan (none actioned — per the pre-commitment)
1. Test a **team x position** shrinkage target (or blend of it with own-last-
   season) for per-90 rates in `build_squad.py`, re-scored on the same backtest.
2. **Lower k** for the haul probabilities feeding `captaincy_odds`, then re-score
   calibration as more GWs bank. Treat captaincy P(haul) as uncalibrated until then.
3. **Build the A0.5 test** (start-weighted vs per-90 ranking, out of sample) so
   its kill criterion can actually be applied.
4. Re-schedule the next calibration read for ~GW15 (≈140 scored predictions).
5. **Position-specific forecasting** (added 17 Nov 2026, from the by-position
   re-run below): forecast DEF from team-level inputs (xGC/clean sheets,
   team x position target) with little weight on individual xGI; MID shrink to
   own-last-season for regulars, team x position for sparse-minute players; FWD
   unchanged until n allows. **Confirm first** with rolling splits across
   GW1–15 and a defensive-points test by position before touching the model.
   **TEST estimator built 17 Nov 2026 (commit 3b5bcdb):** `--estimator
   positional` in build_squad/optimise_squad (`--compare-positional` for
   shrunk vs positional). Opt-in only; weekly default stays `shrunk`. Needs an
   fpl-mcp-http restart before the VM runner tools accept it.

### By-position re-run (Tue 17 Nov 2026, 09:30 GMT)

`predictive_backtest(compare_shrinkage=True)` per position, GW1–5 vs GW6–10.
The pooled MID+FWD SUPPORTED verdict above does not hold for either position
alone.

| Pos | n | xGI→G+A r | G+A→G+A r | diff | verdict | xGI persistence | best shrink target (MSE, all) |
|---|---|---|---|---|---|---|---|
| DEF | 69 | +0.126 | +0.203 | **−0.077** | **NOT SUPPORTED** | +0.430 | team x pos 0.429 vs own-last 0.530 vs raw 0.601 (−28.6%) |
| MID | 66 | +0.323 | +0.290 | +0.032 | inconclusive | +0.521 | team x pos 1.021 vs own-last 1.087 vs raw 1.317 (−22.5%) |
| FWD | 17 | +0.152 | +0.111 | +0.040 | inconclusive (n too small) | +0.286 | team x pos 2.824 vs own-last 3.598 vs raw 3.701 (−23.7%) |

- **DEF** is a negative result outside the 0.05 band — logged per the
  pre-commitment, to be acted on, not explained away. Team x position beat
  own-last-season even for data-rich defenders (450+ p1 mins: 0.241 vs 0.332,
  −37.4% vs raw): defender attacking output behaves like a team effect.
  Walk-forward defensive metrics (above): xgc90 best on shrunk; cbit90 best on
  prior-only. k estimated 18.1.
- **MID** splits by sample size: sparse (<180 min) team x pos best (−41.5%);
  moderate (180–450) **own-last-season** best (0.907 vs team x pos 0.941). k 9.6.
- **FWD** n = 17 (21 in the bake-off) — direction only, no verdict. k 10.0.
- Power caveat: one 5-GW split; at n ≈ 70 the SE on r is ~0.12, so the DEF
  and MID gaps are leads, not settled findings.

---

## WATCHLIST — conditional decisions to revisit

Everything logged here before the 9 Aug rebuild has been closed and removed —
the players are gone and the reasoning no longer bears on the current squad.
Three open items:

**GW2 — three options recorded, none actioned (Tue 25 Aug 2026, deadline Fri
28 Aug 17:30 UTC).** Squad news: Sarr (CRY) DOUBTFUL 75%, groin — trained
Monday per Sage, expected back. Rest of squad clean. Optimiser
(`optimise_squad.py --fixtures --transfers 1`, window refreshed for GW2): best
1-transfer move gains nothing above 0.01 xP/90 — explicit HOLD from the model
itself. `captaincy_odds` (neutral): **Mbeumo** tops on E[pts] 5.41 / P(haul)
13.0% / P(blank) 21.1% / DiffUp 8.2, narrowly ahead of B.Fernandes (5.30 /
12.2% / 20.2%) — both benefit from Man Utd hosting Ipswich (promoted, treated
as league-average — likely conservative in United's favour). Predictions
logged for GW2 (Mbeumo, B.Fernandes, Thiago, João Pedro, Calvert-Lewin) before
this entry, per the mandatory pre-deadline rule.

  1. **Hold / Protect Rank** — no transfer. Captain Mbeumo. Cost 0.
  2. **Value Transfer — de-risk Sarr** — Sarr → Dewsbury-Hall (EVE, £6.5m for
     £6.5m). Edges Ødegaard at the same price and points (11 each, delta +0.71
     v +0.69): Everton's GW2-5 run is better on both ends (ATT x 1.03 v
     Arsenal 0.99, DEF x 0.94 v 1.04). Direct answer to taking Sarr's injury
     doubt seriously — equal-priced, better fixtures, no speculation. Cost 0.
  3. **Aggressive Play — compound move** — O.Dango → Sangaré (BRE, £6.5m →
     £5.5m, frees £1.0m; 13 DefCon + 2 assists on debut, Scout's explicit BUY,
     but zero 2025/26 PL minutes so he clears none of our gates — pure
     speculation) **+** Sarr → Gakpo (LIV, £7.0m, only reachable once the
     freed £1.0m stacks with Sarr's own £6.5m sale). Gakpo has an established
     personal prior, clears the 12+ CBIRT floor reliably (box-to-box, not just
     attacker), and sits on Liverpool's best DEF x in the league (0.72). Second
     transfer this window costs **-4**. The Gakpo half is model-backed: the
     Sangaré half is not.

No option actioned yet — Sylvan is holding the decision open across the week.
Revisit before Friday's deadline; update CURRENT STATE and CHANGE HISTORY the
moment one is actioned, and re-set the captain regardless of which option is
picked (captaincy is free until the deadline).

**Palmer (CHE, £9.5m)** — logged 9 Aug alongside the Enzo→Sarr swap. **Not
excluded by any gate**: 5.11 xP/90 (best midfielder in the pool, ahead of
B.Fernandes' 5.04), 88% last-16 starts. Blocked on price and the CHE club cap
(would make 3 with Lacroix + João Pedro) — a budget question, not a form
question. Revisit at Wildcard 1 or if £0.5m+ frees up sooner.

**Danso (TOT, £5.0m)** — rejected by the 75% start-rate gate (45% starts, 17
of 38) despite the best CBIT/90 in the game (11.6). Revisit only if his start
share rises; the differential case depends entirely on him playing.

---

## CHANGE HISTORY (newest first)

- **Fri 27 Nov 2026 (GW12).** `E.Le Fée -> Groß`, free, 0 pts; bank £3.9m -> £3.3m. Lineup: Justin in for Gabriel (first sub), 3-4-3 kept. Captain Mbeumo (was Tavernier), vice De Cuyper (was Mbeumo). Optimiser +0.39 xP/GW, 5-GW net +1.9. See CURRENT STATE.

### Fri 30 Oct 2026 — GW9 lineup and armband (no transfer)
Botman IN for Justin; bench Leno, Virgil, Justin, Sadiki. Captain Calafiori -> **Tavernier**
(captaincy_odds GW9 E[pts] 5.48, top on E[pts], P(haul) and P(blank)); vice Gabriel ->
**Mbeumo**. Actioned via Claude in Chrome, saved and verified after a fresh reload.

### Wed 28 Oct 2026 — GW9 transfer: João Pedro -> Barry
Free transfer, 0 pts. Sold £7.6m (ledger £7.7m: a real £0.1m fall), bought £5.6m; bank
£1.0m -> £3.0m. Optimiser +0.41 xP/GW, 5-GW net +2.0 (shrunk); +0.85 raw. Creator
consensus pick Jackson rejected on xGI/90 0.44 vs 0.69. Actioned via Claude in Chrome.
Same day: the 6 lapsed GW8 fence rows were removed from ROLE_INTEL.md (`803bd9f`) — the
adjustments fence is now empty, so every run above is on unadjusted data.

### Sun 18 Oct 2026 — record catch-up, not a new transfer — GW6/GW7 back-filled from the live site

The GW7 moves of Fri 16 Oct 2026 (`Szoboszlai -> E.Le Fée`, sold £6.9m / bought £5.7m;
`Schade -> Tavernier`, sold £6.1m / bought £6.1m; 2 free transfers, 0 pts, bank
£0.5m -> £1.7m, captain Tavernier, vice Gabriel) were made directly on the FPL site and
never recorded. `squad.json` and CURRENT STATE updated from the FPL API transfer
history and locked picks; `squad_state.py` validates. **ACTIONED LIVE by Sylvan, 16 Oct
2026, outside the brief** — no optimiser run, captaincy_odds or prediction log exists
for GW7 in this repo. GW6: no transfers, captain Mbeumo.

### Thu 17 Sep 2026 — GW5 transfer: Van de Ven -> Calafiori, captain Mbeumo

1 free transfer, 0 pts, bank £1.3m -> £0.5m. Van de Ven sold at £5.0m, Calafiori
bought at £5.8m. Captain João Pedro -> Mbeumo; vice Gabriel unchanged. Reasoning
and risks in CURRENT STATE above. **ACTIONED LIVE, confirmed 17 Sep 2026, via Claude-in-Chrome browser automation.**
Site showed 15/15, bank £0.5m, 0 pts cost; "Your team has been saved."; after a
fresh reload the badges read C Mbeumo, V Gabriel. GW5 predictions logged
(9 players) on the VM after the armband was set.

### Wed 16 Sep 2026 — methodology change, not a transfer — the optimiser now maximises points per GAMEWEEK (A0.5 live for GW5)

**UNIT SWITCH — READ BEFORE COMPARING ANY NUMBER.** From today every optimiser
figure is **xP/GW** (start rate × expected points). Every xP/90 figure earlier
in this log, including the start-rate entry below, is on a different scale and
is **not comparable**. The optimiser prints `OBJECTIVE UNIT` on every run, and
the VM runner's header names the objective.

**Sylvan's call: on for the GW5 deadline**, ahead of the roadmap's GW10 gate,
the same day A0.2 (live start rates, its precondition) went live.
`optimise_squad.START_WEIGHTED_DEFAULT = True`; `--per90` restores the old
objective.

**Why.** The optimiser maximised xP/90 and used start rate only as a hard 75%
gate, so a 76% and a 98% starter with equal xP/90 scored identically, and 74.9%
vs 75.1% differed by everything. Start rate now multiplies the score. The XI
gate drops to a 50% floor, which only excludes non-players, because the
multiplier does the discounting. The bench gate stays at 60% for buys.

**Effect on the GW5 answer** (weekly configuration, Trello quarantine ON):

| objective | free transfer | 2 transfers at −4 |
|---|---|---|
| xP/90, 75% gate (before) | Virgil -> Calafiori, +1.80 xP/90 | Schade, Virgil -> Calafiori, Tavernier |
| **start-weighted (now)** | **Van de Ven -> Calafiori, +0.95 xP/GW**, bank after £0.5m | Schade, Van de Ven -> Calafiori, Tavernier, +1.88 xP/GW, 5-GW net +5.4 |

Same buy, different sale. Virgil starts 100%, Van de Ven 78%, and the per-90
objective could not see the difference.

**Hits read differently now.** The report's "5-GW net" and "breakeven" subtract
a −4 hit, which is points per gameweek, so they were only unit-consistent once
the gain is per gameweek too. Under per-90 the free move read +9.0 over five
gameweeks; start-weighted it is +4.7. Most of that gap is the per-90 figure
counting 90s the XI does not play. Judge hits on these numbers.

**Also changed, same commit.** The squad page's "best forced transfer" tables
now choose on the same objective (they chose on xP/90 and only reported xP/GW),
and allow Haaland, matching the optimiser since this morning.

**Known simplifications.** A start is treated as a full 90, and a substitute
appearance scores nothing. A0.6 (autosub bench value) is now unblocked.

**Kill criterion:** the GW10 `predictive_backtest` (Tue 10 Nov). If
start-weighted ranking does not beat per-90 out of sample, set
`START_WEIGHTED_DEFAULT = False`, delete the flag rather than keep both, and log
the reversal here.

### Wed 16 Sep 2026 — methodology change, not a transfer — start rates now use 2026/27 starts (A0.2 live for GW5)

**Sylvan's call: on for the GW5 deadline**, one gameweek ahead of the roadmap's
GW6 gate. `build_squad.STP_ESTIMATOR_DEFAULT` is `"shrunk"`. Every optimiser and
scenario run, the squad page and the VM runner now use it.

**Why.** Every player without a ROLE_INTEL row was selected on his 2025/26
last-16 start rate, frozen. Re-scored on starts per team match, walk-forward
over 2026/27 GW2-4 (n=249), that prior was the worst estimator: RMSE 0.492,
against 0.397 for the blend. That is ~19% better, on three scored gameweeks
only, so it is a direction rather than a verdict. The blend weights each
player's prior against his live starts. Through GW4 the data puts three or
four matches ahead of last season's final sixteen (k ≈ 1-3 outfield; keepers
fall back to k=8). Full reasoning in METHODOLOGY_ALTERNATIVES.md A0.2.

**What it changes.** Start rate is not in xP/90 (that is A0.5, not built), so
this moves the **75% XI / 60% bench gates only**: who is eligible, never a
score. A ROLE_INTEL `set stp` still wins (O'Reilly stays on the fence's value,
though he has started 2 of 4). Through GW4, 34 players newly clear the XI gate
and 29 fall below it, most of the latter injured or gone and already excluded
by status. The squad itself barely moves: Van de Ven 88% -> 78% and Shaw 100%
-> 82%, both still clear.

**Effect on the GW5 answer** (weekly configuration: shrunk per-90, intel +
Trello quarantine ON, 40/30/20/10 window):

| start rate | best free transfer | 2 transfers at −4 |
|---|---|---|
| prior (before today) | Virgil -> Mukiele, +0.71 | Schade, Virgil -> Gibbs-White, Mukiele, +1.36 |
| **shrunk (now)** | **Virgil -> Calafiori, +1.80** | Schade, Virgil -> Calafiori, Tavernier, +2.86 |

Calafiori: 38% on the 2025/26 last-16 rate, 4 of 4 starts this season, 84%
shrunk. **Open question before acting:** whether those starts are a settled
role or cover for Saliba (injured). The data can't tell those apart; a
ROLE_INTEL `stp` row can, if the Friday review or the intel sweep finds it is
cover.

**Known bias.** A player who misses games injured accrues non-starts, so he
returns on a depressed rate. The status filter excludes him while out, and with
k ≈ 1-2 a few starts recover it; a `set stp` corrects it sooner.

**Dashboard ported the same day.** `build_dashboard.py` keeps its own loader, so
the player benchmarking, team benchmarking and relationships pages were still
showing the 2025/26 start rate; they now use the same blend (the stp tooltip
shows prior -> with 2026/27 starts). Its broader 450-minute pool derives its
own k, so a keeper or an edge case can differ from the optimiser's figure by a
point or two (Calafiori 85% on the page, 84% in the optimiser). The
relationships page's panel 5 now leads with 2026/27 to date, titled with the
gameweeks it scored, and keeps 2025/26's full season beneath it as a labelled
reference.

**Kill criterion:** the GW10 `predictive_backtest` (Tue 10 Nov). If shrunk
start rate does not beat the last-16 prior out of sample over GW6-10, set the
default back to `"prior"` and log it here. `--stp-estimator prior` /
`stp_estimator="prior"` reproduce the old answer at any time.

### Wed 16 Sep 2026 — strategy + methodology change, not a transfer — Haaland allowed; wildcard budget is sell value + bank

**Haaland (Sylvan's call).** The no-Haaland preference is now OFF by default in
`optimise_squad.py` and `scenario_squad.py`; `--no-haaland` opts back in.
`--haaland` is still accepted, so the VM runner's running process keeps working
before a restart. On the live pool (shrunk, fixtures GW5-8) Haaland is still not
in the optimal wildcard squad, so the change costs nothing today — it only stops
the model from being blind to him.

**Wildcard budget (methodology fix).** Rebuild mode used a fresh £100.0m. A
wildcard is unlimited free transfers, so the real budget is what the fifteen
sell for plus the bank: GW5 £98.2m + £1.3m = **£99.5m**. Kept players are now
costed at their sell price (João Pedro £7.6m, not £7.8m), matching transfer
mode. `--budget X` overrides for comparison and is refused in transfer mode.
Sources checked: full90fpl.com ("you must still work to the budget" on a
wildcard), bawler.ai ("a wildcard does not give you back money the market has
taken"), premierleague.com on the half-profit sell rule. The GW5 wildcard at
£99.5m scores the same XI xP/90 (58.83) as at £100m with a different shape
(3-4-3 keeping João Pedro, vs 3-5-2 with Gibbs-White).

**Not changed:** a doubtful player (e.g. Shaw, `d` 75%) is still selectable and
still scored at his historical start rate; the runner flags him as a warning.

`vm_runner.py`: `haaland` defaults True on `optimise_transfers`, new `haaland`
and `budget` on `optimise_scenario`, new `budget` on `optimise_transfers` — these
parameters need a server restart. Tests: `test_optimise_squad.py` (wildcard
budget arithmetic), `test_vm_runner.py` (flag mapping, budget refusal).

### Tue 15 Sep 2026 — strategy change, not a transfer — fixture window weighted towards the next gameweek

**Sylvan's call.** The optimiser's `--fixtures` objective (xP_adj over a 4-GW
window) now weights gameweeks **40 / 30 / 20 / 10**, next GW first. Until today
every fixture in the window counted equally, so a GW8 fixture moved this
week's transfer as much as GW5's. Weighting the window towards the gameweek
the transfer is actually made for is a strategy preference, not a correction.

**What changed.** `fixture_difficulty` (the one place opponent multipliers are
averaged) takes `gw_weights` and computes a weighted mean over fixtures.
`constants.FIXTURE_GW_WEIGHTS` holds the optimiser's weights, and they are
stamped into `fixture_window.json` as `gw_weights`. A window without that
stamp, or with different weights, is stale: the Mac auto-refreshes it and the
VM runner refuses until `refresh_fixture_window` is called. The per-fixture
opponent model is untouched, so `captaincy_odds` still agrees fixture by
fixture, and the `fixture_difficulty` research tool stays equal-weighted unless
asked. A double takes its gameweek's weight twice. A blank's weight drops out
and the rest renormalise, exactly as the equal mean already treated blanks.

**Effect, GW5-8, same live data both ways** (shrunk, intel ON, quarantine
OFF, no Haaland, max 2 attackers/club):

| | equal | 40/30/20/10 |
|---|---|---|
| current XI xP/90 | 56.00 | 56.27 |
| 1 FT: Virgil -> O'Reilly | +1.40, +7.0 net over 5 GW | +1.37, +6.8 net |
| 2 FT at −4: Schade, Virgil -> O'Reilly, O.Dango | +2.40, +8.0 net | +2.54, +8.7 net |
| rebuild XI xP/90 | 58.81 | 58.83 |

**The weekly recommendation is unchanged.** The rebuild swaps João Pedro and
Sadiki for Gibbs-White and Igor Jesus: Forest's attack rises 1.03 -> 1.12 with
its easiest fixtures first. Biggest team shifts:

| team | ATT x | DEF x | why |
|---|---|---|---|
| EVE | 0.96 -> 1.09 | 0.98 -> 0.81 | best fixtures come first |
| NEW | 1.17 -> 1.18 | 0.72 -> 0.62 | same |
| FUL | 1.10 -> 1.07 | 0.70 -> 0.83 | good run back-loaded |
| SUN | 0.95 -> 0.91 | 1.29 -> 1.39 | hardest fixtures first |
| ARS | 0.98 -> 0.96 | 1.09 -> 1.18 | same; worse for Raya/Gabriel short-term |

**To revert or retune:** edit `constants.FIXTURE_GW_WEIGHTS`. The next
optimiser run sees the stamp mismatch and refreshes the window. Commits
`0895b0e` (weighting), live on the VM runner the same evening.

### Tue 15 Sep 2026 — tooling, not a transfer — the optimiser runs in the cloud, with no Mac

**The gap.** The GW5 scenario run needed the Mac open for everything that
mattered: `squad.json` and the ROLE_INTEL fences came off a folder mount, the
fixture-window refresh and both optimisers (`optimise_squad.py`,
`scenario_squad.py`) ran as Mac shell commands with PuLP installed ad hoc, the
live bootstrap came from a browser download served offline, and the ticked
Trello quarantine items were hand-transcribed into a scenario file. The VM
connector exposed the 21 research tools only. Plan and full task list in
`VM_OPTIMISER_TOOLS.md`.

**Now on the VM** (`vm_runner.py`, registered by `fpl_research_mcp.py` only
when `FPL_RUNNER=1`, which the VM's systemd drop-in sets and the Mac never
does — so `repo_sync`'s `git pull` can never run against the Mac's working
tree, where `preflight.sh`'s per-file rules apply):

| tool | does |
|---|---|
| `repo_sync` | fetch + ff-only pull; runs before every other tool |
| `refresh_fixture_window` | `fixture_difficulty` -> `fixture_adjust.py --update`, stamped; removes the paste-the-table step |
| `optimise_transfers` | `optimise_squad.py`, transfer or wildcard/rebuild mode |
| `optimise_scenario` | `scenario_squad.py` with the 9-field rows passed inline |
| `optimise_matrix` / `optimise_job` | the estimator x overlay x transfers grid, run in the background (12 runs in ~3s) and polled |
| `quarantine_report`, `intel_report` | `--quarantine-report`, `intel_adjust.py --report` |
| `player_estimates` | prior/raw/shrunk x intel on/off per player — the ad-hoc GW5 dump script, made permanent |
| `squad_state` | validated `squad.json` plus live price drift |
| `repo_file`, `bench_value` | allow-listed repo text; `size_bench_value.py` with its unit-trap note |

**The rules they encode.** Defaults are the weekly configuration (shrunk,
intel ON, quarantine ON, fixtures ON, no Haaland, max 2 attackers/club); a
call that departs from it says so. Every response carries repo HEAD, window
stamp and weights, live GW, the settings, both preference costs, the
LIVE FETCH / PRICE / CLUB / STATUS / CONTAMINATED stderr lines verbatim, the
script text and structured JSON. A recommendation naming a flagged or
contaminated player comes back as an error, not a footnote (see the injury
entry below). Ties stay HOLD — the tool never re-solves one. `quarantine=True`
with Trello unreachable **fails**, rather than quietly returning a fence-only
answer that would look like an overlay answer.

**The VM is a runner, not the record.** It never commits, pushes, or writes
`squad.json`, `TEAM_CHANGE_LOG.md` or `ROLE_INTEL.md` — Friday's review on the
Mac still owns all three. It writes only `fixture_window.json` and the
`docs/data` snapshots the research tools already wrote. If origin changes one
of those under it, its copy is backed up to `~/.fpl-mcp/runner-backup/` and
reset to origin's. Any other dirty file, or a clone ahead of origin, and every
tool refuses. A window stamped for the wrong gameweek, or built with the wrong
weights, is refused too.

**Supporting changes.** `optimise_squad.py` gained `--json` (structured result
alongside the unchanged text), `--force-in/--force-out` (`scenario_squad.py`
had them; the weekly tool silently ignored them), a bank-after line, and a
PRICE OF THE PREFERENCES block in transfer mode, which had never priced either
preference. `_sell_price` moved to `squad_state.sell_price` so
`squad_state.py --json --live` can report realisable sell value without PuLP —
it shows the squad selling for **£98.2m** against the ledger's £98.7m, so
£0.5m of stated value is not spendable (roadmap B1 again).
`size_bench_value.py` had the hardcoded `GW1-4` label fixed elsewhere on
7 Sep. New `test_vm_runner.py`; all suites pass on both machines.

**Deployment.** Oracle VM, PuLP 3.3.2 with CBC installed in the service venv
(aarch64). Cron fast-forwards the clone every 15 minutes and restarts
`fpl-mcp-http` when the server's own code changed, so tool definitions never
lag the scripts they run. Commits `53ffb11`, `98135a5`.

**Trello credentials — done 16 Sep 2026.** `/etc/fpl-mcp/runner.env` (root,
0600, loaded by the unit's `EnvironmentFile=`). The old key was rejected by
Trello outright (`invalid key`, before the token was even considered — a
Power-Up key that no longer exists), so a fresh Power-Up API key and a
read-only token were generated and installed; the overlay now reads the board
live from the VM. Note the current token format is 76 chars, not 64.
**The overlay changes the GW5 answer**, which is the whole reason it exists:
fence-only says `Virgil -> O'Reilly` (+1.37), while the overlay's ticked
O'Reilly stp 0.65 drops him below the 75% XI gate and the answer becomes
`Virgil -> Mukiele` (+0.71 free; at −4, `Schade + Virgil -> Gibbs-White +
Mukiele`). Seven ticked items read, three of which change the model: O'Reilly
stp 0.75 -> 0.65 and Mosquera stp 0.85 -> 0.50 (both CHANGE the fence), O.Dango
stp 0.50 (NEW). The Villa squad-wide card's Watkins/Martinez lines are skipped
as unparseable and Ruggeri is dropped as unmatched — both reported loudly, on
every run, rather than guessed. Not yet built, deliberately: the phase-2 write
tools (`record_decision`, `publish_dashboard`, `save_scenario`), so nothing in
the cloud can change the team or the record. Also open: where the VM's
`docs/data` snapshots should live — today they stay on the VM and never reach
the public page.

### Tue 15 Sep 2026 — methodology fix, not a transfer — injured and low-chance doubtful players excluded automatically

**Found in the GW5 scenario run.** The shrunk-estimator run with the quarantine
overlay recommended **Hinshelwood** (BHA, £5.9m, 81% starts, xP_adj 5.00). FPL
flags him injured: status `i`, 0% chance, ankle, back 10 Oct. That morning's
live-status fix (Watkins) excluded only `u` (left the league) and `n` (not
available). Injuries were left to `build_squad.UNAVAILABLE`, a hand-maintained
list nobody had updated. So every answer the optimiser gave needed a hand
check against `injury_report`, and a cloud session with no one to do that
check would have passed him through.

**The rule now** (`build_squad.LIVE_STATUS_EXCLUDE`, `is_available()`):

| FPL status | treatment |
|---|---|
| `u` unavailable, `n` not available | excluded (unchanged) |
| `i` injured | **excluded**, for the whole window, even if the return date falls inside it: a partial-window injury is a hold, not a buy |
| `d` doubtful, chance below 50% (the 0/25% bands) | **excluded** (`DOUBTFUL_MIN_CHANCE = 50`) |
| `d` doubtful at 50/75%, or no chance given | selectable, printed as **STATUS DOUBTFUL** |
| `s` suspended | selectable, printed as STATUS SUSPENDED (unchanged; add long bans to `UNAVAILABLE`) |

The hand list still applies on top, for bans and cautions the live flag
doesn't carry. Every exclusion prints FPL's news text on stderr, never silently.

**Effect on the pool, live data 15 Sep.** 32 more players now fail gate 3:
29 flagged `i` and 3 flagged `d` at 25% (Gruev, J.Ramsey, Maatsen). 27 of them
were not on the hand list. The ones that could actually be picked: Hinshelwood
(81% starts), Amad (75%), Burn and Wieffer (62%). The rest were already held
back by the start-rate gates.

**Weekly recommendation unchanged, and the owned squad is unaffected.** On the
same data (shrunk, 40/30/20/10 window, quarantine off), old and new rules give
identical answers: Virgil -> O'Reilly +1.37 free, and Schade + Virgil ->
O'Reilly + O.Dango +2.54 at −4. The rebuild XI scores 58.83 either way; its
bench differs only by a solver tie between available players. The value of
the change is the quarantine-on answer that had named Hinshelwood, and every
future week in which an injured player rates well. **Shaw** (owned, bench) is
`d` 75% and stays selectable, listed under STATUS DOUBTFUL.

**Knock-ons, same commit (`53ffb11`).**
- `load()` now tags a contaminated mover `contaminated=True` even when
  `--allow-contaminated` admits him.
- The VM runner returns any recommendation that names an `i`/`u`/`n`, gate-3
  or contaminated player as `ERROR_FLAGGED_PLAYER`, not as advice. A `d`/`s`
  player comes with a warning.
- Tests in `test_live_status.py` cover the injured, 25% and 75% cases end to end.

### Mon 7 Sep 2026 — methodology fix, not a transfer — the club port reaches the dashboard

**Asked for a one-line change; it was a no-op, and that was the finding.**
`build_dashboard.py:359` hand-built the `dc_hit_rates.json` key as
`f'{name}|{team}'` instead of the new `scoring.dc_key()`. Swapping it alone
changes nothing there — *because that file still had the stale-club bug*.
Its `team` came from the frozen 8 Aug snapshot, which is exactly what the
hand-built key wanted, so the two errors cancelled.

**The real defect underneath.** `build_dashboard.py` keeps its own copy of the
loader (the same reason the 3 Sep price fix had to be ported here separately).
`FIXTURE_MAP.get(r["team"])` therefore computed `xp4_adj` — the published
dashboard's fixture-adjusted points — on the club each player left, and every
page **displayed** that club. Konsa's row read AVL and was scored on Villa's
GW4-7 run.

**Ported, splitting the lookups the same way `build_squad.py` does.** Live club
on the row, snapshot club kept as `team_prior`, and each consumer pointed at
whichever one it is actually asking about:

| reads | club | why |
|---|---|---|
| `FIXTURE_MAP` (`xp4_adj`), page display | **live** | the fixture run he will actually play |
| `LAST16`, CBIT hit map + its archive tie-break, `dc_key()`, club xGC/CS panel | **prior** | every one is a 2025/26 record |

The club panel matters most and was easiest to get wrong: keying it live would
post a mover's Villa xGC into Arsenal's average *and* remove it from Villa's,
silently corrupting both clubs in a panel that is purely a 2025/26 record.

**Verified as behaviour-preserving except where it was wrong.** Across all 311
rows, exactly two fields move: `team` and `xp4_adj`, on the 20 movers this
page's broader 450-minute gate catches (four more than the optimiser's 900:
Awoniyi, Marmoush, Savinho, Tosin). `xp`, `cbit_hit10`, `stp`, `stp_src`,
`blank` and the whole club xGC/clean-sheet panel are **identical**. Biggest
swings over the 4-GW window: Baleba 12.57 -> 15.73, Iroegbunam 12.32 -> 14.98,
N.Gonzalez 15.12 -> 13.37, Konsa 11.26 -> 10.52.

**Payload kept the same size.** `team_prior` is loader-internal and no template
reads it, but shipping it added ~16KB to each of three published pages. New
`_ship()` drops it on the way out; the built page is 632KB, unchanged. It *is*
the provenance a viewer would want beside a transferred player ("shown at ARS,
2025/26 record is AVL's") — re-add it the day a template renders that.

**NOT PUBLISHED.** All five page builders and all four `verify_*.js` scripts
pass, run in a scratch copy so `docs/` was left alone. The committed dashboard
still shows the old clubs until someone runs `publish_dashboard.sh`.

### Mon 7 Sep 2026 — tooling fix, not a transfer — `--allow-contaminated` now works where it is advertised

**Found while acting on the fence update above.** `build_squad.load()`'s
exclusion notice has ended with *"Pass `--allow-contaminated` to include them
anyway"* since 12 Aug. Only `build_squad.py`'s own `main()` ever parsed it.
`optimise_squad.py` — the weekly tool — and `scenario_squad.py` both **silently
ignored it**: the flag changed nothing, no error, and the pool came back at 234
either way. The notice was advice you could not act on where it was printed.

**Same defect as `KNOWN_CORRECTIONS`, fixed the same day** — a control that
exists in one tool and not in the one used every week. Both now parse the flag
and pass it through, and both print a loud banner when it is active, because
this is a **Tier-1 override**, not a tuning knob: it readmits players whose
rates describe a club they have left, and those numbers are not weaker
estimates but *inapplicable* ones.

**The price of the fence, now measurable.** From-scratch optimum, GW4-7:

| pool | XI xP/90 |
|---|---|
| 234 — fence on (default) | 57.31 |
| 249 — as it stood before the 15 lines were added | 57.57 |
| 267 — `--allow-contaminated` | **57.83** |

So the fence costs **0.52 xP/90** on a rebuild. **The weekly recommendation is
unchanged in all three** (`Virgil -> O'Reilly`, +0.82 xP/90 free; `Van de Ven,
Virgil -> Mosquera, O'Reilly` at −4), so nothing live turns on this.

**What the admitted pool puts back is the tell.** The unfenced optimum picks up
Enzo, **Welbeck** and **Dubravka** — and Welbeck, Dubravka and Senesi are the
exact three the ILP grabbed on 12 Aug, the incident that caused this fence to
be built (see `_contaminated()`'s docstring). Four fenced players rank inside
the top 40 by `xP_adj`: Enzo #15, Welbeck #29, Semenyo #31, Anderson #37. The
fence is not costing noise, it is holding back genuinely attractive-looking
numbers that describe the wrong club — which is what it is for.

**Also.** `fixture_adjust.py`'s own `--squad` output carried the same hardcoded
`GW1-{HORIZON}` label fixed in `optimise_squad.py` earlier today; it now reads
`window_label()` too, and its trailing "over N GWs" summary takes the horizon
from the stamp rather than the module constant.

### Mon 7 Sep 2026 — methodology fix, not a transfer — clubs now read live

**Trigger.** Running this morning's GW4 brief: `fetch_gw_history.py`'s
club-change sweep had no entry for **Ezri Konsa**, who moved **AVL -> ARS** on
deadline day. He was not in `docs/data/club_changes.json` and not in
`provenance.json`'s `unmatched` list either — so `build_squad.load()` returned
him as an Aston Villa player, `fixture_adjust.py` scored him on Villa's fixture
run, and the `contaminated` fence never fired for him.

**The name matching was never the problem.** The sweep matched him cleanly to
the archive's "Ezri Konsa Ngoyo". It detects a move by comparing the archive's
club against **the pool's** club — and the pool's club came from
`fpl_priors_2025_26_v2.json`, frozen **8 Aug 2026**, before the window shut. So
the archive said AVL, the pool said AVL, and the sweep correctly concluded
nothing had changed. **Both sides of the comparison were stale in the same
direction**, which is why it failed silently rather than loudly: there was no
disagreement left to detect. That also means the sweep could only ever see
moves completed *before* 8 Aug — exactly the 19 it found on 9 Aug, and nothing
since.

**One stale field defeated two guards at once.** The `contaminated` fence
excludes on a **team + surname** match (deliberately — see `_contaminated()`'s
Henderson note). It looks for the fence's destination club on the row. Konsa's
row said AVL, a fence line would say ARS, so even *writing the fence line
would not have excluded him*.

**It was 16 players, not one.** Checking every pool row's frozen club against
live `bootstrap-static`: Baleba, Bruno G., Danso, Delap, Enzo, Grealish,
Guessand, Iroegbunam, Johnson, **Konsa**, Lukić, Martinez, McNeil, **Muñoz**,
N.Gonzalez, Ndiaye. Only two of them — Enzo and Muñoz — were being corrected
anywhere, by a hand-maintained `KNOWN_CORRECTIONS` dict in `scenario_squad.py`,
which `optimise_squad.py` (the weekly tool) does not read. **A hand-kept list
can only hold the movers somebody already noticed.**

**Applied.** `build_squad.load()` now reads **club** from live
`bootstrap-static` on every call, on the same argument as the 3 Sep price fix
above: a stale price is a wrong budget, a stale club is a **wrong fixture
run**. Same degrade-safe pattern — falls back to the frozen snapshot with a
loud warning if the fetch fails, and prints every correction it makes.

Every row also keeps `team_prior`, the snapshot club, because prior-season
data is still keyed by it: `last16_starts.json`, `dc_hit_rates.json` (via the
new `scoring.dc_key()`) and the gameweek archive's own name tie-break all
address a 2025/26 record and must keep using the 2025/26 club. Getting the
live club right would be worth nothing if it silently dropped a mover's start
rate to `season_fallback` or his empirical DC hit rate to the parametric one.
Verified: flat `xP` is **unchanged to 2dp** for every corrected player — the
fix moves the fixture adjustment and nothing else.

**What it moves.** Over the GW4-7 window: Baleba **+3.2 pts**, Iroegbunam
+2.7, Lukić +1.9, N.Gonzalez **−1.8**, Delap −1.2, **Muñoz −1.0** (CRY's run
is materially better than NFO's), Konsa −0.8. This week's top recommendation
is unchanged (`Virgil -> O'Reilly`, +0.82 xP/90), so **no transfer decision
was made on the bad numbers** — but the candidate ranking behind it was wrong.

**Also fixed by it, unnoticed until now:** the `--role-rivals` constraint
added **6 Sep** was a silent no-op for its own motivating example. Sylvan's
`O'Reilly:MCI,Enzo:MCI` names Enzo at his real club; the pool called him CHE,
so the group matched **one** member instead of two and
`_apply_role_rivals()` skipped it by design ("silently skips a group with 0 or
1 members present"). It now binds.

**Fence updated the same day, on Sylvan's instruction.** The corrected club
fixes a mover's fixture run; it does nothing about his rates, which still
describe the club he left. The `contaminated` fence covered none of the 15.

- **15 lines added, `Grealish` removed — the block goes 19 -> 33.** Grealish is
  back at **Everton**, so his 2025/26 Everton record describes his current club
  and is not contaminated; his line excluded nobody. Audited every fence name
  against every pool row before writing: **33 lines, 33 exclusions, no
  collateral.** Two same-surname near-misses were spared by the team match —
  Dean Henderson (CRY), and a **new** one this fence introduced, Martinez at
  MUN, who is not the Emi Martinez the `AVL -> CHE` line means. That is the
  Henderson collision `_contaminated()` was built for, firing correctly.
- **The block can no longer be regenerated in one run, and that is a trap.** A
  fenced player leaves the pool, and the sweep only walks the pool, so the next
  run cannot see anyone already listed. `club_changes.json` today holds the 15
  post-snapshot movers and none of the 18 earlier ones. **Append, never
  replace** — written into ROLE_INTEL.md above the block.
- **What it costs: Enzo.** Pool 249 -> 234. This week's recommendation is
  **unchanged** at 1 and 2 transfers (`Virgil -> O'Reilly`, +0.82 xP/90), so no
  live decision moves. But the from-scratch optimum does: Enzo (MID, MCI,
  £6.9m, xP 5.39) was **in the wildcard-optimal 15** and is now excluded,
  57.57 -> **57.31 xP/90**, formation 3-5-2 -> 3-4-3 with Thiago in. That 5.39
  was a Chelsea record wearing a City badge, which is the whole point — but it
  means any wildcard or rebuild costed before today was reading Enzo too
  favourably. `--allow-contaminated` still includes him, loudly, for a Tier-1
  judgement.
- **`Guessand | AVL` in the `adjustments` fence no longer matches** — he is at
  Palace, so the Villa-exodus haircut correctly stops following him, and
  `load()` now says so out loud. (He is separately fenced as contaminated.)

**Also.** `optimise_squad.py` printed `OBJECTIVE: xP_adj over GW1-4` for a
window correctly stamped GW4 — it hardcoded the start at GW1. The weekly
runbook tells the operator to **abort** if the printed stamp does not match
the current gameweek, so that label was training the operator to distrust a
correct window. It now reads `generated_for_gw` from `fixture_window.json`
via the new `fixture_adjust.window_label()`, and prints `GW4-7`.

`test_scoring.py`, `test_apply_intel_decisions.py` and the new
`test_club_hygiene.py` all pass.

### Mon 7 Sep 2026 — GW4 — 2 transfers (both banked FTs, 0 pts) + captain change

**`O'Reilly -> Van de Ven` (£6.5m -> £5.0m)** and **`O.Dango -> Szoboszlai`
(£6.4m -> £7.0m)**. Bank £0.4m -> £1.3m. On the standing fence this move was
worth only +0.14 xP/90; with two un-fenced Trello news bites priced in
(O'Reilly's back strain at `stp 0.10`, O.Dango's rotation/hook pattern at
`stp 0.65`) it becomes +3.33 xP/90, +16.6 pts over a 5-GW hold — a figure
that is a **conditional upper bound**, since stp acts only as the 75% XI
gate (roadmap A0.5). Konsa considered and rejected (xP_adj 2.88 v Van de
Ven's 4.61) — and found to be an unflagged contaminated prior. Palmer
rejected: £2.6m more than Szoboszlai for +0.02 xP_adj. **Captain
B.Fernandes -> João Pedro, vice Thiago -> Gabriel** (E[pts] 5.50 v 5.21;
ceiling over floor, P(blank) 48.8% v Gabriel's 26.3%). See CURRENT STATE
above for the full reasoning and the ledger-drift note.

### Fri 4 Sep 2026 — GW3 — HOLD (free transfer banked) + captain change

**No transfer.** Sylvan's call: bank the free transfer to apply as a double
next week rather than take the only available 1-transfer move
(`Schade -> Scott`, +0.11 xP/90, +0.5 pts/5-GW - at the noise floor). A
-4 hit 2-transfer line (`Schade, Virgil -> Canvot, Rice`) was surfaced and
rejected on the optimiser's own numbers (-1.0 pts net/5-GW, breakeven 6.6
GWs). See CURRENT STATE above for the full reasoning, including the
BRE-attacker-cap note.

**Captain: Gabriel -> B.Fernandes.** `captaincy_odds` (with intel) had
O'Reilly leading on E[pts]/P(haul)/P(blank) all three, but a real chunk of
that edge runs through ROLE_INTEL fence rows accepted/extended in this
morning's Friday review (Sylvan's own unsourced estimates, not proven
form). B.Fernandes was the fully data-driven runner-up and is Sylvan's
pick. Vice unchanged (Thiago) - flagged that Mbeumo is the model's actual
data-driven runner-up for next time the armband is revisited.

**Not actioned live** - decision recorded here and in `squad.json` only.

### Wed 3 Sep 2026 — new feature — live Bench Boost timing forecast

**Trigger.** Sylvan: analyse GW3-19 and find the best week to play Bench
Boost for the current bench (Leno, Justin, Sadiki, Shaw). One-off analysis
found **GW14** clearly ahead of everything else (16.5 stp-weighted xP vs a
13.8 average across GW3-17) — Justin (Leeds) and Shaw (Man Utd) both draw
home fixtures against very weak-attacking sides (Ipswich, Coventry) the
same week. No blank or double gameweeks for any of the four bench teams
anywhere in the window, so a clean single-fixture comparison throughout.

**Then generalised into code**, per Sylvan's ask: `build_squad_page.py` gained
`bench_boost_forecast()`, a hand-maintained (not imported — see its own
docstring for why) copy of `fpl_research_mcp.py`'s `_team_strength()`/
`_opp_factors()` opponent-strength model. Runs on every build, reading the
CURRENT bench from `squad_state.py` and Bench Boost 1's own "Hard backstop"
from the chip table above (`chip_plan()`) as the search window's end — so a
future team change or chip-plan edit retargets this automatically, no code
change needed. Renders as a note under the Bench Boost row, and disappears
once BB1 is used or if the live fetch fails (silent-safe).

**A first cut used current-season-only team strength (no prior-season
blend) and got a different, WRONG best week** — confirmed by cross-checking
directly against `fpl_research_mcp.py`'s own `_opp_factors()` run at the
same moment (which said GW14, matching the original analysis). 2-3 games is
too thin a sample to trust alone this early in the season. Fixed by
replicating the prior-blend formula exactly (K_TEAM=6 pseudo-games), not
just approximating it.

**Wired into both weekly routines, same day, per Sylvan's follow-up ask.**
`bench_boost_forecast()` now also returns `dgw_bench` (any bench player with
a genuine double gameweek anywhere in the window) and `opportunity_arrived`
(the best week is now near-term, OR a double gameweek has been announced —
either trigger is worth flagging even if the other isn't). The published
page carries a greppable `BENCH_BOOST_OPPORTUNITY: HAS ARRIVED/not yet`
marker, and `build_squad_page.py`'s own `__main__` prints the same verdict
to stdout, so **Tuesday's** GitHub Actions log shows it every run
(`.github/workflows/fpl-weekly-refresh.yml`'s header comment updated to
document this as a customer of that routine, alongside a stale-description
fix for `captaincy_snapshot_refresh()`'s own comment, which still described
the pre-2-Sep-2026 top-3-under-one-model shape).

**Friday's intel review reads the PUBLISHED page, not a live re-run** —
`~/Documents/Claude/Scheduled/fpl-friday-intel-review/SKILL.md` gained a
Bench Boost check as its first step. That task runs in Cowork's sandbox,
which gets 403 Forbidden calling the live FPL API directly (the same
constraint already documented for `entry_summary`/`squad_actual_points`),
so it greps the marker out of `docs/index.html` — built with real network
access by Tuesday's run — rather than trying to call
`bench_boost_forecast()` itself and silently getting nothing back.

### Wed 3 Sep 2026 — methodology fix, not a transfer — build_dashboard.py now prices live too

Ported the live-pricing fix below to `build_dashboard.py` the same day,
rather than waiting for the GW4 target originally logged — same fetch,
unconditional across all three estimators, same silent-safe degrade to the
frozen snapshot if unreachable. Feeds `player-benchmarking.html`,
`team-benchmarking.html` and (via the shared payload) `relationships.html`.
Confirmed Enzo (£6.9m) and João Pedro (£7.7m) now show correctly in the
built pages' payload; full `publish_dashboard.sh` pipeline passes.

### Wed 3 Sep 2026 — methodology fix, not a transfer — optimiser now prices live

**Trigger.** Investigating why `--estimator raw`'s one-transfer recommendation
changed between two runs the same day (this morning: `O.Dango → Szoboszlai`;
later: a tie between `Schade`/`Scott`, effectively HOLD). Sylvan asked
whether Scott's price was the cause, or whether Enzo/Szoboszlai had risen out
of reach.

**Found neither, exactly.** Szoboszlai genuinely is priced out (£7.0m,
unchanged all season, £0.1m over what any single sale in the squad raises).
But Enzo had NOT risen — his live price had actually *fallen* to £6.9m
(season_change −0.1m). `build_squad.py` didn't know: it prices every player
from `fpl_priors_2025_26_v2.json`, a snapshot frozen 8 Aug 2026 (explicitly
pre-season, its own note says never to regenerate it after GW1), so it still
thought Enzo cost his stale £7.0m starting price and wrongly excluded him as
unaffordable. Confirmed by correcting only his price in a copy of the pool —
the recommendation snapped straight back to `O.Dango → Enzo`.

**This is the structural version of the 2 Sep bank fix above** — not a
one-off bookkeeping entry this time, but every affordability decision the
optimiser makes, for every player, for as long as that snapshot goes
unrefreshed (over a month by now).

**Applied:** `build_squad.py`'s `load()` now fetches live `now_cost` on
every call, in all three estimator modes — including `prior`, which was
previously fully offline for price. Degrades to the frozen snapshot's price
if the live fetch fails, same silent-safe pattern the raw/shrunk rate fetch
already used, with a new diagnostic line if any player falls back.
`optimise_squad.py --transfers 1` (prior, default) now correctly recommends
`O.Dango → Enzo`. Full `publish_dashboard.sh` pipeline and `test_scoring.py`
still pass.

**Ported to `build_dashboard.py` the same day** — see the entry above.

### Wed 2 Sep 2026 — data correction, not a transfer — bank & squad value

**Trigger.** Sylvan: bank should be £0.4m (Sarr's live sale price was £6.4m,
not the £6.5m squad.json had tracked — flagged as "KNOWN DRIFT" in the 28 Aug
entry's note the moment it happened, never applied to the actual field).

**Live-checked via `get_squad` (fpl-research MCP, entry 1041614):** confirmed
bank £0.4m. Cross-checking every player's price against that same call also
found João Pedro's live price had risen 7.5 → 7.7 independently of the Sarr
change — squad.json still had him at 7.5.

**Applied:** `squad.json` — bank 0.5 → 0.4, João Pedro price 7.5 → 7.7,
`squad_value` 99.5 → 99.7 (to match the corrected sum of all 15 prices, per
`squad_state.py`'s own consistency check). Total (squad_value+bank) is now
£100.1m, not £100.0m — correct, not a bug: a held player's price rising past
what he cost you means the team's real value has grown past the original
£100m, which only ever bound the squad at purchase time.

**Also fixed `squad_state.py`'s validator**, which had been treating
`squad_value + bank > £100m` as an error — wrong once prices can rise. The
actual invariant that can never be violated is `bank >= 0`; the budget check
was replaced with that.

### Wed 12 Aug 2026 — GW1 — FULL REBUILD via optimise_squad.py (6 transfers, 0 pts)

**Trigger.** Sylvan: "update the squad selection based on the full optimisation
run." Two model corrections had just landed and neither had been run through a
full rebuild: **roadmap A1** (`xbonus90`, bonus points — previously entirely
absent from the model) and a fix for `build_squad.py` never applying the
`contaminated`-prior exclusion the live screens use.

**Method.** `optimise_squad.py` (exact ILP, no `--transfers` = rebuild/wildcard
mode), `--fixtures --intel`. Fixture window still correctly stamped for GW1
(checked, not stale). 248-player pool (267 minus 19 excluded on the
contaminated fence).

**OUT** (6): Mosquera (ARS, £5.5m) · Van den Berg (BRE, £5.0m) · Palmer (CHE,
£9.5m) · Schade (BRE, £6.0m) · Verbruggen (BHA, £4.5m) · Evanilson (BOU, £6.0m)
— **£36.5m**
**IN** (6): O'Reilly (MCI, £6.5m) · Virgil (LIV, £6.5m) · O.Dango (BRE, £6.5m)
· João Pedro (CHE, £7.5m) · Leno (FUL, £4.5m) · Sadiki (SUN, £5.0m) — **£36.5m**

Cost **0 pts** — unlimited free transfers pre-deadline. Squad value and bank
unchanged (£100.0m / £0.0m). Formation **3-5-2 → 3-4-3**.

**Why each swap, and the trade-offs NOT hidden by the 56.87 headline number**
— full detail in CURRENT STATE above, summarised here:

- **O'Reilly, Virgil in for Mosquera, Van den Berg.** Mosquera's ROLE_INTEL
  boost (minutes opening at Arsenal, Saliba/Timber both out — strengthened
  just this week) is real and still applied, but it lifts him to 4.28 xP_adj,
  short of O'Reilly's 4.67 and Virgil's 4.48 (Liverpool's GW1-4 DEF x of 0.69
  is the best defensive fixture run in the league). A full rebuild can afford
  both upgrades at once by reallocating Palmer's price tag; a single 1-for-1
  swap search (11 Aug) could not, and correctly read as HOLD once intel was
  applied. Both answers are right — different questions.
- **Palmer dropped despite scoring individually well** (xP_adj 5.51, one of
  the best midfielders in the pool) — his £9.5m plus Schade's £6.0m is what
  funds O'Reilly + Virgil + João Pedro together. Stated as a real trade, not
  a free upgrade.
- **João Pedro in for O.Dango's old slot** (O.Dango moves into the XI
  himself, replacing Palmer/Schade's midfield minutes) — his xbonus90 (0.97)
  is 4th-highest in the entire pool. His +7.13 delta is still an open
  question the model doesn't resolve, but bonus gives him a second route to
  points independent of whether his finishing regresses.
- **Verbruggen → Leno is a coin-flip, not a finding** — xP_adj 3.47 v 3.36,
  both 100% starters at the same price; the ILP's bench objective doesn't
  distinguish tied cases like this.
- **Evanilson → Sadiki is a genuine downgrade in bench autosub value**
  (xP_adj 3.91 v 2.79) that the objective cannot see at all — bench value
  (roadmap A0.6) isn't built. Accepted as the cost of funding the rest.

**Captaincy.** Armband moves from B.Fernandes to **Thiago** —
`captaincy_odds` on the new squad's front-runners: Thiago E[pts] 5.15,
P(haul) 15.1%, vs B.Fernandes 5.05, 9.9%. B.Fernandes to vice.

**Actioned live on the FPL site, confirmed 12 Aug 2026.** All 6 transfers
submitted via Claude-in-Chrome browser automation (0 pts cost — unlimited free
transfers pre-deadline), formation set to 3-4-3, captain=Thiago and
vice=B.Fernandes confirmed by a zoomed screenshot of the armbands (per the
standing practice below of not trusting FPL's post-transfer captain default).
Final state on site: 15/15 players, £0.0m bank. Dashboard republished same
session — see commit for the exact hash.

### Tue 11 Aug 2026 — GW1 — Botman → Van den Berg (1 transfer, 0 pts)

**Trigger.** Sylvan asked which defence looked stronger this season, Brentford
or Newcastle, then whether Van den Berg would be a better pick than Botman
given that research, then actioned it — pre-deadline transfers are still free.

**Research.** 2025/26: both sides kept exactly **8 clean sheets**; Brentford
conceded fewer actual goals (1.36/match vs Newcastle's 14-game clean-sheet
drought through the back half of last season) and finished 8th vs Newcastle
lower. Summer continuity favours Brentford too — Pinnock signed a new
contract rather than leaving, Schuster (£12m CB) added as reinforcement, no
defensive departures found. Newcastle lost Trippier, Krafth, Targett and,
more relevantly, **Guimarães** (defensive-midfield shield) to Arsenal, adding
Thiaw as the one clear reinforcement — more personnel change to absorb.

**Model comparison, same £5.0m price:** xGC/90 is within noise of each other
(Botman 1.353, Van den Berg 1.356 — matches the team-level finding almost
exactly). The gap is starts: Botman 75%, Van den Berg 81%, worth **+0.19
xP/GW** (3.19 vs 3.00). Van den Berg also carries none of Botman's logged
fitness-fragility flag (ROLE_INTEL.md entry 6 — ACL surgery 2023/24, two
facial-fracture incidents in the last 18 months).

**Trade-off, stated rather than hidden.** Botman clears the 10+ CBIT
threshold (archetype `BOTH` — both routes to points); Van den Berg sits just
under it (8.9 CBIT/90, archetype `cleansheet` — reliant on clean sheets only,
no DC floor). This transfer trades the rarer two-routes profile for higher
reliability at an identical defensive quality — a real trade, not a free
upgrade, though the model reads it as net positive.

**Squad-level effect (from the dashboard's Alternative 2 panel, fixture-adjusted):
+0.12 xP/GW** — inside the project's own noise floor (~4 pts/season). Actioned
anyway because the transfer is free and the qualitative case (fitness risk,
squad continuity) isn't fully priced into the model.

**OUT** (1): Botman (NEW, £5.0m) **IN** (1): Van den Berg (BRE, £5.0m)
Bank unchanged £0.0m. Squad value unchanged £100.0m. Formation unchanged, 3-5-2.
Club counts: BRE now at the 3-per-club cap (Schade, Thiago, Van den Berg).

**Actioned live** on fantasy.premierleague.com (entry 1041614), confirmed by
Sylvan 11 Aug 2026. `squad.json` and this log updated same session.

### Mon 10 Aug 2026 — GW1 — O'Reilly/Virgil/O.Dango → Mosquera/Botman/Palmer (3 transfers, 0 pts)

**Trigger.** Sylvan: "please implement my optimal squad as transfers are
currently free." Ran `optimise_squad.py`'s transfer optimiser with
`free_transfers` set equal to the transfer count each time (correcting an
earlier answer that had wrongly priced a -4 hit pre-deadline — **transfers are
unlimited and free before the GW1 deadline**, so there is no hit to weigh).

**Method.** Compared WITH and WITHOUT the ROLE_INTEL.md `adjustments` fence
(`intel_adjust.py`, capped 0.5x-1.5x multipliers / uncapped stp overrides).
Both converge on the same 4-transfer ceiling (+0.55 xP/90), but the *cheapest
path* there differs — intel prefers Mosquera (minutes opening at Arsenal on
Saliba/Timber injuries) over Muñoz at 2+ transfers.

**Welbeck excluded.** The 4-transfer version would have added Welbeck (CHE),
but he's on ROLE_INTEL.md's `contaminated` list (BHA→CHE — his 2025/26 record
is a Brighton season, not a Chelsea one) and `build_squad.py` does not correct
for it. Flagged to Sylvan before acting; he chose the 3-transfer version
instead (O'Reilly, O.Dango, Virgil → Botman, Mosquera, Palmer), which gets
+0.49 xP/90 — nearly identical to the 4-transfer total — without relying on
the questionable number. **This is a real gap**: build_squad.py's `load()`
never applies the `contaminated` fence correction that fpl_research_mcp.py's
`_baseline()` does; worth closing before it costs a real transfer next time.

**OUT** (3): O'Reilly (MCI, £6.5m) · Virgil (LIV, £6.5m) · O.Dango (BRE, £6.5m)
**IN** (3): Botman (NEW, £5.0m) · Mosquera (ARS, £5.5m) · Palmer (CHE, £9.5m)
Bank £0.5m → £0.0m. Squad value £99.5m → £100.0m. Formation unchanged, 3-5-2.
Captain (B.Fernandes) and vice (Thiago) unchanged.

**Actioned live** via Claude in Chrome on fantasy.premierleague.com (entry
1041614) after confirming the 15/15 squad and £0.0m bank matched the computed
plan exactly. Verified post-submit on Pick Team: squad value £100.0m, bank
£0.0m, XI/bench match. `squad.json` and this log updated same session.

### Sun 9 Aug 2026 — GW1 — Enzo → Sarr (1 transfer, 0 pts)

**Trigger.** The Gate 2 methodology change (starts% now over the last 16 GWs
of 2025/26, not the full season — see CURRENT STATE and
`SELECTION_FRAMEWORK.md`). Sarr's season-total starts (63%) failed the old
75% gate; his last-16 figure (75% exactly) does not, and his flat score
(4.78 xP/90) already beat Enzo's (4.63) under either basis. `optimise_squad.py
--fixtures --transfers 1` returned **+0.42 xP/90, free** — well above the
~0.10 noise floor.

**OUT** Enzo (CHE, £7.0m) · **IN** Sarr (CRY, £6.5m). Squad value
£100.0m → £99.5m, **bank £0.0m → £0.5m.**

**Sylvan's reasoning for actioning, beyond the raw gain:** the swap drops CHE
from the 3-per-club cap to 2 (Lacroix, João Pedro), freeing a slot and £0.5m
toward **Palmer** — checked immediately after and found to be gated on price,
not on starts reliability (88% last-16, 5.11 xP/90, the best midfielder score
in the pool). Logged on WATCHLIST as a live budget question, not deferred as
a conditional one.

**Also fixed while syncing:** `fixture_adjust.py`'s own squad constant (`SQ`)
had been stale since the O'Reilly→Virgil swap two changes ago — still listed
O'Reilly instead of Virgil, and nobody had caught it because `--squad` mode
hadn't been run since. Now three files carry the squad (`TEAM_CHANGE_LOG.md`,
`optimise_squad.py`, `build_dashboard.py`) plus this one — **added to the
Step 4 sync checklist in the weekly-brief skill.**

**Captain reverted to João Pedro on confirm** — fourth occasion. Reset to
Thiago and **verified by zooming the armband.**

### Sun 9 Aug 2026 — GW1 — O'Reilly → Virgil (1 transfer, 0 pts)

Driven by `optimise_squad.py --fixtures`: Liverpool have the league's best
defensive run over GW1–4 (**DEF x 0.69** vs Man City's 1.14), and Virgil
starts 100% against O'Reilly's 76%. Squad xP_adj **49.93 → 50.02**. FPL
slotted him straight into the XI this time — no auto-benching.

**Captain reverted to João Pedro on confirm** — third occasion. Reset to
Thiago and **verified by zooming the armband** rather than a flat screenshot.

### Sun 9 Aug 2026, 01:2x BST — GW1 — Berge → Schade (1 transfer, 0 pts)

**Trigger.** Sylvan rejected the hand-picked scoring weights: *"those weights are
given by FPL and are not my choice or variables that can be optimized."* Correct —
and the `×8` on defender xGI was not even an FPL number. Rebuilt selection on
**expected points from FPL's scoring table**; this was the only change with a
clear points case.

**OUT** Berge (FUL, £5.0m, bench) · **IN** Schade (BRE, £6.0m) — bank £1.0m → £0.0m.

**Why.** Schade **xP 4.55** vs Tavernier **4.31**, so he starts and Tavernier drops
to the bench. 32 starts (84%), 8 goals, delta −1.13, £6.0m, 2.1% owned. Berge was
bench fodder at 0.09 xGI/90.

**Also fixed:** FPL again auto-benched Gabriel and O'Reilly after the transfer,
and the captaincy had reverted to João Pedro. Both corrected; Thiago restored
and verified by zooming the armband.

### Sun 9 Aug 2026, 00:45 BST — GW1 — FULL SQUAD REBUILD (9 transfers, 0 pts)

**Trigger.** Sylvan: *"I am not happy with all these inherited players. We should
start the season looking at players with the best stats in terms of starts, then
core metrics for their position/archetype."*

**OUT** (9): Virgil £6.5m, Guéhi £6.0m, Ballard £5.0m, van Ewijk £4.0m,
Diop £4.0m, Wirtz £7.5m, Hughes £4.5m, Isak £9.0m, Mateta £6.5m — **£53.0m**
**IN** (9): Gabriel £8.0m, O'Reilly £6.5m, Lacroix £6.0m, Shaw £4.5m,
Kayode £4.5m, Tavernier £6.0m, Berge £5.0m, João Pedro £7.5m,
Calvert-Lewin £6.0m — **£54.0m**

**Cost 0 pts** — unlimited free transfers pre-deadline.

**Method.** Gates applied in order per `SELECTION_FRAMEWORK.md`: 900+ minute
sample → **≥75% starts** → available now → position core metric → £100.0m /
2-5-5-3 / max 3 per club. **Zero overrides used.**

**What the availability gate alone decided:**
- **Isak out** — 21% starts. He was *captain*, with only 694 prior minutes,
  so his baseline fell back to `pos+price` — the player the model knew least
  about was wearing the armband.
- **Mateta out** — 66% starts, reversing a transfer made 21 hours earlier.
- **Cherki never entered** — 50% starts, despite the best xGI/90 in his price band.
- **Danso permanently rejected** — 45% starts, despite the best CBIT/90 in
  the game. Exactly the trap the gate exists to catch.

**Captaincy: Isak → Thiago**, from `captaincy_odds`. FPL auto-assigned João
Pedro on removal of Isak; Thiago beat him on all four measures.
**B.Fernandes retained as vice.**

**Also corrected:** FPL auto-arranged the XI wrongly after the transfers,
benching Gabriel and O'Reilly and starting Berge. Fixed with three substitutions.

**Risks accepted.** Only four players survive from 48 hours earlier (Raya,
B.Fernandes, Mbeumo, Enzo). Squad now exposed to CHE and MUN, both at the
3-player cap. **João Pedro's +7.1 delta was knowingly retained** because his
rate survives the penalty — review GW4.

**Predictions logged** to `fpl_calibration_log.jsonl` for GW1 (5 players),
before the deadline, so the week is scoreable.

---

### Pre-rebuild churn (7–8 Aug 2026) — superseded, kept as a terse record

Everything below was overwritten by the 9 Aug full rebuild — different
squad, different scoring model (xGI-delta rather than FPL's own scoring
table). Kept only so the audit trail isn't broken; the reasoning behind each
no longer applies to the current squad.

- **Fri 7 Aug, 15:40** — Vice-captain Raya → B.Fernandes (a GK vice is a dead slot).
- **Fri 7 Aug, 15:50** — Bench order: Hughes moved ahead of van Ewijk/Diop.
- **Fri 7 Aug, 16:05** — Szoboszlai → Rice, on a fixture/concentration
  rationale later found to be weak (FDR was measuring GW1 only).
- **Fri 7 Aug, 18:10** — Rogers → Mbeumo, Semenyo → Wirtz, on xGI-delta screening.
- **Fri 7 Aug, 18:55** — Methodology: xGI promoted to primary screen, delta
  demoted to a discount signal. Superseded 9 Aug — delta plays no part in
  the current xP model at all.
- **Fri 7 Aug, 19:30** — Screen fix: DC axis switched from a median split to
  the actual CBIRT/CBIT threshold.
- **Fri 7 Aug, 20:10** — Rice → Enzo, on the corrected threshold screen.
- **Sat 8 Aug, 01:30** — Fixture review: xG-derived ATT x/DEF x replaced FDR
  (FDR was later removed from the server entirely).
- **Sat 8 Aug, 11:30** — N.Williams → Ballard, on the DC-threshold floor.

Both Wirtz and Ballard were subsequently transferred out in the 9 Aug
rebuild; Mbeumo, Enzo and B.Fernandes-as-vice survive it, but on the
rebuild's own gates rather than the reasoning above.

---

## ACCOUNT CHANGES (non-team)

- **Fri 7 Aug 2026, ~17:00 BST** — manager display name changed
  "Joe de Mama" → "aSyd Reigns" via myPremierLeague settings. To clear a forced
  onboarding gate, **Arsenal was followed** on the myPL account (reversible:
  Settings → Interests) and a **pre-ticked EA Sports marketing consent was
  switched off**. FPL `favourite_team` was unaffected and remains null.
