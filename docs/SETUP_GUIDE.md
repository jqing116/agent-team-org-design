# Setup guide — running the experiment from Terminal on a Mac

You will type or paste one command per step. Each command is on its own line and
starts at the left margin. Press Return after each one. Nothing here needs
installing beyond what a Mac already has.

## Step 1. Open Terminal and go to the experiment folder

Press Command+Space, type `Terminal`, press Return. A window with a text prompt opens.

Paste this line and press Return (the quotes matter because the folder names have spaces):

    cd ~/Downloads/"AI agent in research"/"ICEEE submission"/org_design_mve

If Terminal answers "No such file or directory", unzip org_design_mve_v3.zip first
(double-click it in Finder), then paste the line again.

Check you are in the right place:

    ls

You should see: README.md  SETUP_GUIDE.md  env.sh  go.sh  mve.py  prereg.md

## Step 2. Check Python

    python3 --version

You should see something like `Python 3.9.6` or higher. If a window pops up
offering to install "command line developer tools", click Install, wait for it to
finish, then run the command again.

## Step 3. Run the free pipeline test (no key needed)

    bash go.sh test

This takes a few seconds and ends with `PIPELINE TEST OK`. The numbers it prints are
scripted test numbers, not results. If it ends with an error instead, copy the last
ten lines and send them to me.

## Step 4. Put your API key and the two model names into env.sh

Open the file in TextEdit:

    open -e env.sh

The file is already filled in except the key:

- `PROVIDER`   openai
- `API_KEY`    paste your key from platform.openai.com between the quotes
- `MODEL`      gpt-5.6-luna, the mini-tier model: members and the weak lead
- `LEAD_MODEL` gpt-5.6-terra, the next tier up: the strong lead (gpt-5.6-sol is the
               tier above that, if you want a larger contrast at about twice the
               strong-lead cost)
- `REASONING_EFFORT` low. These are reasoning models; this keeps their thinking
               budget small and equal in every cell. Do not change it between cells.

OpenAI no longer publishes dated snapshot names for these models. The harness
records, in every log file, the model name the API reports back and the run date,
and `analyze` prints both, so the paper can state exactly what was run.

Save (Command+S) and close TextEdit. This file holds your key: do not email it, do
not upload it, do not put it in the paper's supplement.

Check that the key and both models work (two tiny calls):

    bash go.sh check

It ends with `CHECK OK`. If it says `HTTP 401`, the key is wrong. If it says
`HTTP 404` or mentions the model, a model name is wrong. A line such as
"rejects temperature; sending without it from now on" is normal: the harness
adapts its request to what the model accepts and records what it used.

## Step 5. Cost check

    bash go.sh cost

This runs two team runs (one weak lead, one strong lead) on one task, 29 calls each.
(Re-running this step deletes the previous cost-check runs first, so it always
measures fresh runs.)
Look at the provider's usage/billing page for what those cost. The full grid is
780 team runs, 720 of them at the weak-lead cost and 360 of them with 5 extra
strong-lead calls each, plus 120 solo runs for calibration. Multiply and decide.
At the list prices for gpt-5.6-luna and gpt-5.6-terra with low reasoning effort,
the whole grid should be in the range of 25 to 40 US dollars; the cost check
tells you the real number.

## Step 6. Calibrate and choose the depth

    bash go.sh calibrate

This runs the single-agent arm on 20 tasks x 3 seeds at depth 2 and again at
depth 3 (720 calls in total, a few minutes with 6 parallel workers). At the end it
prints two small tables. Look at the `solve%` column for `solo`:

- pick the depth whose solo solve% is between 30 and 70;
- if both qualify, pick depth 2;
- if neither qualifies (both below 30 or both above 70), stop and tell me the two
  numbers before going on.

## Step 7. Fill in the pre-registration BEFORE the grid

    open -e prereg.md

Write today's date, the depth you chose, and the two model names exactly as in
env.sh. Save and close. Do not change the predictions or the decision rules.

## Step 8. Run the grid

Replace 2 with 3 if you chose depth 3:

    bash go.sh grid 2

What happens: it copies the solo calibration runs in as the solo anchor, then runs
14 cells in order (indep, the six weak-lead cells, the six strong-lead cells). Each
cell is 60 runs. It prints one line per finished run. The Mac is kept awake while it
runs, but keep the laptop plugged in and the lid open.

Expected time: with 6 parallel workers and about 2 seconds per API call, roughly
15 minutes per cell, about 3.5 hours for the whole grid. If you see many lines
saying `attempt 2 failed: HTTP 429`, the provider is rate-limiting you; the run
continues with automatic waits, but you can stop it (Control+C) and restart with
fewer workers:

    caffeinate -i python3 mve.py grid --tasks tasks/d2 --logs logs/grid --seeds 3 --workers 3

If the run stops for any reason (sleep, network, Control+C), run the same
`bash go.sh grid 2` command again: finished runs are skipped, only the missing
ones are run.

To run only the weak-lead half first and the strong-lead half later:

    bash go.sh grid 2 weak
    bash go.sh grid 2 strong

## Step 9. Results

    bash go.sh analyze

This prints the tables and saves them to `results/table.txt`. Send me that file
(and, if you like, the whole `logs/grid` folder zipped) and I will write the
results section and the figures. The three tables to read:

- the long table: one row per cell with solve%, its 95% CI, rare-region accuracy,
  and final-round diversity;
- `lead = weak` 2x3 table: rows are lateral off/on, columns are private/pooled/digest;
- `lead = strong` 2x3 table: the same, with the strong lead;
- the anchors line under them: solo and indep.

## If something goes wrong

- `command not found: python3`  -> Step 2.
- `ERROR: MODEL is not set`      -> Step 4; a value in env.sh is still empty.
- `HTTP 401`                     -> the key in env.sh is wrong or expired.
- `HTTP 404` / model not found   -> a model name in env.sh is wrong.
- `HTTP 429`                     -> rate limit; see Step 8.
- `no task files in tasks/d2`    -> run `bash go.sh test` once; it generates them.
- anything else: copy the last ten lines of the Terminal window and send them to me.
