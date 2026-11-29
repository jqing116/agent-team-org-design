#!/bin/bash
# One command per step. Run from the folder that contains mve.py:
#   bash go.sh test                 free pipeline test (no API key needed)
#   bash go.sh check                confirm key and both models work (2 short calls)
#   bash go.sh cost                 one task, one weak cell + one strong cell -> read dashboard
#   bash go.sh calibrate            solo runs at depth 2 and depth 3 -> pick a depth
#   bash go.sh grid 2               full grid at depth 2 (or 3); safe to re-run after a stop
#   bash go.sh grid 2 weak          weak-lead cells only (add strong later with: grid 2 strong)
#   bash go.sh analyze              results table -> results/table.txt
#   bash go.sh strongmembers        members on gpt-5.6-terra: calibrate, pick depth, run indep + indep_lat
#   bash go.sh messages             peer-message cells indep_msg + indep_msg_lat (weak members, depth 2)
#   bash go.sh grid4 [weak|strong]  VERSION 4 (team objective, organization submits): all 16 cells -> logs/grid4
#   bash go.sh memory               full-memory talk cells indep_msg_mem + indep_lat_mem (120 runs)
#   bash go.sh strongmem cost      STRONG MEMBERS (gpt-5.6-terra) in the self-organizing cells: ONE run first -> read dashboard
#   bash go.sh strongmem           then both cells, 60 runs each (indep_lat_mem, indep_msg_mem) -> results/table_strongmem.txt
#   bash go.sh strongmem cost gpt-5.6-sol   same with another member model (3rd word), for cost and for the full run
#   bash go.sh strongmem_min gpt-5.6-sol   MINIMAL: one cell (indep_lat_mem), 20 tasks x 1 seed = 20 runs; a later full run reuses them
#   bash go.sh analyze4             version-4 table (adds solo from the version-3 run) -> results/table_v4.txt
set -e
cd "$(dirname "$0")"
step="$1"; depth="$2"; lead="$3"

need_env () {
  if [ -f env.sh ]; then source env.sh; fi
  if [ -z "$API_KEY" ] && [ -z "$API_KEYS" ]; then echo "ERROR: API_KEY (or API_KEYS) is not set. Edit env.sh."; exit 1; fi
  [ -z "$API_KEY" ] && export API_KEY="${API_KEYS%%,*}"     # version-3 steps use one key
  for v in PROVIDER MODEL LEAD_MODEL; do
    if [ -z "${!v}" ]; then echo "ERROR: $v is not set. Edit env.sh (see SETUP_GUIDE.md)."; exit 1; fi
  done
}
gen_tasks () {
  [ -d tasks/d2 ] || python3 mve.py gen --n 20 --depth 2 --out tasks/d2
  [ -d tasks/d3 ] || python3 mve.py gen --n 20 --depth 3 --out tasks/d3
}

case "$step" in
  test)
    gen_tasks
    rm -rf logs/mock
    python3 mve.py calibrate --tasks tasks/d2 --logs logs/mock --mock --seeds 1
    python3 mve.py grid --tasks tasks/d2 --logs logs/mock --mock --seeds 1
    python3 mve.py analyze --logs logs/mock
    rm -rf logs/mock
    echo; echo "PIPELINE TEST OK (the numbers above are scripted, not results)." ;;
  check)
    need_env
    python3 - <<'EOF'
import os, mve
print("provider:", os.environ["PROVIDER"])
print("members / weak lead:", os.environ["MODEL"])
print("strong lead:       ", os.environ["LEAD_MODEL"])
r = mve.call_llm("Reply with the single word OK.", "Say OK.", model=os.environ["MODEL"])
print("member model answered:", r.strip()[:40])
r = mve.call_llm("Reply with the single word OK.", "Say OK.", model=os.environ["LEAD_MODEL"])
print("strong lead answered: ", r.strip()[:40])
print("CHECK OK")
EOF
    ;;
  cost)
    need_env; gen_tasks
    rm -rf logs/cost
    mkdir -p tasks/one && cp tasks/d2/task_d2_000.json tasks/one/
    python3 mve.py run --tasks tasks/one --logs logs/cost --arm digest --lead weak --seeds 1
    python3 mve.py run --tasks tasks/one --logs logs/cost --arm digest --lead strong --seeds 1
    echo; echo "Two team runs done (29 calls each). Now read the cost on the provider dashboard."
    echo "Full grid = 780 team runs (720 weak-lead-priced, 60 solo per depth extra)." ;;
  calibrate)
    need_env; gen_tasks
    python3 mve.py calibrate --tasks tasks/d2 --logs logs/cal_d2
    python3 mve.py calibrate --tasks tasks/d3 --logs logs/cal_d3
    echo; echo "=== depth 2 ==="; python3 mve.py analyze --logs logs/cal_d2 | sed -n '3,5p'
    echo; echo "=== depth 3 ==="; python3 mve.py analyze --logs logs/cal_d3 | sed -n '3,5p'
    echo; echo "Pick the depth whose solo solve% is between 30 and 70. Write it into prereg.md." ;;
  grid)
    need_env
    [ -n "$depth" ] || { echo "usage: bash go.sh grid <2|3> [weak|strong]"; exit 1; }
    [ -d "logs/cal_d$depth" ] || { echo "run 'bash go.sh calibrate' first"; exit 1; }
    mkdir -p logs/grid results
    cp -n logs/cal_d$depth/*.json logs/grid/ 2>/dev/null || true
    if [ -n "$lead" ]; then
      caffeinate -i python3 mve.py grid --tasks tasks/d$depth --logs logs/grid --seeds 3 --lead $lead
    else
      caffeinate -i python3 mve.py grid --tasks tasks/d$depth --logs logs/grid --seeds 3
    fi
    echo; echo "GRID DONE. Now: bash go.sh analyze" ;;
  analyze)
    mkdir -p results
    python3 mve.py analyze --logs logs/grid | tee results/table.txt
    echo; echo "Saved to results/table.txt" ;;
  messages)
    need_env; gen_tasks
    [ -n "$depth" ] || depth=2
    mkdir -p logs/grid results
    caffeinate -i python3 mve.py run --tasks tasks/d$depth --logs logs/grid --arm indep_msg --seeds 3
    caffeinate -i python3 mve.py run --tasks tasks/d$depth --logs logs/grid --arm indep_msg_lat --seeds 3
    python3 mve.py analyze --logs logs/grid | tee results/table.txt
    echo; echo "MESSAGE CELLS DONE. Saved to results/table.txt" ;;
  grid4)
    need_env; gen_tasks
    mkdir -p logs/grid4 results
    if [ -n "$depth" ]; then
      caffeinate -i python3 mve4.py grid --tasks tasks/d2 --logs logs/grid4 --seeds 3 --lead $depth
    else
      caffeinate -i python3 mve4.py grid --tasks tasks/d2 --logs logs/grid4 --seeds 3
    fi
    echo; echo "GRID 4 DONE. Now: bash go.sh analyze4" ;;
  memory)
    need_env
    mkdir -p logs/grid4 results
    caffeinate -i python3 mve4.py run --tasks tasks/d2 --logs logs/grid4 --arm indep_msg_mem --seeds 3 --workers 48
    caffeinate -i python3 mve4.py run --tasks tasks/d2 --logs logs/grid4 --arm indep_lat_mem --seeds 3 --workers 48
    python3 mve4.py analyze --logs logs/grid4 --solo logs/grid | tee results/table_v4.txt
    echo; echo "MEMORY CELLS DONE. Saved to results/table_v4.txt" ;;
  analyze4)
    mkdir -p results
    python3 mve4.py analyze --logs logs/grid4 --solo logs/grid | tee results/table_v4.txt
    echo; echo "Saved to results/table_v4.txt" ;;
  strongmembers)
    need_env; gen_tasks
    export MODEL="gpt-5.6-terra"
    echo "=== members on $MODEL, no lead cells; logs in logs/sm_* ==="
    caffeinate -i python3 mve.py calibrate --tasks tasks/d2 --logs logs/sm_cal_d2
    caffeinate -i python3 mve.py calibrate --tasks tasks/d3 --logs logs/sm_cal_d3
    depth=$(python3 -c '
import json, glob, sys
def rate(d):
    fs = glob.glob("logs/sm_cal_d%d/*.json" % d)
    return 100 * sum(json.load(open(f))["solved_best"] for f in fs) / max(1, len(fs))
r2, r3 = rate(2), rate(3)
print("solo solve rate with strong members: depth 2 = %.1f%%   depth 3 = %.1f%%" % (r2, r3), file=sys.stderr)
if 30 <= r2 <= 70: print(2)
elif 30 <= r3 <= 70: print(3)
else: print("")
')
    if [ -z "$depth" ]; then
      echo "Neither depth has a solo solve rate between 30 and 70. Stop here and send the two numbers to Claude."; exit 1
    fi
    echo "=== depth chosen for strong members: $depth ==="
    mkdir -p logs/sm_grid results
    cp -n logs/sm_cal_d$depth/*.json logs/sm_grid/ 2>/dev/null || true
    caffeinate -i python3 mve.py run --tasks tasks/d$depth --logs logs/sm_grid --arm indep --seeds 3
    caffeinate -i python3 mve.py run --tasks tasks/d$depth --logs logs/sm_grid --arm indep_lat --seeds 3
    { echo "strong members: $MODEL, depth $depth"; python3 mve.py analyze --logs logs/sm_grid; } | tee results/table_strongmembers.txt
    echo; echo "STRONG-MEMBERS RUN DONE. Saved to results/table_strongmembers.txt" ;;
  strongmem)
    need_env; gen_tasks
    export MODEL="${lead:-gpt-5.6-terra}"          # 3rd word overrides the member model
    mkdir -p results
    if [ "$depth" = "cost" ]; then
      rm -rf logs/sm4_cost
      mkdir -p tasks/one && cp tasks/d2/task_d2_000.json tasks/one/
      python3 mve4.py run --tasks tasks/one --logs logs/sm4_cost --arm indep_lat_mem --seeds 1
      echo; echo "ONE run of indep_lat_mem with members on $MODEL done (28 calls). Read the cost on the dashboard and multiply by 120."
    else
      echo "=== members on $MODEL, no lead, team objective, full memory; logs in logs/sm4_$MODEL ==="
      caffeinate -i python3 mve4.py run --tasks tasks/d2 --logs "logs/sm4_$MODEL" --arm indep_lat_mem --seeds 3
      caffeinate -i python3 mve4.py run --tasks tasks/d2 --logs "logs/sm4_$MODEL" --arm indep_msg_mem --seeds 3
      { echo "strong members: $MODEL, depth 2, team objective, full memory"; python3 mve4.py analyze --logs "logs/sm4_$MODEL"; } | tee "results/table_strongmem_$MODEL.txt"
      echo; echo "STRONG-MEMBER SELF-ORGANIZING CELLS DONE. Saved to results/table_strongmem_$MODEL.txt"
    fi ;;
  strongmem_min)
    need_env; gen_tasks
    export MODEL="${depth:-gpt-5.6-sol}"           # 2nd word = member model
    mkdir -p results
    echo "=== MINIMAL: members on $MODEL, indep_lat_mem, 20 runs (seed 0 only); logs in logs/sm4_$MODEL ==="
    caffeinate -i python3 mve4.py run --tasks tasks/d2 --logs "logs/sm4_$MODEL" --arm indep_lat_mem --seeds 1
    { echo "strong members MINIMAL: $MODEL, depth 2, indep_lat_mem, 20 runs"; python3 mve4.py analyze --logs "logs/sm4_$MODEL"; } | tee "results/table_strongmem_min_$MODEL.txt"
    echo; echo "MINIMAL RUN DONE. Saved to results/table_strongmem_min_$MODEL.txt" ;;
  *)
    sed -n '2,9p' "$0" ;;
esac
