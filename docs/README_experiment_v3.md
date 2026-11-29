# Organization Design MVE — hidden-rule induction (version 3, 2026-09-13)
Experiment 1 (information-flow design) for the IEEE ICA 2026 extended abstract.

## Design
Three factors, fully crossed, plus two anchors without a lead.
  provision   private   lead writes each member a private direction; never solution content
              pooled    lead writes each member; ALL messages visible to all, attributed
              digest    lead broadcasts one aggregate synthesis, no attribution
  lateral     off       members see only what the lead sends
              on        members also see each other's current candidates each round
  lead        weak      lead runs on the SAME model as the members (MODEL)
              strong    lead runs on a better model (LEAD_MODEL); members unchanged
  anchors     solo      1 member, no lead
              indep     4 members, charters at round 0, no lead messages
That is 3 x 2 x 2 = 12 lead cells + 2 anchors = 14 cells. Arm names: private, pooled,
digest, private_lat, pooled_lat, digest_lat; lead strength is the --lead flag.

The lead receives the same input in every lead cell (all four candidates with their
training accuracy) and reasons over it once per round; the cells differ only in what
it is allowed to send and in which model it runs on. Round 0 is identical in indep
and all lead cells (own charter only). Every lead message is stored in the run log
(fields "lead_private", "lead_broadcast" per round) for the manipulation check.

## Folder layout
  SETUP_GUIDE.md step-by-step Terminal instructions (start here)
  go.sh         one command per step (test, check, cost, calibrate, grid, analyze)
  env.sh        your key and the two model names (private; never share)
  mve.py        the whole experiment (generator, harness, analysis)
  prereg.md     predictions — fill date/models BEFORE running the grid
  tasks/        generated task files
  logs/         one JSON per run: results, per-round diversity, all codes, all lead messages
  results/      analysis output you paste into the paper

## Setup (your machine, Python 3.9+, no packages needed)
  export PROVIDER=openai            # or anthropic
  export API_KEY=sk-...             # your key; never share, never commit
  export MODEL=gpt-5.6-luna         # members AND weak lead (mini tier)
  export LEAD_MODEL=gpt-5.6-terra   # strong lead (or gpt-5.6-sol for a larger contrast)
  export REASONING_EFFORT=low       # same in every cell; reasoning tokens are billed as output
Every log records "model" (members), "lead_model" (the lead in that run), the model
names the API reported back ("api_model_names"), the request settings actually used
("request": reasoning effort, temperature, output budget) and the run date. The
weak-lead cells ignore LEAD_MODEL. If a model rejects `temperature`, a reasoning
effort value, or `max_completion_tokens`, the harness drops or switches that field
once for the whole run, prints a line saying so, and records it.

## Steps
0. Pipeline test, free (no API):
   python3 mve.py gen --n 20 --depth 2 --out tasks/d2
   python3 mve.py calibrate --tasks tasks/d2 --logs logs/mock --mock
   python3 mve.py grid --tasks tasks/d2 --logs logs/mock --mock --seeds 1
   python3 mve.py analyze --logs logs/mock        # numbers are scripted; never report them
   rm -r logs/mock
1. Generate two depths (the same 6 of 20 task indices carry a rare-region training
   hint at every depth, so depth is not confounded with hint rate):
   python3 mve.py gen --n 20 --depth 3 --out tasks/d3
2. Cost check: one task, one weak-lead cell and one strong-lead cell, then look at
   the provider dashboard:
   mkdir -p tasks/one && cp tasks/d2/task_d2_000.json tasks/one/
   python3 mve.py run --tasks tasks/one --logs logs/cost --arm digest --lead weak --seeds 1
   python3 mve.py run --tasks tasks/one --logs logs/cost --arm digest --lead strong --seeds 1
3. Calibrate (target: solo solve-rate 30–70%):
   python3 mve.py calibrate --tasks tasks/d2 --logs logs/cal_d2
   python3 mve.py calibrate --tasks tasks/d3 --logs logs/cal_d3
   python3 mve.py analyze --logs logs/cal_d2
   python3 mve.py analyze --logs logs/cal_d3
   Fill "Depth chosen" and the two model names in prereg.md now.
4. Full grid at the chosen depth (dX). Order: indep, the 6 weak-lead cells, the 6
   strong-lead cells. A stopped run restarts with the same command; finished runs
   are skipped.
   python3 mve.py grid --tasks tasks/dX --logs logs/grid --seeds 3
   cp logs/cal_dX/*.json logs/grid/        # the solo calibration runs are the solo anchor
   To run one lead strength only:  add --lead weak   or   --lead strong
   To run one cell only:           python3 mve.py run --arm pooled_lat --lead strong ...
5. Analyze:
   python3 mve.py analyze --logs logs/grid | tee results/table.txt

## Cost and time
One team run = 6 rounds x 4 member calls + 5 lead calls = 29 calls (indep: 24), about
900 tokens each. Full grid at 20 tasks x 3 seeds: 13 team cells x 60 runs = 780 runs,
plus 60 solo runs per depth for calibration; 23,040 calls in total, of which 1,800 go
to the strong-lead model (6 cells x 60 runs x 5) — verified by counting calls in a
dry run. --workers N (default 6) runs N task-seed pairs of a cell at once; at 2 s per
call a cell takes about 15 minutes and the grid about 3.5 hours. Step 2 gives the
real per-run cost before you commit.

## What a member sees each round
The 8 training examples; every true value revealed so far by counterexample
(one new point per failed candidate); its own previous candidate and why it
failed; then the cell-specific text (charter, lead message, or peers' candidates).

## Lookup-table guard
In the first real runs the members memorised the training examples as lookup
tables ({57: -1, 199: 1, ...}), which score 100% on training data and tell the
lead nothing. The instructions now forbid hard-coding, and a candidate whose code
contains 3 or more known inputs as literals is flagged as a lookup table: the
member is told it was rejected and to write a general formula, and the lead sees
it with training accuracy 0 and the tag REJECTED(lookup table). Held-out scoring
is unchanged (a lookup table scores near 0 there anyway). The flag is logged per
member per round; analyze reports the share of final candidates flagged (lookup%).

## Outcome columns in the analysis
  solve%      share of runs where the best member is exact on all 30 held-out points
  95% CI      bootstrap over runs
  rare-max    best member's accuracy on the 10 held-out points above the threshold
  rare-mean   mean member accuracy on those 10 points
  mean-acc    mean member accuracy on all 30 held-out points (floor 0.67 = decoy)
  final-div   pairwise behavioural disagreement between members at the last round
  lookup%     share of final candidates flagged as lookup tables (should be near 0)
analyze prints the long table, one 2x3 table (lateral x provision) per lead strength,
the anchors, and the mean diversity curve by round for each cell.

## Version history
  v3  lead strength as an explicit factor (--lead weak|strong); grid command; 2x3 tables;
      --workers parallelism; go.sh, env.sh and SETUP_GUIDE.md; reasoning-model request
      shape (max_completion_tokens, reasoning_effort, adaptive on 400); API-reported
      model names and run dates in every log; lookup-table guard.
  v2  fixed the v1 crash on every lead arm (call_llm had no model parameter); members
      keep all counterexamples and see their previous candidate; indep arm; hint
      indices fixed across depths; rare-region accuracy; readable API errors.
  v1  original kit.
