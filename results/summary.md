# Experiment 1 MVE — results summary (grid completed 2026-09-14)

Data: 14 cells x 60 runs (20 tasks x 3 seeds), depth 2, members gpt-5.6-luna, strong lead
gpt-5.6-terra, reasoning effort low. Full table: results/table.txt. Pooled contrasts below
are bootstrap 95% CIs of the difference in solve rate (best member exact on 30 held-out points).

## Findings against the pre-registered predictions

P2 (lateral visibility hurts): SUPPORTED. Lateral off 55.6% vs on 41.4%, difference +14.2
points [+6.9, +21.4], n=360 per level. Holds within each lead strength (weak +16.1 [+6.1,
+26.7]; strong +12.2 [+1.7, +22.2]). Per task: lateral-off solved more in 13 of 20 tasks,
tied in 6, fewer in 1. Final diversity 0.20 vs 0.04 [+13.3, +18.1]; the diversity curves
show the lateral cells collapsing by round 1-2.

P1 (private > pooled > digest on solve rate): NOT SUPPORTED. Lateral off, both leads:
private 56.7%, pooled 58.3%, digest 51.7%; every pairwise CI includes zero.
P1 on diversity (digest lowest): SUPPORTED. Digest 0.11 vs private+pooled 0.24, difference
-13.4 [-17.4, -9.1]. Digest also raised MEAN member accuracy (+6.7 points [+3.3, +10.5])
without raising the best member: the aggregate view pulls the average up and the
diversity down, and the team's best answer is no better.

P3 (private >= indep > solo; indep above pooled and digest): PARTLY. indep 61.7% vs solo
38.3%, +23.3 [+5.0, +40.0]. indep vs private/weak 61.7% vs 60.0%, +1.7 [-15.0, +18.3];
indep vs all weak-lead lateral-off cells +3.9 [-10.6, +17.2]. The lead's messages add
nothing measurable over four independent searches at this depth.

P5 (strong lead improves every lead cell): NOT SUPPORTED. Weak 49.7% vs strong 47.2%,
+2.5 [-5.0, +9.7]; no cell improved beyond noise.
P6 (strong lead helps digest most): SIGN REVERSED, not significant. Digest weak 56.7% vs
strong 46.7%, -10.0 [-28.3, +6.7]; digest diversity 0.13 vs 0.09.
P7 (diversity ordering unchanged by lead strength): SUPPORTED.

Manipulation checks: 3 of 9,600 lead messages in private/pooled cells matched a
solution-content pattern (0.03%); lookup-table share of final candidates 0.4-4.6%.

## The meaning, in plain words
Members that can see each other's candidates converge within one or two rounds and solve
fewer tasks; the lead's channel (private, pooled, digest) does not change how many tasks
the team solves, though the digest makes members more alike and better on average. A
stronger lead does not help, and in the digest cell it may hurt. Four independent searches
beat one search by 23 points; no organizational structure beat four independent searches.

## Limits
One task family, one depth, 60 runs per cell: cell-level differences under about 15 points
are not detectable; pooled contrasts (n=360) detect about 8. The private lead's rule
("direction only, never a rule") may have made its channel inert by construction.

## Post-hoc cell indep_lat (run 2026-09-14 after the grid; prediction written first)
indep_lat (4 members, charters, peers visible, no lead): 36.7% [25.0, 48.3], final
diversity 0.03, diversity by round 0.26 0.10 0.07 0.04 0.03 0.03. Prediction (about 40%,
diversity < 0.10): met.

Top-level 2x2, solve rate (lead row pools the six provision x lead-strength cells):
                 lateral off   lateral on
  no lead        61.7 (indep)  36.7 (indep_lat)
  lead           55.6          41.4
  solo 38.3
Contrasts: indep_lat vs indep -25.0 [-41.7, -8.3]; indep_lat vs solo -1.7 [-20.0, +16.7];
indep_lat vs lateral-on lead cells -4.7 [-17.2, +8.9]; indep_lat vs lateral-off lead
cells -18.9 [-31.7, -5.6].
Plain meaning: four members who see each other solve as many tasks as one member alone;
the lead neither adds to nor repairs the damage; hierarchical integration is neutral,
peer integration is what hurts.

## Strong-members check (post-hoc, run 2026-09-14/15; prediction written first)
Members gpt-5.6-terra, no lead, same tasks. Calibration: solo 46.7% at depth 2 (luna: 38.3%),
0.0% at depth 3 (luna: 0.0%); depth 2 used. Table: results/table_strongmembers.txt.
  solo 46.7 [35.0, 60.0]; indep 65.0 [53.3, 76.7]; indep_lat 55.0 [43.3, 68.3], final div 0.04.
Contrasts (bootstrap 95% CI): indep vs indep_lat +10.0 [-6.7, +26.7] (luna: +25.0 [+8.3, +41.7]);
indep_lat vs solo +8.3 [-8.3, +26.7] (luna: -1.7); interaction, lateral cost strong minus weak,
-15.0 [-40.0, +10.0]. Per task: strong 6 indep / 12 tie / 2 indep_lat; weak 9 / 11 / 0.
Diversity by round, indep_lat: strong 0.26 0.08 0.03 0.04 0.03 0.04; weak 0.26 0.10 0.07 0.04 0.03 0.03.
indep_lat mean member accuracy 0.87 vs indep 0.81 (+6.3 [-1.1, +13.9]).
Prediction (gap >= 10 points; diversity < 0.10): gap 10.0 on the point estimate, CI includes
zero; diversity met.
Plain meaning: stronger members converge exactly as fast under peer visibility (same diversity
curve), but they converge on a better candidate, so the team keeps part of the value of four
searches (indep_lat above solo by 8 points, versus 0 with weak members). The cost of peer
visibility is 25 points with weak members and 10 with stronger ones; the difference between the
two is inside noise at 60 runs per cell. Caveat: terra is only modestly stronger than luna on
this task (solo 46.7 vs 38.3; both 0 at depth 3).

## Process: how members coordinate under peer visibility (from the round logs)
Round 0 is the same in every cell: 70% of members hold an identical candidate, in 32/60 runs
three or more hold the decoy (the simple rule fitting the 8 training examples).
Round 1 splits the cells. Share of members holding a candidate identical to another member's,
by round: indep (no peers) 70, 50, 42, 41, 49, 50%; indep_lat (peers) 68, 82, 87, 89, 90, 89%;
indep_lat strong members 76, 89, 95, 95, 94, 90%; digest/weak lead (no peers) 71, 64, 62, 58,
60, 62%. Runs with a >=3-member consensus on a WRONG candidate, rounds 1-5: indep 12, 12, 11,
14, 12; indep_lat 33, 33, 38, 34, 33. On the TRUE rule at round 5: indep 11, indep_lat 11,
indep_lat strong 19, digest 18.
Who gets copied: of round-1 adoptions of a peer's candidate, 98% adopt the peer with the
highest training accuracy (a repaired decoy at that point); 41% the round-0 majority.
Consequences: teams ever reaching the exact rule 39/60 (indep) vs 26/60 (indep_lat); best-member
accuracy by round 0.67 0.80 0.84 0.87 0.91 0.93 vs 0.67 0.72 0.72 0.76 0.78 0.82; correct rule
abandoned after being found: 4 of 22 runs (indep_lat) vs 2 of 37 (indep).
Plain meaning: coordination is copying the candidate that currently fits the data best; after
round 1 a visible team is one hypothesis held by four members. Stronger members copy just as
much (95% identical) but the consensus lands on the true rule more often (19 vs 11 runs).

## Peer-message cells (post-hoc, run 2026-09-15; predictions M1-M3 written first)
Terminology: lateral (_lat) = peer OBSERVATION of candidates; _msg = peer EXCHANGE (one line per
member per round; formula not allowed in the message).
  indep_msg      53.3% [41.7, 65.0], final div 0.08 (by round 0.26 0.20 0.15 0.11 0.09 0.08),
                 mean member accuracy 0.87.
  indep_msg_lat  36.7% [25.0, 48.3], final div 0.02.
Contrasts: indep_msg vs indep_lat +16.7 [0.0, +33.3]; indep_msg vs indep -8.3 [-25.0, +10.0];
indep_msg diversity vs indep -0.14 (CI excludes 0); indep_msg mean accuracy vs indep +7.1
[+1.1, +12.8]; indep_msg_lat vs indep_lat +0.0.
Message content (1,440 messages in indep_msg): 97% describe a hypothesis family or region; by a
stricter reading most state the member's current rule in words ("retain 4x-4 below 200, parity
split above"); 15% report a failure; proposals to divide the search among members: see count
below (essentially none; the regex hits were "parity split", a rule, not a work split). Code-like
formula breaches 2.2%.
Scoring: M1 solve rate above indep_lat: met (+16.7, CI touches 0); M1 final diversity > 0.10:
not met (0.08; 0.11 at round 3). M2 (does not beat indep; < 20% split proposals): met. M3
(observation dominates when both channels open): met exactly (36.7 = 36.7).
Plain meaning: given a channel and no reason to differ, members broadcast their current belief
in words; nobody divides the work. Exchange in prose is a lossier copy of observation: it
converges more slowly (final diversity 0.08 vs 0.03) and costs less (-8 vs -25 points against
indep), and it raises the average member like the digest does. With candidates also visible,
the messages change nothing.

## VERSION 4 (team objective; the organization submits its own answer) — run 2026-09-15, 960 runs
Full table: results/table_v4.txt. TEAM = the submitted answer exact on held-out; BEST = best member's
final candidate (potential); gap = TEAM - BEST.
Cells (TEAM / BEST): solo 38.3/38.3 (v3 run); indep 55.0/60.0; indep_obs 38.3/41.7; indep_msg 28.3/48.3
(no answer 60%); indep_lat 33.3/41.7 (no answer 33%).
Weak lead, lateral off: private 41.7/53.3, pooled 51.7/51.7, digest 55.0/58.3; on: 35.0, 40.0, 35.0 (gap 0).
Strong lead, lateral off: private 33.3/53.3, pooled 45.0/55.0, digest 31.7/41.7; on: 25.0, 33.3, 33.3.
Pooled contrasts (TEAM): lateral off vs on +9.4 [+2.2, +16.4]; weak vs strong lead +9.4 [+2.5, +16.9]
(lateral off: +12.8 [+2.8, +22.8]); indep screen vs all 12 lead cells +16.7 [+3.6, +29.4]; indep vs
indep_msg +26.7 [+10.0, +43.3]; indep vs indep_lat +21.7 [+5.0, +38.3]; provision effects all inside noise
(private lowest, pooled highest).
Search unchanged by the objective: BEST solve rates within noise of v3 in every cell (indep 60.0 vs 61.7;
private/weak 53.3 vs 60.0; digest/weak 58.3 vs 56.7; indep_obs 41.7 vs v3 indep_lat 36.7; indep_msg 48.3 vs
53.3); diversity curves identical to v3.
What leads did at submission (lateral off, 180 runs per lead strength): weak lead copied a member 130
times (the truly best member 104 of those) and constructed its own 48 times; strong lead copied 102
(best 91) and constructed 68. Team solved when the lead copied: 66% (weak), 63% (strong); when it
constructed its own: 6% (weak), 3% (strong) — while in the strong lead's own-construction runs the best
member had the exact rule 32% of the time. The strong lead overrides correct members.
Talk cells at the decision step: emergent lead (all four naming the same member) 0 of 60 in both cells;
indep_msg statements were formulas 205/240 (candidates not visible) and only 24/60 runs reached one
answer; indep_lat statements were names 181/240, 40/60 reached one answer, consensus came from members
already holding the same candidate, not from deferring to one.
Predictions: V1 no (private 41.7 < indep 55.0); V2 no on solve rate, yes on diversity; V3 partly; V4 yes
(all six pairs); V5 partly (indep_obs at 38 as predicted; indep_msg lowest, not above); V6 no; V7 half
(strong lead constructs more, but its gap is worse, -20 vs -12); V8 no, reversed.
Plain meaning: telling members they are a team changed nothing in how they searched. What changed is
that the organization now has to produce its answer, and every way of doing that costs: the mechanical
screen 5 points, the weak lead 0-12, the strong lead 10-20, the members deciding among themselves
22-27. The oracle in v3 had hidden this integration loss. The stronger lead loses more because it
substitutes its own construction for members' correct candidates. Peer observation still collapses
diversity in one round and still costs about 9 points. No organization beat the mechanical screen.

## Full-memory talk cells (post-hoc, run 2026-09-15; predictions M1-M3 written first)
Same as indep_msg / indep_lat except every member sees the whole message transcript every round.
  indep_msg_mem  TEAM 40.0 [28.3, 51.7], BEST 46.7, no answer 46.7% (v4 one-round memory: 28.3 / 48.3 / 60%)
  indep_lat_mem  TEAM 30.0 [18.3, 41.7], BEST 31.7, no answer 36.7% (v4: 33.3 / 41.7 / 33%)
Contrasts: indep_msg_mem vs indep_msg +11.7 [-5.0, +28.3]; indep_lat_mem vs indep_lat -3.3 [-20.0, +13.3];
indep vs indep_msg_mem +15.0 [-3.3, +33.3]; indep vs indep_lat_mem +25.0 [+8.3, +41.7].
Emergent lead (all four naming the same member): 0 of 60 (msg_mem), 1 of 60 (lat_mem); v4: 0 and 0.
Messages proposing a split or deferring to someone: 53 of 1,440 (msg_mem), 14 of 1,440 (lat_mem); the
messages remain statements of the member's current rule.
Scoring: M1 half (no-answer fell 60 -> 47% in msg, not in lat); M2 no (1 of 120); M3 half (msg up, lat down;
both below indep). Persistent memory is not the missing ingredient; the null on self-organization stands.

## Strong members in the self-organizing cells (post-hoc, run 2026-09-15; predictions S1/S1'/S2/S3 written first)
Same two cells as the full-memory run, members on gpt-5.6-terra instead of gpt-5.6-luna; nothing else changed.
  indep_msg_mem  TEAM 46.7 [33.3, 58.3], BEST 58.3, no answer 35.0%  (luna: 40.0 / 46.7 / 46.7%)
  indep_lat_mem  TEAM 50.0 [38.3, 61.7], BEST 53.3, no answer 23.3%  (luna: 30.0 / 31.7 / 36.7%)
Contrasts (TEAM): terra vs luna, msg_mem +6.7 [-11.7, +25.0]; lat_mem +20.0 [+3.3, +36.7].
Terra ceiling: v3 terra indep best-member 65.0 vs terra indep_lat_mem TEAM 50.0: +15.0 [-1.7, +31.7].
Emergent lead (all four naming the same member at the decision): 0 of 60 and 0 of 60. Statements naming a
member: 0 of 240 in both cells.
Diversity by round, terra: msg_mem 0.26 0.16 0.13 0.09 0.09 0.07; lat_mem 0.25 0.10 0.07 0.04 0.04 0.03 (same collapse as luna).

CORRECTION to the luna memory-cell paragraph above. The count "messages proposing a split or deferring to
someone: 53 of 1,440 (msg_mem), 14 of 1,440 (lat_mem)" used a keyword regex that matched the word "split"
in "parity split" and "threshold split", i.e. descriptions of the RULE, not proposals to divide the work.
Re-read with a stricter pattern (only phrases that assign work to a person, or hand the decision to a
named member), the counts are: division of labour 0 of 1,440 (luna msg_mem), 0 of 1,440 (luna lat_mem),
0 of 1,366 (terra msg_mem), 0 of 1,411 (terra lat_mem); deference 0, 0, 0 and 4 (terra lat_mem; all four
are "adopt Agent 0's correction", i.e. adopting a belief, not delegating the decision). The earlier
figures overstated proposals; the conclusion is unchanged and stronger: no member in any cell, at either
capability level, proposed dividing the search or handing the decision to another member.

Scoring: S1 (N's hypothesis: emergent lead >= 20% of runs or followed division of labour >= 10%) no.
S1' (Claude's: emergent lead <= 5 of 60, split proposals < 5% of messages) yes. S2 (no-answer falls) yes,
46.7 -> 35.0 and 36.7 -> 23.3. S3 (terra lat_mem TEAM below terra indep ceiling) yes, 50.0 vs 65.0.
Reading: the stronger model is a better searcher and a better converger (higher BEST, fewer no-answers,
higher TEAM in the see+talk cell), but the realized structure is the same: statements of one's own rule,
convergence on the best-fitting peer, no roles, no lead, no decision rule. Decision rule from the prereg:
S1' held, so the claim "self-organization needs a stronger model" is closed at two capability levels
within one model family; sol is not run.

## Minimal sol check (post-hoc, run 2026-09-15; prediction written first)
indep_lat_mem, members on gpt-5.6-sol, 20 tasks x seed 0 (same 20 tasks as seed 0 of the luna and terra cells).
  sol   TEAM 60.0 [40.0, 80.0] (12/20), BEST 60.0, gap 0, no answer 10.0% (2/20), final diversity 0.00
  same 20 tasks, seed 0: terra TEAM 11/20, no answer 4/20; luna TEAM 5/20, no answer 9/20
Emergent lead 0 of 20; statements naming a member 0 of 80. Messages 480: division of labour 0; deference 7,
all "agree with Agents 0 and 1 ..." (agreement on a belief; nobody hands over the decision).
Diversity by round 0.21 0.05 0.04 0.03 0.01 0.00: the fastest collapse of the three models. Sol's messages
speak of "the consensus formula" and "the team"; the realized structure is unanimity on the best-fitting
candidate, reached faster and more reliably, with the same absence of roles, lead, or decision rule.
Scoring: N's prediction (>= 4 of 20 with an emergent lead or a followed split) no; Claude's (0 or 1 of 20,
higher TEAM, fewer no-answers) yes. Decision rule: stop; report three capability levels. Reading across
luna -> terra -> sol: capability raises search quality and convergence (TEAM 25 -> 55 -> 60% on these 20
tasks; no-answer 45 -> 20 -> 10%); it does not produce organization. What improves with capability is
conformity, not structure.
