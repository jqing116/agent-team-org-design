# Information Flow and Self-Organization in LLM-Agent Teams

Code, prompts, predictions, task files and full run logs for:

> N. Truong and P. Poonyalikhit, "Information Flow and Self-Organization in LLM-Agent Teams: An Experiment on Exploratory Search," *IEEE International Conference on Agentic AI (ICA 2026)*, Kumamoto, Japan, December 2026 (poster paper, to appear).

Sasin School of Management, Chulalongkorn University, Bangkok, Thailand. Contact: nghi.truong@sasin.edu

This repository is an archive of the experiment as run. It is not maintained, and questions are best sent by email.

## The experiment in brief

- **Task.** Four AI agents search for a hidden rule that turns an input number into an output number. The starting examples fit one simple formula, but the hidden rule changes at a breakpoint.
- **Trial rounds.** In each of 6 rounds every agent submits a formula. The system checks it on a fixed list of inputs and returns the first input where it is wrong, with the true output.
- **Final answer.** The team submits one final formula. It is correct if it is right on 30 unseen inputs, 10 of them above the breakpoint.
- **Q1, information flow.** A lead agent gives feedback (private, pooled or digest) and submits the answer; we vary whether agents can see each other's formulas (peer observation).
- **Q2, self-organization.** No lead; agents can message each other and must all state one formula. We look for structure: a division of the search, deferral to a named agent, or a leader all four name.
- **Models.** Members GPT-5.6-luna unless stated; stronger lead or members GPT-5.6-terra; strongest members GPT-5.6-sol. Reasoning effort low.

## Folder layout

| Path | Content |
|---|---|
| `mve4.py` | Harness for version 4 (team objective: the team is scored on one submitted answer). All prompts are in this file. |
| `mve.py` | Harness for version 3 (individual objective: each agent is told only to infer the rule). |
| `go.sh` | One command per step (test, calibrate, grid, analyze). |
| `env.example.sh` | Template for your own API settings. Copy to `env.sh`; `env.sh` is never committed. |
| `tasks/` | The 20 task files used (`d2`), plus a harder set (`d3`) used only for calibration. |
| `predictions/` | Predictions written before each set of runs. |
| `results/` | Analysis output, the summary of results, and `paper_data.json` (numbers behind the figure). |
| `logs/` | One JSON file per run: every formula, message, lead message, diversity by round, and the scored answer. |
| `docs/` | Original setup guide and design notes. |

## Which logs make up the 2,420 runs

| Folder | Runs | Objective | Members | Conditions |
|---|---|---|---|---|
| `logs/grid4` | 1,080 | team | luna | 18 conditions × 60 runs |
| `logs/grid` | 1,020 | individual | luna | 17 conditions × 60 runs |
| `logs/sm_grid` | 180 | individual | terra | `solo`, `indep`, `indep_lat` |
| `logs/sm4_gpt-5.6-terra` | 120 | team | terra | `indep_msg_mem`, `indep_lat_mem` |
| `logs/sm4_gpt-5.6-sol` | 20 | team | sol | `indep_lat_mem` (20 tasks × 1 seed) |

Not part of the 2,420: `logs/cal_*` and `logs/sm_cal_*` (single-agent runs used to choose the task difficulty) and `logs/cost` (two cost checks).

Each condition has 20 tasks × 3 seeds. File names read `<condition>_<lead>_<task>_s<seed>.json`.

## Condition names

| Name in files | Meaning in the paper |
|---|---|
| `solo` | a single agent alone |
| `indep` | four agents, no lead, no channel; the formula that fits the most known values is submitted |
| `_obs` | peer observation: agents see each other's formulas |
| `_msg` | agents send one short message per round (told not to write formulas in it) |
| `_lat` | peer observation and messages |
| `_mem` | agents see all earlier messages, not only the last round |
| `indep_msg*`, `indep_lat*` | Q2: no lead; all four agents must state one formula |
| `private`, `pooled`, `digest` | Q1: type of lead feedback (peer observation off) |
| `private_lat`, `pooled_lat`, `digest_lat` | the same with peer observation on |
| `weak`, `strong` | lead model: same as members (luna) or stronger (terra) |

## Reproduce the analysis

Python 3.9 or later, no extra packages.

    python3 mve4.py analyze --logs logs/grid4 --solo logs/grid

To run new experiments, copy `env.example.sh` to `env.sh`, add your own API key, and follow `docs/SETUP_GUIDE.md`. `bash go.sh test` runs the whole pipeline with mock agents at no cost.

## Notes and corrections

- In 6 of the 20 tasks (indices 0, 3, 6, 10, 13, 16), one starting example lies above the breakpoint, so the simple formula does not fit all starting examples. This was planned and is recorded in `predictions/predictions.md`; the paper does not mention it. No reported number changes.
- The agents' instructions say that the rule may differ above some threshold.
- The predictions were written before the runs but not filed with a public registry.
- The 6,137 messages reported in the paper are those in the Q2 runs with full memory.

## License

Code: MIT (see `LICENSE`). Task files, logs, predictions and results: CC BY 4.0.

## Citation

    @inproceedings{truong2026infoflow,
      author    = {Truong, Nghi and Poonyalikhit, Poonnapa},
      title     = {Information Flow and Self-Organization in {LLM}-Agent Teams: An Experiment on Exploratory Search},
      booktitle = {IEEE International Conference on Agentic AI (ICA 2026)},
      year      = {2026},
      note      = {Poster paper, to appear}
    }
