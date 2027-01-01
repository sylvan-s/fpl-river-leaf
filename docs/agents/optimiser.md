# Squad optimiser: exogenous preferences and the pre-run dialogue

`optimise_squad.py` is an exact ILP over expected points (see its own
docstring, "THE FORMULATION"). Standing choices are layered on top as
constraints, not as edits to the underlying model:

| preference                          | default | change per run                      | disable entirely            |
|--------------------------------------|---------|-------------------------------------|------------------------------|
| exclude Haaland                      | **off** (since 16 Sep 2026) | `--no-haaland` to exclude him | (default) — `--haaland` is an accepted no-op |
| max attackers (MID+FWD) per club     | 2       | `--max-attackers-per-club N`        | `--no-max-attackers-per-club`|

Neither is an FPL rule. The real rules — £100m starting budget, 2-5-5-3 squad
shape, max 3 players per club — live in `constants.py` and never change. These
are Sylvan's standing choices, applied as constraints specifically so their
cost is measurable rather than silently baked into a result labelled
"optimal". Every run prints the point cost of holding each one ("PRICE OF
THE PREFERENCE" / "PRICE OF THE CONCENTRATION PREFERENCE").

The concentration preference exists because the objective is
`sum(score_i * x_i)` — additive across players, blind to correlation. Three
attacking returns sources from the same club can blank or explode together
on the same match result; the flat expected-value objective can't see that,
only variance can, and this codebase's solver (PuLP/CBC) doesn't do
quadratic objectives. Capping MID+FWD-per-club at 2 is the linear surrogate
for that risk.

## Before running the optimiser

Whenever a request — from Sylvan directly, or a scheduled skill such as the
weekly brief — asks to run the optimiser, open with a short statement of the
active defaults and a choice, before executing anything:

  - Haaland: allowed (exclusion is opt-in since 16 Sep 2026)
  - max attackers per club: 2
  - wildcard/rebuild budget: squad selling value + bank (not £100m)
  - performance estimator: shrunk (default in optimise_squad.py since 22 Oct
    2026; `--estimator prior` for 2025/26 rates only)

Ask (via AskUserQuestion in an interactive session) whether to proceed with
both defaults, or clear/adjust one. Do not run first and ask after — the
point of the dialogue is that the constraints shape which squad comes back,
not that they get explained afterward.

For an unattended/scheduled run with no one to ask, proceed with the
defaults above and state plainly in the output which settings were used
(the script already does this: the "pool N players · ... · no Haaland · max
2 attackers/club" line, and the PRICE OF THE PREFERENCE sections) — never
change a default silently for a scheduled run just because no one was there
to confirm it.

## Wildcard budget — selling value plus bank, not £100m

A wildcard is unlimited free transfers, not a fresh start. FPL lets you spend
what the current fifteen sell for (a fall in full, half of any rise rounded
down to £0.1m) plus the bank. Rebuild mode (no `--transfers`) therefore budgets
at `squad_state` selling value + bank, and costs any player it KEEPS at his
sell price, the same rule transfer mode uses. `--budget 100` reproduces the old
fresh-£100m answer for comparison only; `--budget` is refused in transfer mode.
Changed 16 Sep 2026 (GW5: £98.2m + £1.3m = £99.5m, not £100m).

## Trello quarantine overlay (`--quarantine`) — opt-in, off by default

`--quarantine` layers every **ticked** row item on a `Rows in model` checklist
(**Live in model** list) or a `Decisions` checklist (**Quarantined decisions**
list) onto the ROLE_INTEL fence — board reshaped 17 Sep 2026 — for that one
run only. Nothing is written to Trello, `ROLE_INTEL.md` or the repo; the
Friday review is still the only path from "approved" to "permanent". Without
the flag, output is byte-for-byte the fence-only result (verified 15 Sep 2026
by diffing before/after runs in both transfer and rebuild modes).

When stating the active defaults before a run, say whether the overlay is on.
A quarantine run can recommend a different transfer from the fence-only run —
on 15 Sep 2026 Sylvan's ticked O'Reilly stp 0.65 dropped him below the 75% XI
gate and replaced Virgil -> O'Reilly with Van de Ven -> Botman.

| flag | does |
|---|---|
| `--quarantine-report` | fetch + parse + resolve, print what each ticked item would do vs the fence (`NEW`, `CHANGES`, `REMOVES`, `same as fence`, `OUT OF WINDOW`, `DROPPED`). Never optimises. Run this first. |
| `--quarantine` | apply the overlay; touched players are marked `(quarantine: field)`, and a banner plus a per-item status table print before the results |
| `--allow-fence-only-fallback` | with `--quarantine`, run fence-only (with a loud banner) instead of exiting if Trello cannot be read |

Semantics worth knowing before trusting a result — full detail in
`trello_quarantine.py`'s docstring:

- **Replace, never stack.** Ticks stay ticked after promotion, so an overlay
  entry replaces every fence entry for the same (player, team, field).
- **Windows gate.** `GWs a-b` must contain the fixture window's target GW, or
  the fence value stands. Stricter than the fence's own `gws`, deliberately.
- **Unparseable, unmatched, ambiguous or conflicting ticks are dropped with a
  warning**, never guessed.
- **Needs `TRELLO_API_KEY` and `TRELLO_TOKEN`** in the environment — the board
  is private. Never commit them; this repo is public. `--quarantine` cannot
  combine with `--no-intel`.

## Running it from a cloud session (VM runner)

When the VM's fpl-research connector has the runner tools (`optimise_transfers`,
`optimise_scenario`, `optimise_matrix`/`optimise_job`, `refresh_fixture_window`,
`quarantine_report`, `player_estimates`, `squad_state`, `repo_file`, ...), the
same pre-run dialogue applies. State the defaults first: objective
start-weighted xP/GW, estimator shrunk, start rate shrunk, intel ON, quarantine
ON, fixtures ON, Haaland allowed, max 2 attackers/club.
The tools refuse on a stale fixture window (call `refresh_fixture_window`
first) or a clone that isn't origin's. They return a flagged player as an
ERROR, never as advice. See `VM_OPTIMISER_TOOLS.md`.

## Fixture-window gameweek weighting

`--fixtures` scores on xP_adj over a 4-GW window whose opponent multipliers are
a weighted mean, next GW first: 40 / 30 / 20 / 10 (`constants.FIXTURE_GW_WEIGHTS`,
15 Sep 2026; previously equal). The weights are stamped into
`fixture_window.json`. A window without them, or with different ones, is stale
and gets auto-refreshed (the VM runner refuses and asks for
`refresh_fixture_window`). The `fixture_difficulty` research tool stays
equal-weighted unless given `gw_weights`.

## Start rate — shrunk by default since 16 Sep 2026 (GW5)

`stp` blends each player's 2025/26 last-16 start rate with his 2026/27 starts
per team match (`--stp-estimator shrunk`, roadmap A0.2). It decides the 75% XI /
60% bench gates and is not part of xP/90, so it changes who is eligible, not
anyone's score. A ROLE_INTEL `set stp` still overrides it. `--stp-estimator
prior` restores the frozen rate; `--compare-stp` shows both. When stating the
defaults before a run, say start rate is shrunk.

## Start-weighted objective — THE DEFAULT since 16 Sep 2026 (A0.5, GW5)

Scores stp × xP per GAMEWEEK instead of xP/90, with a 50% XI floor in place of
the 75% gate. Every figure is xP/GW and is NOT comparable with the xP/90
figures logged before 16 Sep 2026, so always say which objective a quoted
number came from. `--per90` (or `start_weighted=False` on the VM runner) gives
the old objective; `--compare-start-weighted` shows both. Its 5-GW net and
breakeven lines are the unit-consistent ones for judging a −4 hit. When stating
the defaults before a run, include "objective start-weighted xP/GW".

## Newcomers — in the pool by default since 1 Jan 2027

Gate 1 used to read last season's minutes only, so new signings, promoted-club
players and fenced club movers could never be picked. Anyone with 450+ minutes
this season and no usable 2025/26 record now enters on his position's average,
blended with his own 2026/27 rates; a mover's old-club record is discarded, not
averaged in. Every other player's numbers are unchanged. `--no-newcomers` gives
the old pool. `backtest_player_pool.py` replays the season both ways.

Not under `--estimator prior`, which has no live rates to score them on. A
newcomer sharing a surname with someone else in the pool is listed as
"Henderson (CHE)": use that form in `--force-in` and in `squad.json`. When
stating the defaults before a run, include "newcomers on".

## Doubtful players — start rate cut by default since 1 Jan 2027

A player FPL flags 'd' at 50% or 75% stays selectable, but his start rate is cut
for the whole window. At 50%, or with no percentage given: 0.5 of normal next
gameweek, 0.7 after (0.62 over the default window). At 75%: 0.6, then 0.8 (0.72),
an estimate until per-percentage data builds up. He used to keep his full rate; over GW5-18 flagged players
started 38% of the time against a modelled 78%. So a Trello row that only
restates the flag is now a duplicate. A `set stp` row still wins over the cut.
`--no-doubt-rule` turns it off. `score_intel_rules.py` scores the rule every
Tuesday (`docs/data/intel_rule_scores.json`). When stating the defaults before a
run, include "doubtful players marked down".

## Automatic team news — on wherever the Trello overlay is, since 1 Jan 2027

Rows on a checklist named `Auto news — tick to veto` (on a card in **Live in
model** or **Quarantined decisions**) apply **without a tick**. Ticking one
vetoes it, the opposite of a `Decisions` checklist. Format and limits are in
`auto_news.py`: `Saka | ARS | out | GW 19 | Arsenal.com | https://...`.

It only lowers the start rate, only for the next gameweek, for at most five
players, and a hand-set start rate wins. A touched player is marked
`(NEWS: out GW19)`. The optimiser scores a four-week window, so he can still
appear in the XI or as implied captain: **never start or captain him in that
gameweek.** `captaincy_odds` does not read these rows.

A suggested sale of anyone marked down by this or by a doubtful flag carries a
`CHECK` line: part of the gain may be a short absence. Always pass that on.

`score_intel_rules.py` scores them every Tuesday and switches them off if they do
no better than the model over 20 cases. A run then prints `AUTO NEWS IS SWITCHED
OFF`; pass that on to Sylvan.

## An owned player who is out is worth nothing — since 1 Jan 2027

In transfer mode an owned player ruled out (injured, unavailable, doubtful below
50%) scores 0 for the whole window. He used to keep his full score, so he was
started, could be captained, and someone else was suggested for sale. He counts
as out even when due back inside the window, so a sale of him carries a `CHECK`
line to look at the return date. Always pass that on.

## Is the advice any good? — `score_picks.py`, every Tuesday

Replays each gameweek on the squad Sylvan really had and compares the suggested
transfer, captain and lineup with what was scored (`docs/data/pick_scores.json`).
Only gameweeks from 19 are a fair test, and there is no verdict before ten of
them. It replays rather than logs because the VM refuses every tool while it
holds unsynced log rows.

## Why did the week go well or badly? — `scorecard.py`, daily check

Once FPL has made a gameweek's points final, compares Sylvan with about 100
randomly drawn managers who were ranked near him five gameweeks earlier, and
writes `docs/scorecard.md` and `docs/data/scorecard.json`: points type, luck
against selection, players, and his line-up against the model's. It changes no
picks. Quote its `give or take` with any gap, and call nothing a cause when it
says the gap is inside the usual spread. Only averages are stored: never commit
another manager's ID or team.

## Who did not start, and did we know? — `score_misses.py`, every Tuesday

Lists every player the model gave a 70%+ start rate who did not start, sorted by
what FPL showed afterwards (`docs/data/start_misses.json`). Over GW5-18 the start
rates were right on average, so a miss is not a reason to change them: only news
about that player could have helped.

## Do predicted line-ups beat the model? — `lineup_log.py`, on the VM

Before each deadline the VM reads two predicted line-up pages and keeps them with
the model's start rates at that moment; after the gameweek it scores how often a
site was right to leave out an expected starter. It changes no picks. There is no
verdict before 30 such players per site.

The line-ups stay in `~/.fpl-mcp` on the VM: the sites' terms restrict automated
use and this repo is public. Only the counts reach `docs/data/lineup_scores.json`.
Its `last_read` shows whether each site answered; `refused` means it blocked us.
Never commit or print a line-up, read more often, or work around a block.

## squad.json corrects itself after each deadline

`squad_sync.py` (hourly GitHub workflow) reads the public picks, transfers and
chips once a deadline passes, fixes `squad.json` and logs what was missing. It
records what changed, never why. A move for the coming gameweek is invisible until
its deadline, so still log those by hand: set `gameweek` to the coming gameweek and
the sync leaves the file alone until then.

## The weekly recommendation: `teamsheet.py`

VM tool `weekly_teamsheet`. Start here when Sylvan asks for the week's
recommendation. It is complete without any Trello decision; ticking is optional
steering (his call, 1 Jan 2027). Five parts:

- **Do this**: the move or hold, eleven, bench, captain, vice, chip. Transfers use
  the weekly objective, the line-up the coming gameweek alone. Each move must add
  0.5 points a gameweek; hits are never suggested.
- **Changed by team news**: against the same model with no flags, automatic news,
  ticks or `ROLE_INTEL.md` rows.
- **Not counted above**: undecided rows tried one at a time, cards naming his
  players, and starters a predicted line-up site leaves out. None changes the team.

- **Chip plan**: see below.
- **What good managers do**: about 300 drawn from the top 100,000 by
  `manager_panel.py` (`docs/data/manager_panel.json`), with last gameweek's squads.
  It changes no pick. Each gameweek it is scored against the model, and the section
  ends with the verdict: always quote it, and never call the sample evidence while
  it says "unproven". Never store or print a manager's ID or team.

Undecided `set stp` rows for a player FPL already flags count as known. Ticking one
can RAISE him: on 1 Jan "Hill → 75%" stood against a model already at 60%.

## When to play each chip: `chip_plan.py`

Printed in the teamsheet as "Chip plan": a target gameweek and a use-by for each chip
left. The Free Hit waits for a blank that costs him four or more players, the Bench
Boost for a double of six or more clubs, the Wildcard goes just before it, and the
Triple Captain to the best captain with two matches. It says when a Wildcard is worth
playing early. This is judgement: one season has too few chips to test it.

`chip_calendar.json` lists blanks and doubles the cups make likely. Update it, and its
`checked` date, after each cup round (next: the Carabao Cup finalists, early February).
Give a double its `clubs`, the most that could play twice, when known: under six gets a
line in the plan but no chip. Two dates for one double are two entries with the same `why`.
What FPL shows always wins, so a mistake there only misdates a plan.

## Chips left, and is a Free Hit worth it?

`chip_check.py` (VM tool `chip_check`) lists unused chips and their expiry from
FPL, not `squad.json`. If a Free Hit can be played it compares holding, the free
transfers and a Free Hit squad for the next gameweek only. It has its own
one-gameweek fixture table and counts matches, so doubles and blanks are priced;
bans and doubtful flags are read for that gameweek alone. Never use the weekly
optimiser for this, and never compare the two sets of figures.

## After a Free Hit

FPL's public picks show the one-week squad. The squad he owns is the gameweek
before's: `get_squad` prints both, and `score_picks.py` allows for it. Compare
`squad.json` with the owned squad only, never report a Free Hit as an unlogged
transfer, and keep the saved free transfers as they were.

## Captain term — ON by default since 22 Oct 2026

The objective adds the XI's top scorer a second time (`c_i <= x_i`,
`sum(c_i) == 1`), so a squad is valued with an armband on it rather than as a
flat sum. Every XI total — current squad, gains, the PRICE OF THE PREFERENCE
blocks — includes the captain, so figures are not comparable with those logged
before 22 Oct 2026. One captain covers the whole fixture window (per-gameweek
captains are the v2 roadmap item). The armband itself is still chosen weekly
with `captaincy_odds`; the optimiser only prints the captain it implies.
`--no-captain` gives the flat XI sum back; `--compare-captain` runs both and
re-scores both squads the same way (best XI + armband) so the gap is what
picking with captaincy in mind is worth. When stating the defaults before a
run, include "captain term on". The VM runner tools have no switch for it yet,
so they run with it on.
