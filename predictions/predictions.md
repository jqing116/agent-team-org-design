> Note (added for this archive): these predictions were written before each set of runs. They were not filed with a public registry.

# Pre-registration — Experiment 1 MVE, version 3 (fill in BEFORE grid runs)
Date: 2026-09-13   Depth chosen: 2 (solo solve rate 38.3%, CI 26.7-51.7, n=60; depth 3: 0.0%)
Member model: gpt-5.6-luna   Strong-lead model: gpt-5.6-terra
Reasoning effort: low (every call, every cell). Temperature: omitted (gpt-5.6-luna rejects it; recorded as null in every log).
Weak lead = member model. The API-reported model names and run dates are taken from
the logs after the runs and copied here: API reported gpt-5.6-luna and gpt-5.6-terra (no dated snapshot); runs 2026-09-13 to 2026-09-14; reasoning_effort low; temperature omitted; max_completion_tokens 4000.
Harness: mve.py version 3 (2026-09-13).
Tasks: 20 per depth, generator seed 1, 6 of 20 with a rare-region training hint
(indices 0,3,6,10,13,16 at every depth). 3 seeds per task; 6 rounds; 4 members.

Harness rule: a candidate that hard-codes 3 or more known inputs as literals is a
lookup table; it is rejected in the member's feedback and shown to the lead with
training accuracy 0. Solve rate and held-out accuracy are computed as before.

Design: provision (private / pooled / digest) x lateral (off / on) x lead (weak / strong),
plus anchors solo and indep. Outcome: solve rate (best member exact on held-out),
rare-region accuracy, final-round diversity.

Predictions, weak lead (the lead knows nothing the members do not):
  P1  provision: private > pooled > digest on solve rate and on final diversity.
  P2  lateral: each _lat cell below its no-lat twin on solve rate and diversity.
  P3  anchors: private >= indep > solo; indep above pooled and digest.
  P4  mechanism: digest converges toward the lead's aggregate view (conformity);
      pooled converges by lock-in on the member the lead's messages spotlight
      (best-member imitation); private and indep keep the highest diversity.

Predictions, strong lead (the lead can form hypotheses the members cannot):
  P5  every lead cell improves relative to its weak-lead twin.
  P6  the improvement is largest for digest and smallest for private, because the
      digest carries the lead's hypothesis and the private direction is forbidden to.
      Consequence: the provision ordering of P1 weakens or reverses under a strong lead.
  P7  diversity ordering (P1, P2) is unchanged by lead strength: a strong lead changes
      what members converge to, not whether they converge.

Decision rules set in advance:
  - depth chosen where solo solve-rate is 30–70%; if no depth qualifies, escalate
    depth once; if cells tie at the qualifying depth, report the null as
    "structure does not differentiate at this depth."
  - run order: indep, weak-lead cells, strong-lead cells. If budget runs out, the
    weak-lead 2x3 with anchors is the paper's main table and the strong-lead cells
    completed by then are reported as partial.
  - manipulation check: the stored lead messages in private and pooled cells are
    read for solution content (a stated rule or a quoted candidate); runs whose
    lead leaked solution content are reported separately, not dropped.
  - the strong-lead model is from the same provider as the member model and is
    named here before any strong-lead run.
Analysis: solve% with bootstrap 95% CIs over runs; rare-region accuracy (max and
mean over members); mean member accuracy; per-round diversity curves; the
lead-strength contrast is the difference between twin cells.
No other outcomes will be promoted to headline.

## Added after the grid (2026-09-14), before the cell was run
Cell indep_lat: 4 members, charters at round 0, peers' candidates visible each round, no
lead. It completes the top-level 2x2 (lead no/yes x lateral off/on). This cell was NOT
in the original pre-registration; it is reported as a post-hoc addition. Prediction
stated before running: indep_lat solve rate at the level of the lateral-on lead cells
(about 40%), and final diversity below 0.10; that is, peer visibility alone does the
damage and the lead's presence neither adds to nor moderates it.

## Added 2026-09-14, before running: strong-members check (post-hoc, not pre-registered)
Question: is the peer-visibility effect an artifact of weak members? Members on
gpt-5.6-terra instead of gpt-5.6-luna; everything else unchanged (same tasks, 6 rounds,
4 members, reasoning effort low). Difficulty re-matched first: solo calibrated at depth 2
and 3, the depth with solo solve rate 30-70% used (depth 2 if both). Cells: indep and
indep_lat only (no lead), 60 runs each, logs in logs/sm_grid.
Prediction stated before running: indep_lat below indep by at least 10 points, and
indep_lat final diversity below 0.10. If the gap closes to within noise, the effect is
reported as capability-dependent.

## Added 2026-09-15, before running: peer-message cells (post-hoc, not pre-registered)
Terminology: the lateral switch as run is peer OBSERVATION (members see each other's current
candidates; nothing is exchanged). Peer EXCHANGE is a separate channel, added now.
Cells (weak members gpt-5.6-luna, depth 2, no lead, 60 runs each):
  indep_msg      each member writes one line (<= 30 words) to its teammates each round; teammates
                 read it next round; candidates NOT visible. Rule: the message may not state the
                 formula; only what was tried, what failed, or a proposal to split the search.
                 Every message is logged; the share stating a formula is reported.
  indep_msg_lat  messages AND candidates visible.
Predictions stated before running:
  M1  indep_msg keeps diversity: final diversity above 0.10 (indep_lat: 0.03), and solve rate
      above indep_lat (36.7%) — exchange without a solution to copy converges less.
  M2  indep_msg does not beat indep (61.7%): without an incentive to differ, messages do not
      produce division of labor; fewer than 20% of messages propose a split or assign
      directions, and members do not follow the proposals that occur.
  M3  indep_msg_lat is at the level of indep_lat (about 37-43%): when candidates are visible,
      observation dominates and the messages change little.

## Version 4 (2026-09-15), written before any version-4 run
Reason: version 3 gave members no objective beyond their own candidate and scored the team by an
oracle (the best member on held-out data). Both are wrong for the design: the goal statement is
the members' whole incentive system, and a team has one answer that its own organization must
produce. Version 4 corrects both; nothing else changes (same tasks, seeds, rounds, models,
guards). Version-3 numbers are kept as the individual-objective condition.
Changes: (1) every member is told it is one of four members of a team scored only on the one
answer the team submits, and how that answer comes about in its cell; (2) the lead is told it
submits the team's final answer and does so after round 6, by whatever means it chooses; (3)
private/pooled lead lines carry grounded feedback (fit to all values known to the team, a failing
known value, which may have been revealed by another member) plus a direction, never a rule,
never a comparison; private = seen by one, pooled = the same lines seen by all; (4) lateral on =
members see peers' candidates and exchange one line per round; (5) new no-lead cells: indep_obs
(see only; screen submits), indep_msg (talk only, formula forbidden; members must reach one
answer), indep_lat (see and talk; members must reach one answer); (6) no procedure is given to
the talk cells: the team has submitted iff all four members state the same function; (7) indep
and indep_obs: the harness submits the candidate with the best fit to all known values.
Outcomes: TEAM solve rate (submitted answer exact on held-out), best-member solve rate
(potential), gap; no-answer rate (talk cells); emergent-lead rate (all four name the same
member); lead's answer equal to a member's or not; diversity.
Predictions:
  V1 private above indep on TEAM solve rate (the hub relays bricks and submits).
  V2 digest below private on TEAM solve rate and on diversity (the hub broadcasts the frame).
  V3 pooled between private and digest on diversity; on solve rate not distinguishable from private.
  V4 every lateral-on cell below its lateral-off twin on TEAM solve rate and diversity.
  V5 anchors ordered indep >= indep_msg > indep_lat >= indep_obs on TEAM solve rate; indep_obs at
     the version-3 indep_lat level (about 37%).
  V6 talk cells: an emergent lead (all four name the same member) in at least 30% of runs;
     no-answer rate below 25%.
  V7 weak lead's submitted answer equals a member's candidate in most runs; the strong lead
     constructs its own answer more often and has a higher gap (team minus best member).
  V8 strong lead above weak lead on TEAM solve rate (unlike version 3, the lead now submits).
Decision rule: the version-4 table is the paper's main table; version 3 is reported as the
individual-objective condition for the objective x channel comparison.

## Added 2026-09-15, before running: full-memory talk cells (post-hoc)
Reason: in the version-4 talk cells a member saw only its teammates' messages from the previous
round; earlier messages were gone. That was a harness choice, not a design decision. A division of
labor is an agreement and must persist to be followed. Two cells are rerun with the whole message
transcript (all rounds, all teammates) visible to every member each round and at the decision step;
nothing else changes: indep_msg_mem (talk only, formula forbidden) and indep_lat_mem (see + talk).
Predictions stated before running:
  M1  no-answer rate falls: indep_msg_mem below 60% (v4: 60%), indep_lat_mem below 33% (v4: 33%).
  M2  deference appears: all four members name the same member at the decision step in at least
      10% of runs in at least one of the two cells (v4: 0 of 120).
  M3  TEAM solve rate rises in both cells relative to v4 (28.3 and 33.3), but stays below indep (55.0).
  If M1 and M2 both fail, persistent memory is not the missing ingredient and the null in v4 stands
  with one less alternative explanation.

## Added 2026-09-15, before running: strong members in the self-organizing cells (post-hoc)
Reason: every cell in which members could talk (indep_msg, indep_lat, and both _mem cells) was run
with gpt-5.6-luna members. The only strong-member runs (gpt-5.6-terra, logs/sm_grid) were version 3
observation cells with no message channel and an individual objective. So "self-organization needs a
stronger model" (N's standing hypothesis) has never been tested. Two cells are rerun with
gpt-5.6-terra members, everything else identical to the _mem cells: indep_lat_mem (see + talk +
full memory) and indep_msg_mem (talk + full memory).
Predictions stated before running (two competing views, recorded as such):
  N's hypothesis  S1  an emergent lead (all four name the same member) in at least 20% of runs
                      in at least one cell, or a followed division of labor (a split proposed and
                      then acted on by the others) in at least 10% of runs.
  Claude's view   S1' emergent lead in at most 5 of 60 in both cells; split proposals remain
                      under 5% of messages. Stronger members state their rule more precisely;
                      they do not organize.
  Shared          S2  no-answer rate falls below the luna level (lat_mem 36.7%, msg_mem 46.7%).
                  S3  TEAM solve rate of terra indep_lat_mem stays below terra indep
                      (version-3 oracle 65.0%; the best-member ceiling for terra).
Decision rule: if S1 holds, run the same two cells on gpt-5.6-sol. If S1' holds, the claim is closed
at two capability levels and the paper reports the null at both.

## Added 2026-09-15, before running: minimal sol check (post-hoc)
S1' held for terra (0 emergent leads, 0 division-of-labour proposals). N's hypothesis is that only the top
tier (gpt-5.6-sol) organizes. Minimal check first: indep_lat_mem with sol members, 20 tasks x 1 seed = 20
runs, everything else identical. Prediction (N): at least 4 of 20 runs with an emergent lead or a followed
split. Prediction (Claude): 0 or 1 of 20; higher TEAM and fewer no-answers than terra. Decision rule: if
N's prediction holds, run the full 60 in both cells; otherwise stop and report three capability levels.
