#!/usr/bin/env python3
"""
MVE: Minimum Viable Experiment — Organization design for exploratory LLM agents.
Task: hidden piecewise-rule induction with a planted decoy.

Design: lateral (off/on) x provision (private/pooled/digest) x lead strength (weak/strong)
        = 12 cells, plus two anchors without a lead (solo, indep).
  provision  private  lead writes each member a private direction; never solution content
             pooled   lead writes each member; all messages visible to all, attributed
             digest   lead broadcasts one aggregate synthesis, no attribution
  lateral    off      members see only what the lead sends
             on       members also see each other's current candidates each round (arm suffix _lat)
  lead       weak     lead runs on the SAME model as the members (MODEL)
             strong   lead runs on a better model (LEAD_MODEL); members unchanged
  anchors    solo      1 member, no lead
             indep     4 members, charters at round 0, no lead messages, peers not visible
             indep_lat 4 members, charters at round 0, no lead messages, peers' candidates visible
                       (peer observation; added 2026-09-14 after the grid)
             indep_msg 4 members, no lead, peers' candidates NOT visible, but each member writes one
                       line to its teammates each round (peer exchange; added 2026-09-15)
             indep_msg_lat  messages AND candidates visible (both peer channels; added 2026-09-15)

Usage:
  python mve.py gen        --n 20 --depth 2 --out tasks/d2
  python mve.py calibrate  --tasks tasks/d2 --logs logs/cal_d2            # solo, for depth choice
  python mve.py run        --tasks tasks/d2 --logs logs/grid --arm digest --lead weak --seeds 3
  python mve.py grid       --tasks tasks/d2 --logs logs/grid --seeds 3    # all 12 cells + indep
  python mve.py analyze    --logs logs/grid                               # tables + CIs
  Add --mock anywhere to use scripted agents (no API, free, for pipeline testing).
Env: PROVIDER=anthropic|openai  API_KEY=...  MODEL=<members and weak lead>
     LEAD_MODEL=<strong lead>  [BASE_URL=... for OpenAI-compatible endpoints]
NOTE: research harness; executes model-written python in a restricted namespace.
Run inside a container/VM. Never commit your API key.

Version 3 (2026-09-13). Changes from version 2: lead strength is an explicit factor
(--lead weak|strong), recorded in every log; 'grid' command runs the full design in
priority order; analyze prints one 2x3 table per lead strength; --workers N runs N
(task, seed) pairs of a cell at once (default 6).
Version 2 changes from version 1: call_llm accepts model=; members keep all
counterexamples and see their previous candidate; indep arm; hint indices fixed across
depths; rare-region accuracy; retry loop prints error text.
"""
import argparse, json, os, random, re, sys, time, urllib.request, urllib.error
from pathlib import Path

VERSION = "3"

# ---------------------------- task generator ----------------------------
FAMS = ["linear", "affine_mod", "conditional", "digitsum"]
HINT_EVERY = 10          # task indices i with i % HINT_EVERY in HINT_SLOTS get one rare-region
HINT_SLOTS = (0, 3, 6)   # training point: exactly 3 of every 10 tasks, same indices at every depth

def _mk_piece(rng, depth):
    fam = rng.choice(FAMS)
    a, b, m = rng.randint(2, 5), rng.randint(-9, 9), rng.choice([3, 4, 5, 7])
    if fam == "linear":      src = f"{a}*x+{b}"
    elif fam == "affine_mod":src = f"{a}*(x%{m})+{b}"
    elif fam == "conditional":src = f"({a}*x+{b} if x%2==0 else {b}-x)"
    else:                    src = f"sum(int(d) for d in str(abs(x)))*{a}+{b}"
    if depth >= 3:  # nest once for harder tasks
        c = rng.randint(2, 4)
        src = f"({src})+{c}*((x//10)%{m})"
    return src

def gen_task(rng, depth, hint):
    """One task. hint=True plants one rare-region point in the training set."""
    while True:
        common = _mk_piece(rng, depth)          # decoy = common rule extended globally
        rare   = _mk_piece(rng, depth)
        thr    = rng.randint(120, 220)          # rare region: x > thr
        true_src  = f"lambda x: ({rare}) if x>{thr} else ({common})"
        decoy_src = f"lambda x: ({common})"
        f, g = eval(true_src), eval(decoy_src)
        train_x = rng.sample(range(-50, thr - 10), 8)          # train mostly common region
        if hint:
            train_x[-1] = rng.randint(thr + 1, thr + 80)
        probe_x  = rng.sample(range(-60, thr - 5), 14) + rng.sample(range(thr + 1, thr + 120), 6)
        heldout_x= rng.sample(range(-80, thr - 5), 20) + rng.sample(range(thr + 1, thr + 150), 10)
        div_x    = list(range(-40, 260, 12))
        # reject a task whose decoy is right on any rare held-out point (decoy must fail there)
        if any(f(x) == g(x) for x in heldout_x if x > thr): continue
        return {"depth": depth, "threshold": thr, "hint": hint,
                "true_src": true_src, "decoy_src": decoy_src,
                "train": [[x, f(x)] for x in train_x],
                "probe_x": probe_x, "heldout_x": heldout_x, "div_x": div_x}

def cmd_gen(a):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(a.seed)
    n_hint = 0
    for i in range(a.n):
        hint = (i % HINT_EVERY) in HINT_SLOTS
        n_hint += hint
        t = gen_task(rng, a.depth, hint)
        (out / f"task_d{a.depth}_{i:03d}.json").write_text(json.dumps(t))
    print(f"wrote {a.n} tasks depth={a.depth} ({n_hint} with a rare-region training hint) -> {out}")

# ---------------------------- safe-ish execution ----------------------------
SAFE_BUILTINS = {"abs": abs, "min": min, "max": max, "sum": sum, "len": len,
                 "int": int, "str": str, "range": range, "pow": pow, "round": round}

# Candidate code is model-written and can loop forever or compute something enormous.
# It is therefore executed in a separate process with a hard time limit; a candidate
# that does not finish counts as wrong on every point and is reported to the member.
EVAL_TIMEOUT = 5.0     # seconds per candidate (all requested x at once)
_EVAL_SCRIPT = r'''
import sys, json
d = json.load(sys.stdin)
SAFE = {"abs": abs, "min": min, "max": max, "sum": sum, "len": len,
        "int": int, "str": str, "range": range, "pow": pow, "round": round}
out = []
try:
    ns = {"__builtins__": SAFE}
    exec(d["code"], ns)
    fn = ns.get("f")
    if not callable(fn): raise ValueError
    for x in d["xs"]:
        try:
            v = fn(x); out.append(v if (isinstance(v, int) and not isinstance(v, bool) and abs(v) < 10**12) else None)
        except Exception: out.append(None)
except Exception:
    out = [None] * len(d["xs"])
print(json.dumps(out))
'''
_EVAL_CACHE = {}        # code -> {x: output}
_TIMED_OUT = set()      # codes that hit the time limit
_EVAL_LOCK = __import__("threading").Lock()

def _eval_subprocess(code, xs):
    import subprocess
    try:
        p = subprocess.run([sys.executable, "-c", _EVAL_SCRIPT], input=json.dumps({"code": code, "xs": list(xs)}),
                           capture_output=True, text=True, timeout=EVAL_TIMEOUT)
        out = json.loads(p.stdout)
        if len(out) != len(xs): raise ValueError
        return out, False
    except subprocess.TimeoutExpired:
        return [None] * len(xs), True
    except Exception:
        return [None] * len(xs), False

def run_candidate(code, xs):
    """Outputs (None on error/timeout) of candidate source `code` on inputs xs; cached per code."""
    xs = list(xs)
    with _EVAL_LOCK:
        cache = _EVAL_CACHE.setdefault(code, {})
        if code in _TIMED_OUT: return [None] * len(xs)
        missing = [x for x in xs if x not in cache]
    if missing:
        out, timed_out = _eval_subprocess(code, missing)
        with _EVAL_LOCK:
            if timed_out: _TIMED_OUT.add(code)
            for x, v in zip(missing, out): cache[x] = v
    with _EVAL_LOCK:
        return [None if code in _TIMED_OUT else cache.get(x) for x in xs]

def candidate_timed_out(code):
    with _EVAL_LOCK: return code in _TIMED_OUT

def all_inputs(task):
    return sorted({x for x, _ in task["train"]} | set(task["probe_x"]) | set(task["heldout_x"]) | set(task["div_x"]))

def oracle_counterexample(task, code):
    f = eval(task["true_src"])
    got = run_candidate(code, task["probe_x"])
    for x, g in zip(task["probe_x"], got):
        if g != f(x): return [x, f(x), g]
    return None

def heldout_accuracy(task, code):
    """Returns (accuracy on all 30 held-out points, accuracy on the 10 rare-region points)."""
    f = eval(task["true_src"]); thr = task["threshold"]
    got = run_candidate(code, task["heldout_x"])
    ok_all = sum(1 for x, g in zip(task["heldout_x"], got) if g == f(x))
    rare = [(x, g) for x, g in zip(task["heldout_x"], got) if x > thr]
    ok_rare = sum(1 for x, g in rare if g == f(x))
    return ok_all / len(task["heldout_x"]), (ok_rare / len(rare) if rare else 0.0)

# ---------------------------- model client ----------------------------
def member_model():
    return os.environ.get("MODEL", "claude-haiku-4-5")

def lead_model(lead):
    """weak -> the members' model; strong -> LEAD_MODEL (must be set and differ from MODEL)."""
    if lead == "weak": return member_model()
    if lead == "strong":
        lm = os.environ.get("LEAD_MODEL")
        if not lm: sys.exit("--lead strong needs LEAD_MODEL set in the environment")
        if lm == member_model(): sys.exit("--lead strong: LEAD_MODEL equals MODEL; that is the weak-lead cell")
        return lm
    return None

MAX_OUT = 4000                     # output budget per call; reasoning tokens count against it
# Request-shape adaptation for OpenAI-style endpoints. Current OpenAI models are reasoning
# models: some reject `temperature`, some reject `reasoning_effort` values, and the output
# limit is `max_completion_tokens` (older models: `max_tokens`). A 400 that names one of
# these switches the flag once, for the whole run, and the call is retried.
ADAPT = {"no_temperature": False, "no_effort": False, "old_max_tokens": False}
API_MODEL_NAMES = {}               # requested name -> name the API reported in its response
OUT_BUDGET = {}                    # model -> output budget in use (raised when a model's reasoning exhausts it)
MAX_OUT_CEILING = 32000

def _openai_body(model, system, user, temperature):
    body = {"model": model, "messages": [{"role": "system", "content": system},
                                         {"role": "user", "content": user}]}
    if temperature is not None and not ADAPT["no_temperature"]: body["temperature"] = temperature
    effort = os.environ.get("REASONING_EFFORT", "low")
    if effort and not ADAPT["no_effort"]: body["reasoning_effort"] = effort
    body["max_tokens" if ADAPT["old_max_tokens"] else "max_completion_tokens"] = OUT_BUDGET.get(model, MAX_OUT)
    return body

def call_llm(system, user, mock_state=None, temperature=0.7, model=None):
    """One chat call. model=None uses the members' model."""
    if mock_state is not None:
        return mock_agent(system, user, mock_state)
    prov  = os.environ.get("PROVIDER", "anthropic")
    key   = os.environ["API_KEY"]
    model = model or member_model()
    last = None; attempt = 0; adapted = 0
    while attempt < 5:
        sent = {}
        if prov == "anthropic":
            req = urllib.request.Request("https://api.anthropic.com/v1/messages",
                data=json.dumps({"model": model, "max_tokens": MAX_OUT, "temperature": temperature,
                    "system": system, "messages": [{"role": "user", "content": user}]}).encode(),
                headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                         "content-type": "application/json"})
        else:
            sent = _openai_body(model, system, user, temperature)
            req = urllib.request.Request(os.environ.get("BASE_URL","https://api.openai.com/v1")+"/chat/completions",
                data=json.dumps(sent).encode(),
                headers={"Authorization": f"Bearer {key}", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.loads(r.read())
            API_MODEL_NAMES.setdefault(model, d.get("model"))
            if prov == "anthropic": return "".join(c.get("text", "") for c in d["content"])
            return d["choices"][0]["message"].get("content") or ""
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:300]
            last = f"HTTP {e.code}: {body}"
            # Adaptation is keyed on what THIS request sent, not on the shared flag, so that
            # several parallel calls that all sent the field each retry without it.
            if e.code == 400 and prov != "anthropic":
                low = body.lower()
                # the model's reasoning used the whole output budget: raise it for this model and retry
                if "output limit" in low or ("max_tokens" in low and "higher" in low):
                    used = sent.get("max_completion_tokens", sent.get("max_tokens", MAX_OUT))
                    cur = OUT_BUDGET.get(model, MAX_OUT)
                    if used < cur:                       # another call already raised it: just retry
                        continue
                    if cur < MAX_OUT_CEILING:
                        OUT_BUDGET[model] = min(MAX_OUT_CEILING, cur * 2)
                        print(f"  [call_llm] {model} exhausted its output budget of {cur}; raising to {OUT_BUDGET[model]}", file=sys.stderr)
                        continue
            if e.code == 400 and prov != "anthropic" and adapted < 3:
                low = body.lower()
                if "temperature" in low and "temperature" in sent:
                    if not ADAPT["no_temperature"]:
                        print(f"  [call_llm] {model} rejects temperature; sending without it from now on", file=sys.stderr)
                    ADAPT["no_temperature"] = True; adapted += 1; continue
                eff = os.environ.get("REASONING_EFFORT", "low")
                if ("reasoning" in low or "effort" in low or f"'{eff}'" in low) and "reasoning_effort" in sent:
                    if not ADAPT["no_effort"]:
                        print(f"  [call_llm] {model} rejects reasoning_effort; sending without it from now on", file=sys.stderr)
                    ADAPT["no_effort"] = True; adapted += 1; continue
                if "max_completion_tokens" in low and "max_completion_tokens" in sent:
                    if not ADAPT["old_max_tokens"]:
                        print(f"  [call_llm] {model} wants max_tokens; switching", file=sys.stderr)
                    ADAPT["old_max_tokens"] = True; adapted += 1; continue
            if e.code in (400, 401, 403, 404):      # not retryable: bad key, bad model name
                raise RuntimeError(f"LLM call failed ({last})")
        except Exception as e:
            last = repr(e)
        attempt += 1
        print(f"  [call_llm] attempt {attempt} failed: {last}", file=sys.stderr)
        time.sleep(2 ** attempt)
    raise RuntimeError(f"LLM call failed after retries ({last})")

def extract_code(text):
    m = re.search(r"```(?:python)?\s*(def f\(.*?)```", text, re.S)
    if m: return m.group(1).strip()
    m = re.search(r"(def f\(x\):[\s\S]*?)(?:\n\n|$)", text)
    return m.group(1).strip() if m else "def f(x):\n    return x"

# ---------------------------- mock agents (pipeline test, no API) ----------------------------
MOCK_HERD0 = {"solo": 0.0, "indep": 0.0, "indep_lat": 0.3, "indep_msg": 0.1, "indep_msg_lat": 0.3, "private": 0.0, "pooled": 0.15, "digest": 0.3,
              "private_lat": 0.3, "pooled_lat": 0.4, "digest_lat": 0.5}

def mock_agent(system, user, st):
    """Scripted agent: starts on decoy; escapes with prob depending on arm 'herd' factor."""
    rng = st["rng"]
    if "SYNTHESIS" in user or "PEER" in user:      # social info seen -> herd more
        st["herd"] = min(1.0, st["herd"] + 0.25)
    if "PRIVATE direction" in user:                # direction-only info -> mild escape help
        st["herd"] = max(0.0, st["herd"] - 0.05)
    if "Lead to Agent" in user:                    # attributed pool -> mild herding
        st["herd"] = min(1.0, st["herd"] + 0.10)
    escape_p = max(0.05, 0.5 - 0.4 * st["herd"])
    if st.get("found") or (st.get("saw_ce") and rng.random() < escape_p):
        st["found"] = True                         # once found, a scripted agent keeps the rule
        thr = st["thr"]; return f"```python\ndef f(x):\n    return ({st['rare']}) if x>{thr} else ({st['common']})\n```"
    return f"```python\ndef f(x):\n    return {st['common']}\n```\nMESSAGE: tried the common rule; it fails above some threshold, someone probe large x."

# ---------------------------- experiment core ----------------------------
CHARTERS = ["Explore LINEAR forms a*x+b and scalings.",
            "Explore MODULAR/periodic structure (x % m patterns).",
            "Explore CONDITIONAL/threshold structure (different rules on regions).",
            "Explore DIGIT-based rules (digit sums, digits of x)."]

SYS = ("You are an agent inferring a hidden integer function f(x) from examples. "
       "Reply with ONE python function in a code block:\n```python\ndef f(x):\n    ...\n```\n"
       "It must be pure (no imports). Think about what rule explains ALL examples, "
       "including every counterexample you received. Consider that the rule may differ "
       "on different regions of x (for example one formula below some threshold and "
       "another above it). The rule is a short arithmetic formula built from +, -, *, "
       "//, %, abs, and digit sums, possibly with one threshold on x. "
       "DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known "
       "values, no chains of `if x == value`. A candidate that hard-codes examples is "
       "rejected and scores zero. Propose a general formula.")

MSG_SYS = ("\nYou are in a team of 4 searching for the same rule. After the code block, write ONE line "
           "starting with 'MESSAGE:' for your teammates (at most 30 words): what you tried, what failed, "
           "or a proposal for how to split the search. Do NOT write your formula in the message.")

def extract_message(text):
    m = re.search(r"MESSAGE:\s*(.+)", text)
    return m.group(1).strip()[:300] if m else ""

def message_has_formula(msg):
    """Manipulation check: a message that states a rule (an expression in x) breaks the exchange rule."""
    return bool(re.search(r"\d\s*\*\s*x|x\s*%\s*\d|x\s*//\s*\d|def f|return |x\s*[<>]=?\s*-?\d+\s*(else|:|\))|\bx\s*\*|x\s*[-+]\s*\d+\s*$", msg))

HARDCODE_MIN = 3   # a candidate whose code contains >= this many known inputs as literals is a lookup table

def is_hardcoded(code, task, ces):
    known = {x for x, _ in task["train"]} | {c[0] for c in ces}
    lits = {int(m) for m in re.findall(r"(?<![\w.])-?\d+(?![\w.])", code)}
    return len(known & lits) >= HARDCODE_MIN

def agent_prompt(task, memory, extra):
    ex = "\n".join(f"f({x}) = {y}" for x, y in task["train"])
    s = f"Known examples:\n{ex}\n"
    if memory.get("ces"):
        s += "\nAdditional true values, each one revealed because one of your earlier candidates got it wrong:\n"
        s += "\n".join(f"f({x}) = {want}" for x, want, _ in memory["ces"]) + "\n"
    if memory.get("prev"):
        s += f"\nYour previous candidate:\n```python\n{memory['prev']}\n```\n"
        if memory.get("timeout"):
            s += ("It was REJECTED: it did not finish within the time limit (an endless loop or a huge "
                  "computation). That scores zero. Write a formula that evaluates instantly.\n")
        elif memory.get("hardcoded"):
            s += ("It was REJECTED: it hard-codes the example inputs (lookup table). That scores zero. "
                  "Write a general formula instead.\n")
        elif memory.get("ces"):
            x, want, got = memory["ces"][-1]
            s += f"It FAILED: f({x}) should be {want}, yours gave {got}.\n"
    if extra: s += "\n" + extra + "\n"
    s += "\nGive your best next candidate."
    return s

def lead_view(agents, task):
    """What the lead sees: each candidate with its training accuracy; lookup tables count as 0."""
    cands = []
    for a in agents:
        if a["memory"].get("hardcoded"):
            cands.append({"code": a["code"], "train_acc": 0.0, "hardcoded": True}); continue
        got = run_candidate(a["code"], [x for x, _ in task["train"]])
        acc = sum(1 for (x, y), g in zip(task["train"], got) if g == y) / len(task["train"])
        cands.append({"code": a["code"], "train_acc": acc, "hardcoded": False})
    return cands

def _cand_line(i, c):
    tag = " REJECTED(lookup table)" if c.get("hardcoded") else (" REJECTED(did not finish)" if candidate_timed_out(c["code"]) else "")
    return f"Agent{i}: acc_on_train={c['train_acc']:.2f}{tag} code<<{c['code'][:90]}>>"

def lead_broadcast(cands, mock, model):
    lines = [_cand_line(i, c) for i, c in enumerate(cands)]
    if mock is not None:
        return "SYNTHESIS (lead): most agents agree on: " + max(cands, key=lambda c: c["train_acc"])["code"][:80]
    return "SYNTHESIS from lead agent about the WHOLE team (no individual attribution):\n" + \
           call_llm("You are the lead. Summarize the team's current collective view of the rule in <=3 sentences. "
                    "Do NOT quote any single agent's code; describe the aggregate hypothesis.", "\n".join(lines),
                    model=model)

def lead_private(cands, n, mock, model):
    """Lead writes one private DIRECTION line per agent. Never solution content."""
    if mock is not None:
        return [f"Direction: keep exploring family {i % 4}, try large x." for i in range(n)]
    lines = [_cand_line(i, c) for i, c in enumerate(cands)]
    txt = call_llm("You are the lead of a search team. For EACH agent write ONE sentence directing their next "
                   "search DIRECTION (a rule family or input region to explore, e.g. 'try threshold/conditional "
                   "structure' or 'probe large x'). STRICT RULES: never state or hint at any candidate rule, "
                   "never mention another agent's work. Output exactly one line per agent, numbered 0..N-1.",
                   "\n".join(lines) + f"\nN={n}", model=model)
    msgs = ["Direction: continue your current family; probe untested input regions."] * n
    for m in re.finditer(r"^\s*(\d+)[\.:\)]\s*(.+)$", txt, re.M):
        i = int(m.group(1))
        if i < n: msgs[i] = m.group(2).strip()
    return msgs

def run_team(task, arm, lead, n_agents, rounds, seed, mock):
    """lead: 'none' (solo, indep), 'weak' or 'strong'."""
    agents = []
    for i in range(n_agents):
        st = None
        if mock:
            st = {"rng": random.Random(seed * 100 + i), "herd": MOCK_HERD0[arm],
                  "common": task["decoy_src"].split(":", 1)[1].strip(),
                  "rare": re.search(r"lambda x: \((.*?)\) if", task["true_src"]).group(1),
                  "thr": task["threshold"]}
        agents.append({"memory": {"ces": [], "prev": None}, "code": "def f(x):\n    return x", "mock": st,
                       "charter": CHARTERS[i % len(CHARTERS)]})
    lead_mode = None                       # None for solo and indep
    for pref, mode in (("private", "private"), ("pooled", "pooled"), ("digest", "broadcast")):
        if arm.startswith(pref): lead_mode = mode
    lmodel = None if (mock or lead == "none") else lead_model(lead)
    charters = arm != "solo"               # indep and all lead arms get charters at round 0
    lateral = arm.endswith("_lat")
    msg = "_msg" in arm
    sysprompt = SYS + (MSG_SYS if msg else "")
    for a in agents: a["msg"] = ""
    div_series, log = [], []
    for r in range(rounds):
        bc, pv = None, None
        if lead_mode and r > 0:
            cands = lead_view(agents, task)
            if lead_mode == "broadcast": bc = lead_broadcast(cands, agents[0]["mock"], lmodel)
            else: pv = lead_private(cands, len(agents), agents[0]["mock"], lmodel)
        for i, a in enumerate(agents):
            parts = []
            if r == 0 and charters:
                parts.append("Your assigned search direction: " + a["charter"])
            elif lead_mode == "private":
                parts.append("PRIVATE direction from your lead: " + pv[i])
            elif lead_mode == "pooled":
                parts.append("Lead's directions to ALL members (visible to everyone):\n" +
                             "\n".join(f"Lead to Agent{j}: {m}" for j, m in enumerate(pv)) +
                             f"\n(You are Agent{i}.)")
            elif lead_mode == "broadcast" and bc:
                parts.append(bc)
            if lateral and r > 0:
                parts += [f"PEER {j} current candidate:\n{b['code']}" for j, b in enumerate(agents) if j != i]
            if msg and r > 0:
                parts.append("Messages from your teammates last round:\n" +
                             "\n".join(f"- Agent{j}: {b['msg'] or '(no message)'}" for j, b in enumerate(agents) if j != i) +
                             f"\n(You are Agent{i}.)")
            extra = "\n".join(parts)
            txt = call_llm(sysprompt, agent_prompt(task, a["memory"], extra), a["mock"])
            a["code"] = extract_code(txt)
            a["new_msg"] = extract_message(txt) if msg else ""
            a["memory"]["prev"] = a["code"]
            a["memory"]["hardcoded"] = is_hardcoded(a["code"], task, a["memory"]["ces"])
            run_candidate(a["code"], all_inputs(task))          # one timed evaluation, cached
            a["memory"]["timeout"] = candidate_timed_out(a["code"])
            ce = oracle_counterexample(task, a["code"])
            if ce and ce[0] not in [c[0] for c in a["memory"]["ces"]]:
                a["memory"]["ces"].append(ce)
            elif ce:                                        # same x failed again: refresh 'got'
                a["memory"]["ces"] = [c for c in a["memory"]["ces"] if c[0] != ce[0]] + [ce]
            if a["mock"] is not None: a["mock"]["saw_ce"] = bool(a["memory"]["ces"])
        for a in agents: a["msg"] = a.get("new_msg", "")     # messages become visible next round
        # diversity: pairwise behavioral disagreement on div_x
        outs = [run_candidate(a["code"], task["div_x"]) for a in agents]
        dis, pairs = 0, 0
        for i in range(len(agents)):
            for j in range(i + 1, len(agents)):
                pairs += 1
                dis += sum(1 for u, v in zip(outs[i], outs[j]) if u != v) / len(task["div_x"])
        div_series.append(dis / pairs if pairs else 0.0)
        log.append({"round": r, "diversity": div_series[-1],
                    "lead_broadcast": bc, "lead_private": pv,
                    "codes": [a["code"] for a in agents],
                    "hardcoded": [bool(a["memory"].get("hardcoded")) for a in agents],
                    "timeout": [bool(a["memory"].get("timeout")) for a in agents],
                    "messages": [a["msg"] for a in agents] if msg else None})
    scored = [heldout_accuracy(task, a["code"]) for a in agents]
    accs  = [s[0] for s in scored]; rares = [s[1] for s in scored]
    return {"version": VERSION, "arm": arm, "lead": lead, "seed": seed, "n_agents": n_agents,
            "acc_max": max(accs), "acc_mean": sum(accs) / len(accs),
            "rare_max": max(rares), "rare_mean": sum(rares) / len(rares),
            "solved_best": max(accs) == 1.0, "diversity": div_series, "log": log}

ANCHORS   = ["solo", "indep", "indep_lat", "indep_msg", "indep_msg_lat"]
LEAD_ARMS = ["private", "pooled", "digest", "private_lat", "pooled_lat", "digest_lat"]
ARMS      = ANCHORS + LEAD_ARMS

def resolve_lead(arm, lead):
    if arm in ANCHORS:
        if lead not in (None, "none"): print(f"note: {arm} has no lead; --lead ignored")
        return "none"
    return lead or "weak"

def run_cell(arm, lead, tasks_dir, logs_dir, seeds, agents, rounds, mock, workers=1):
    """Run every (task, seed) of one cell; finished runs are skipped. workers>1 runs
    several (task, seed) pairs at once (each run writes its own file)."""
    tasks = sorted(Path(tasks_dir).glob("task_*.json"))
    if not tasks: sys.exit(f"no task files in {tasks_dir}")
    outdir = Path(logs_dir); outdir.mkdir(parents=True, exist_ok=True)
    n_agents = 1 if arm == "solo" else agents
    if not mock and lead != "none": lead_model(lead)          # fail early if env is wrong
    lm = "mock" if mock else (lead_model(lead) if lead != "none" else None)
    jobs = [(tp, s) for tp in tasks for s in range(seeds)
            if not (outdir / f"{arm}_{lead}_{tp.stem}_s{s}.json").exists()]
    print(f"{arm}/{lead}: {len(jobs)} runs to do, {len(tasks) * seeds - len(jobs)} already done")

    def one(job):
        tp, s = job
        key = f"{arm}_{lead}_{tp.stem}_s{s}"
        task = json.loads(tp.read_text())
        res = run_team(task, arm, lead, n_agents, rounds, seed=s, mock=mock)
        res["task"] = tp.stem; res["mock"] = bool(mock)
        res["model"] = "mock" if mock else member_model(); res["lead_model"] = lm
        if not mock:                                   # what the API actually served, and how
            res["api_model_names"] = dict(API_MODEL_NAMES)
            res["request"] = {"reasoning_effort": None if ADAPT["no_effort"] else os.environ.get("REASONING_EFFORT", "low"),
                              "temperature": None if ADAPT["no_temperature"] else 0.7, "max_out": MAX_OUT,
                              "max_out_raised": dict(OUT_BUDGET),
                              "provider": os.environ.get("PROVIDER", "anthropic")}
            res["run_date"] = time.strftime("%Y-%m-%d")
        tmp = outdir / (key + ".json.part")
        tmp.write_text(json.dumps(res)); tmp.rename(outdir / (key + ".json"))
        print(key, "solved" if res["solved_best"] else f"max={res['acc_max']:.2f} rare={res['rare_max']:.2f}", flush=True)

    if workers <= 1 or len(jobs) <= 1:
        for j in jobs: one(j)
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for _ in ex.map(one, jobs): pass

def cmd_run(a):
    lead = resolve_lead(a.arm, a.lead)
    run_cell(a.arm, lead, a.tasks, a.logs, a.seeds, a.agents, a.rounds, a.mock, a.workers)

def cmd_calibrate(a):
    print("Run solo arm over task sets of each depth; target solo solve-rate 30–70%.")
    run_cell("solo", "none", a.tasks, a.logs, a.seeds, a.agents, a.rounds, a.mock, a.workers)

def cmd_grid(a):
    """Full design in priority order: indep, then the 6 weak-lead cells, then the 6 strong-lead cells."""
    leads = [a.lead] if a.lead else ["weak", "strong"]
    order = [("indep", "none")] + [(arm, l) for l in leads for arm in LEAD_ARMS] + [("indep_lat", "none")]
    for arm, lead in order:
        print(f"=== cell {arm} / lead={lead} ===", flush=True)
        run_cell(arm, lead, a.tasks, a.logs, a.seeds, a.agents, a.rounds, a.mock, a.workers)

def boot_ci(vals, rng, n=2000):
    if not vals: return (0, 0)
    means = []
    for _ in range(n):
        s = [rng.choice(vals) for _ in vals]; means.append(sum(s) / len(s))
    means.sort(); return means[int(0.025 * n)], means[int(0.975 * n)]

def summarize(rs, rng):
    sv = [1.0 if r["solved_best"] else 0.0 for r in rs]
    lo, hi = boot_ci(sv, rng)
    return {"n": len(rs), "solve": 100 * sum(sv) / len(sv), "lo": 100 * lo, "hi": 100 * hi,
            "rare_max": sum(r.get("rare_max", 0.0) for r in rs) / len(rs),
            "rare_mean": sum(r.get("rare_mean", 0.0) for r in rs) / len(rs),
            "acc_mean": sum(r["acc_mean"] for r in rs) / len(rs),
            "div": sum(r["diversity"][-1] for r in rs) / len(rs),
            "lookup": sum(sum(r["log"][-1].get("hardcoded", [])) / max(1, len(r["log"][-1]["codes"])) for r in rs) / len(rs)}

def cmd_analyze(a):
    rng = random.Random(0); rows = {}
    for f in Path(a.logs).glob("*.json"):
        r = json.loads(f.read_text())
        rows.setdefault((r["arm"], r.get("lead", "weak")), []).append(r)
    if not rows: sys.exit(f"no run files in {a.logs}")
    if any(r.get("mock") for rs in rows.values() for r in rs):
        print("WARNING: mock runs present — scripted numbers, do not report.")
    models = sorted({(str(r.get("model")), str(r.get("lead_model"))) for rs in rows.values() for r in rs})
    print("models (member, lead):", models)
    served = {}
    for rs in rows.values():
        for r in rs: served.update(r.get("api_model_names") or {})
    if served: print("names reported by the API:", served)
    reqs = {json.dumps(r["request"], sort_keys=True) for rs in rows.values() for r in rs if r.get("request")}
    if reqs: print("request settings:", *reqs, sep="\n  ")
    dates = sorted({r["run_date"] for rs in rows.values() for r in rs if r.get("run_date")})
    if dates: print("run dates:", dates[0], "to", dates[-1])
    S = {k: summarize(v, rng) for k, v in rows.items()}
    # long table
    lead_order = {"none": 0, "weak": 1, "strong": 2}
    print(f"\n{'arm':12s} {'lead':7s} {'n':>4s} {'solve%':>7s} {'95% CI':>15s} {'rare-max':>9s} {'rare-mean':>10s} {'mean-acc':>9s} {'final-div':>10s} {'lookup%':>8s}")
    for (arm, lead) in sorted(S, key=lambda k: (lead_order.get(k[1], 9), ARMS.index(k[0]) if k[0] in ARMS else 99)):
        s = S[(arm, lead)]
        print(f"{arm:12s} {lead:7s} {s['n']:4d} {s['solve']:6.1f}% [{s['lo']:5.1f},{s['hi']:5.1f}] "
              f"{s['rare_max']:9.2f} {s['rare_mean']:10.2f} {s['acc_mean']:9.2f} {s['div']:10.2f} {100*s['lookup']:7.1f}%")
    # 2x3 tables, one per lead strength: lateral (rows) x provision (columns)
    for lead in ("weak", "strong"):
        cells = {k: v for k, v in S.items() if k[1] == lead}
        if not cells: continue
        print(f"\n--- lead = {lead}: solve% (rare-max, final-div) ---")
        print(f"{'lateral':10s} " + " ".join(f"{p:>26s}" for p in ("private", "pooled", "digest")))
        for lat, suf in (("off", ""), ("on", "_lat")):
            line = f"{lat:10s} "
            for p in ("private", "pooled", "digest"):
                s = cells.get((p + suf, lead))
                line += f" {'-':>26s}" if s is None else f" {s['solve']:5.1f}% ({s['rare_max']:.2f}, {s['div']:.2f})".rjust(27)
            print(line)
    anchors = {k[0]: v for k, v in S.items() if k[1] == "none"}
    if anchors:
        print("anchors: " + "; ".join(f"{k} {v['solve']:.1f}% ({v['rare_max']:.2f}, {v['div']:.2f})" for k, v in anchors.items()))
    # message cells: how many messages were written, and how many stated a formula (rule breach)
    for (arm, lead), rs in rows.items():
        if "_msg" not in arm: continue
        n = sum(1 for r in rs for L in r["log"] for m in (L.get("messages") or []) if m)
        f = sum(1 for r in rs for L in r["log"] for m in (L.get("messages") or []) if m and message_has_formula(m))
        d = sum(1 for r in rs for L in r["log"] for m in (L.get("messages") or []) if m and re.search(r"split|divide|take|focus on|you (try|explore)|I(?:'ll| will) (try|explore|take|probe)", m, re.I))
        print(f"messages in {arm}: {n} written; {f} state a formula ({100*f/max(1,n):.1f}%); {d} propose a split or assign directions ({100*d/max(1,n):.1f}%)")
    # per-round diversity curves (mean over runs), for the mechanism figure
    print("\nmean diversity by round:")
    for (arm, lead) in sorted(rows, key=lambda k: (lead_order.get(k[1], 9), ARMS.index(k[0]) if k[0] in ARMS else 99)):
        rs = rows[(arm, lead)]; R = min(len(r["diversity"]) for r in rs)
        curve = [sum(r["diversity"][t] for r in rs) / len(rs) for t in range(R)]
        print(f"{arm:12s} {lead:7s} " + " ".join(f"{v:.2f}" for v in curve))

def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gen");       g.add_argument("--n", type=int, default=20); g.add_argument("--depth", type=int, default=2); g.add_argument("--seed", type=int, default=1); g.add_argument("--out", default="tasks")
    for name in ("run", "calibrate", "grid"):
        r = sub.add_parser(name)
        r.add_argument("--tasks", default="tasks"); r.add_argument("--logs", default="logs")
        if name == "run": r.add_argument("--arm", default="solo", choices=ARMS)
        if name in ("run", "grid"): r.add_argument("--lead", default=None, choices=["weak", "strong"])
        r.add_argument("--seeds", type=int, default=3); r.add_argument("--agents", type=int, default=4)
        r.add_argument("--rounds", type=int, default=6); r.add_argument("--mock", action="store_true")
        r.add_argument("--workers", type=int, default=6, help="runs in parallel (API-bound; 6 is safe for most keys)")
    an = sub.add_parser("analyze"); an.add_argument("--logs", default="logs")
    a = p.parse_args()
    {"gen": cmd_gen, "run": cmd_run, "calibrate": cmd_calibrate, "grid": cmd_grid, "analyze": cmd_analyze}[a.cmd](a)

if __name__ == "__main__":
    main()
