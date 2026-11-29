#!/usr/bin/env python3
"""
Organization-design MVE, harness version 4 (2026-09-15). Team objective in every cell;
the organization submits its own answer; scoring separates the submitted answer (outcome)
from the best member's candidate (potential).

Cells (no solo; solo is taken from the version-3 run):
  indep       4 members, charters, no lead, no peer channel; harness screen submits
  indep_obs   + members see peers' candidates (no talk);        harness screen submits
  indep_msg   + members exchange one line per round (formula forbidden), do not see candidates;
                the members must reach ONE answer
  indep_lat   + members see peers' candidates AND exchange messages; the members must reach ONE answer
  private / pooled / digest  x  lateral off/on  x  lead weak/strong:  the lead submits
     private   lead sends each member ONE line: grounded feedback (fit to known values, a failing
               known value) + a direction; never a rule; never about other members; seen by that member
     pooled    the same four lines, seen by all members, attributed
     digest    the lead's synthesis of the team's collective view, seen by all
     _lat      members also see peers' candidates and exchange messages
Usage:
  python3 mve4.py run     --tasks tasks/d2 --logs logs/grid4 --arm private --lead weak --seeds 3
  python3 mve4.py grid    --tasks tasks/d2 --logs logs/grid4 --seeds 3 [--lead weak|strong]
  python3 mve4.py analyze --logs logs/grid4 [--solo logs/grid]
  --mock anywhere: scripted agents, no API (pipeline test only).
Env: PROVIDER=openai|anthropic  API_KEY=... or API_KEYS=k1,k2,k3 (calls rotate across keys)
     MODEL=<members and weak lead>  LEAD_MODEL=<strong lead>  REASONING_EFFORT=low  [BASE_URL]
"""
import argparse, json, os, random, re, sys, time, threading, itertools, urllib.request, urllib.error
from pathlib import Path
from collections import Counter

VERSION = "4"

# ---------------------------- task generator (identical to v3; reuses tasks/d2) ----------------------------
FAMS = ["linear", "affine_mod", "conditional", "digitsum"]
HINT_EVERY = 10; HINT_SLOTS = (0, 3, 6)

def _mk_piece(rng, depth):
    fam = rng.choice(FAMS)
    a, b, m = rng.randint(2, 5), rng.randint(-9, 9), rng.choice([3, 4, 5, 7])
    if fam == "linear":      src = f"{a}*x+{b}"
    elif fam == "affine_mod":src = f"{a}*(x%{m})+{b}"
    elif fam == "conditional":src = f"({a}*x+{b} if x%2==0 else {b}-x)"
    else:                    src = f"sum(int(d) for d in str(abs(x)))*{a}+{b}"
    if depth >= 3:
        c = rng.randint(2, 4); src = f"({src})+{c}*((x//10)%{m})"
    return src

def gen_task(rng, depth, hint):
    while True:
        common = _mk_piece(rng, depth); rare = _mk_piece(rng, depth); thr = rng.randint(120, 220)
        true_src = f"lambda x: ({rare}) if x>{thr} else ({common})"; decoy_src = f"lambda x: ({common})"
        f, g = eval(true_src), eval(decoy_src)
        train_x = rng.sample(range(-50, thr - 10), 8)
        if hint: train_x[-1] = rng.randint(thr + 1, thr + 80)
        probe_x  = rng.sample(range(-60, thr - 5), 14) + rng.sample(range(thr + 1, thr + 120), 6)
        heldout_x= rng.sample(range(-80, thr - 5), 20) + rng.sample(range(thr + 1, thr + 150), 10)
        div_x    = list(range(-40, 260, 12))
        if any(f(x) == g(x) for x in heldout_x if x > thr): continue
        return {"depth": depth, "threshold": thr, "hint": hint, "true_src": true_src, "decoy_src": decoy_src,
                "train": [[x, f(x)] for x in train_x], "probe_x": probe_x, "heldout_x": heldout_x, "div_x": div_x}

def cmd_gen(a):
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); rng = random.Random(a.seed)
    for i in range(a.n):
        (out / f"task_d{a.depth}_{i:03d}.json").write_text(json.dumps(gen_task(rng, a.depth, (i % HINT_EVERY) in HINT_SLOTS)))
    print(f"wrote {a.n} tasks depth={a.depth} -> {out}")

# ---------------------------- timed candidate evaluation (identical to v3) ----------------------------
EVAL_TIMEOUT = 5.0
_EVAL_SCRIPT = r'''
import sys, json
d = json.load(sys.stdin)
SAFE = {"abs": abs, "min": min, "max": max, "sum": sum, "len": len, "int": int, "str": str, "range": range, "pow": pow, "round": round}
out = []
try:
    ns = {"__builtins__": SAFE}; exec(d["code"], ns); fn = ns.get("f")
    if not callable(fn): raise ValueError
    for x in d["xs"]:
        try:
            v = fn(x); out.append(v if (isinstance(v, int) and not isinstance(v, bool) and abs(v) < 10**12) else None)
        except Exception: out.append(None)
except Exception:
    out = [None] * len(d["xs"])
print(json.dumps(out))
'''
_EVAL_CACHE = {}; _TIMED_OUT = set(); _EVAL_LOCK = threading.Lock()

def _eval_subprocess(code, xs):
    import subprocess
    try:
        p = subprocess.run([sys.executable, "-c", _EVAL_SCRIPT], input=json.dumps({"code": code, "xs": list(xs)}),
                           capture_output=True, text=True, timeout=EVAL_TIMEOUT)
        out = json.loads(p.stdout)
        if len(out) != len(xs): raise ValueError
        return out, False
    except subprocess.TimeoutExpired: return [None] * len(xs), True
    except Exception: return [None] * len(xs), False

def run_candidate(code, xs):
    xs = list(xs)
    with _EVAL_LOCK:
        cache = _EVAL_CACHE.setdefault(code, {})
        if code in _TIMED_OUT: return [None] * len(xs)
        missing = [x for x in xs if x not in cache]
    if missing:
        out, to = _eval_subprocess(code, missing)
        with _EVAL_LOCK:
            if to: _TIMED_OUT.add(code)
            for x, v in zip(missing, out): cache[x] = v
    with _EVAL_LOCK: return [None if code in _TIMED_OUT else cache.get(x) for x in xs]

def candidate_timed_out(code):
    with _EVAL_LOCK: return code in _TIMED_OUT

def all_inputs(task):
    return sorted({x for x, _ in task["train"]} | set(task["probe_x"]) | set(task["heldout_x"]) | set(task["div_x"]))

def oracle_counterexample(task, code):
    f = eval(task["true_src"]); got = run_candidate(code, task["probe_x"])
    for x, g in zip(task["probe_x"], got):
        if g != f(x): return [x, f(x), g]
    return None

def heldout_accuracy(task, code):
    """(accuracy on 30 held-out points, accuracy on the 10 rare-region points); (0,0) for no answer."""
    if code is None: return 0.0, 0.0
    f = eval(task["true_src"]); thr = task["threshold"]; got = run_candidate(code, task["heldout_x"])
    ok = sum(1 for x, g in zip(task["heldout_x"], got) if g == f(x))
    rare = [(x, g) for x, g in zip(task["heldout_x"], got) if x > thr]
    return ok / len(task["heldout_x"]), sum(1 for x, g in rare if g == f(x)) / len(rare)

def fit_known(code, known):
    """(hits, total, first failing (x, want, got) or None) of code on the known values."""
    got = run_candidate(code, [x for x, _ in known]); hits = 0; fail = None
    for (x, y), g in zip(known, got):
        if g == y: hits += 1
        elif fail is None: fail = (x, y, g)
    return hits, len(known), fail

def same_function(a, b, task):
    if a is None or b is None: return False
    xs = all_inputs(task); return run_candidate(a, xs) == run_candidate(b, xs)

# ---------------------------- model client (multi-key) ----------------------------
def member_model(): return os.environ.get("MODEL", "claude-haiku-4-5")
def lead_model(lead):
    if lead == "weak": return member_model()
    if lead == "strong":
        lm = os.environ.get("LEAD_MODEL")
        if not lm: sys.exit("--lead strong needs LEAD_MODEL")
        if lm == member_model(): sys.exit("--lead strong: LEAD_MODEL equals MODEL")
        return lm
    return None

def api_keys():
    ks = [k.strip() for k in os.environ.get("API_KEYS", "").split(",") if k.strip()]
    if not ks and os.environ.get("API_KEY"): ks = [os.environ["API_KEY"]]
    return ks
_KEY_CYCLE = None; _KEY_LOCK = threading.Lock()
def next_key():
    global _KEY_CYCLE
    with _KEY_LOCK:
        if _KEY_CYCLE is None:
            ks = api_keys()
            if not ks: raise RuntimeError("no API key: set API_KEY or API_KEYS")
            _KEY_CYCLE = itertools.cycle(ks)
        return next(_KEY_CYCLE)

MAX_OUT = 4000; MAX_OUT_CEILING = 32000
ADAPT = {"no_temperature": False, "no_effort": False, "old_max_tokens": False}
API_MODEL_NAMES = {}; OUT_BUDGET = {}

def _openai_body(model, system, user, temperature):
    body = {"model": model, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
    if temperature is not None and not ADAPT["no_temperature"]: body["temperature"] = temperature
    eff = os.environ.get("REASONING_EFFORT", "low")
    if eff and not ADAPT["no_effort"]: body["reasoning_effort"] = eff
    body["max_tokens" if ADAPT["old_max_tokens"] else "max_completion_tokens"] = OUT_BUDGET.get(model, MAX_OUT)
    return body

def call_llm(system, user, mock_state=None, temperature=0.7, model=None):
    if mock_state is not None: return mock_agent(system, user, mock_state)
    prov = os.environ.get("PROVIDER", "anthropic"); model = model or member_model()
    last = None; attempt = 0; adapted = 0
    while attempt < 5:
        key = next_key(); sent = {}
        if prov == "anthropic":
            req = urllib.request.Request("https://api.anthropic.com/v1/messages",
                data=json.dumps({"model": model, "max_tokens": MAX_OUT, "temperature": temperature, "system": system,
                                 "messages": [{"role": "user", "content": user}]}).encode(),
                headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        else:
            sent = _openai_body(model, system, user, temperature)
            req = urllib.request.Request(os.environ.get("BASE_URL", "https://api.openai.com/v1") + "/chat/completions",
                data=json.dumps(sent).encode(), headers={"Authorization": f"Bearer {key}", "content-type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r: d = json.loads(r.read())
            API_MODEL_NAMES.setdefault(model, d.get("model"))
            if prov == "anthropic": return "".join(c.get("text", "") for c in d["content"])
            return d["choices"][0]["message"].get("content") or ""
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")[:300]; last = f"HTTP {e.code}: {body}"; low = body.lower()
            if e.code == 400 and prov != "anthropic":
                if "output limit" in low or ("max_tokens" in low and "higher" in low):
                    used = sent.get("max_completion_tokens", sent.get("max_tokens", MAX_OUT)); cur = OUT_BUDGET.get(model, MAX_OUT)
                    if used < cur: continue
                    if cur < MAX_OUT_CEILING:
                        OUT_BUDGET[model] = min(MAX_OUT_CEILING, cur * 2)
                        print(f"  [call_llm] {model} exhausted its output budget of {cur}; raising to {OUT_BUDGET[model]}", file=sys.stderr); continue
                if adapted < 3:
                    if "temperature" in low and "temperature" in sent:
                        if not ADAPT["no_temperature"]: print(f"  [call_llm] {model} rejects temperature; sending without it", file=sys.stderr)
                        ADAPT["no_temperature"] = True; adapted += 1; continue
                    eff = os.environ.get("REASONING_EFFORT", "low")
                    if ("reasoning" in low or "effort" in low or f"'{eff}'" in low) and "reasoning_effort" in sent:
                        if not ADAPT["no_effort"]: print(f"  [call_llm] {model} rejects reasoning_effort; sending without it", file=sys.stderr)
                        ADAPT["no_effort"] = True; adapted += 1; continue
                    if "max_completion_tokens" in low and "max_completion_tokens" in sent:
                        ADAPT["old_max_tokens"] = True; adapted += 1; continue
            if e.code in (400, 401, 403, 404): raise RuntimeError(f"LLM call failed ({last})")
        except Exception as e:
            last = repr(e)
        attempt += 1; print(f"  [call_llm] attempt {attempt} failed: {last}", file=sys.stderr); time.sleep(2 ** attempt)
    raise RuntimeError(f"LLM call failed after retries ({last})")

def extract_code(text):
    m = re.search(r"```(?:python)?\s*(def f\(.*?)```", text, re.S)
    if m: return m.group(1).strip()
    m = re.search(r"(def f\(x\):[\s\S]*?)(?:\n\n|$)", text)
    return m.group(1).strip() if m else None

def extract_message(text):
    m = re.search(r"MESSAGE:\s*(.+)", text); return m.group(1).strip()[:400] if m else ""

# ---------------------------- mock agents ----------------------------
def mock_agent(system, user, st):
    rng = st["rng"]
    if "For EACH member" in system:
        return "\n".join(f"{i}. Your candidate fits some known values and fails at one revealed value; probe large x." for i in range(4))
    if "Summarize the team" in system:
        return "The team currently believes the rule is linear below a threshold and different above it."
    if "Submit the team's final answer" in user:
        return f"```python\ndef f(x):\n    return ({st['rare']}) if x>{st['thr']} else ({st['common']})\n```" if rng.random() < 0.5 else f"```python\ndef f(x):\n    return {st['common']}\n```"
    if "State the team's final answer" in user:
        return "TEAM ANSWER: Agent 0" if rng.random() < 0.8 else f"```python\ndef f(x):\n    return {st['common']}\n```"
    if "SYNTHESIS" in user or "PEER" in user: st["herd"] = min(1.0, st["herd"] + 0.25)
    escape_p = max(0.05, 0.5 - 0.4 * st["herd"])
    if st.get("found") or (st.get("saw_ce") and rng.random() < escape_p):
        st["found"] = True; code = f"def f(x):\n    return ({st['rare']}) if x>{st['thr']} else ({st['common']})"
    else: code = f"def f(x):\n    return {st['common']}"
    return f"```python\n{code}\n```\nMESSAGE: tried my family; it fails above some threshold, someone probe large x."

# ---------------------------- prompts (the texts approved by N) ----------------------------
CHARTERS = ["Explore LINEAR forms a*x+b and scalings.",
            "Explore MODULAR/periodic structure (x % m patterns).",
            "Explore CONDITIONAL/threshold structure (different rules on regions).",
            "Explore DIGIT-based rules (digit sums, digits of x)."]

TEAM_A = {
    "lead":   ("You are one of four members of a team searching for the same hidden rule. The team is scored only on "
               "the one answer the team submits at the end. At the end, your lead submits the team's final answer."),
    "decide": ("You are one of four members of a team searching for the same hidden rule. The team is scored only on "
               "the one answer the team submits at the end. How the team reaches that one answer is up to you."),
    "screen": ("You are one of four members of a team searching for the same hidden rule. The team is scored only on "
               "the one answer the team submits at the end. At the end, the candidate that best fits all values known "
               "to the team is submitted as the team's answer."),
}
COMMON = ("You are an agent inferring a hidden integer function f(x) from examples. "
          "Reply with ONE python function in a code block:\n```python\ndef f(x):\n    ...\n```\n"
          "It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample "
          "you received. Consider that the rule may differ on different regions of x (for example one formula below "
          "some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, "
          "and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, "
          "no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is "
          "rejected and scores zero. Propose a general formula.")
MSG_LINE = " After the code block, write ONE line starting with \"MESSAGE:\" to your teammates (at most 40 words)."
MSG_BAN  = " Do NOT write your formula in the message."
LEAD_SYS = ("You lead a team of four members searching for the same hidden rule. The team is scored only on the one "
            "final answer you submit at the end.")
LEAD_LINES = ("For EACH member write ONE line: (a) grounded feedback on that member's current candidate (how many of "
              "the known values it fits and which known value it fails, if any), and (b) a search DIRECTION for its next "
              "attempt (a rule family or an input region). STRICT RULES: never state or hint at any rule or formula; "
              "never mention any other member or compare members. Output exactly one line per member, numbered 0..3.")
LEAD_DIGEST = ("Summarize the team's current collective view of the rule in <=3 sentences. Do NOT quote any single "
               "agent's code; describe the aggregate hypothesis.")
LEAD_FINAL = ("The search is over. Here are the four members' final candidates, each with its fit to all values the "
              "team has learned, and the full list of known values. Submit the team's final answer as ONE python "
              "function in a code block. The same rules apply: a general formula, no hard-coded values.")
DECIDE = ("The search is over. State the team's final answer: either ONE python function in a code block, or one line "
          "\"TEAM ANSWER: Agent k\" naming the member whose final candidate is the team's answer.")

HARDCODE_MIN = 3
def is_hardcoded(code, task, known):
    kn = {x for x, _ in task["train"]} | {k[0] for k in known}
    lits = {int(m) for m in re.findall(r"(?<![\w.])-?\d+(?![\w.])", code)}
    return len(kn & lits) >= HARDCODE_MIN

def member_prompt(task, mem, extra):
    s = "Known examples:\n" + "\n".join(f"f({x}) = {y}" for x, y in task["train"]) + "\n"
    if mem["ces"]:
        s += "\nAdditional true values, each one revealed because one of your earlier candidates got it wrong:\n"
        s += "\n".join(f"f({x}) = {y}" for x, y, _ in mem["ces"]) + "\n"
    if mem["prev"]:
        s += f"\nYour previous candidate:\n```python\n{mem['prev']}\n```\n"
        if mem.get("timeout"): s += "It was REJECTED: it did not finish within the time limit (an endless loop or a huge computation). That scores zero. Write a formula that evaluates instantly.\n"
        elif mem.get("hardcoded"): s += "It was REJECTED: it hard-codes the example inputs (lookup table). That scores zero. Write a general formula instead.\n"
        elif mem["ces"]:
            x, y, g = mem["ces"][-1]; s += f"It FAILED: f({x}) should be {y}, yours gave {g}.\n"
    if extra: s += "\n" + extra + "\n"
    return s + "\nGive your best next candidate."

def cand_lines(agents, known, task):
    out = []
    for i, a in enumerate(agents):
        if a["mem"].get("hardcoded"): out.append(f"Agent{i}: REJECTED (lookup table) code<<{a['code'][:300]}>>"); continue
        if candidate_timed_out(a["code"]): out.append(f"Agent{i}: REJECTED (did not finish) code<<{a['code'][:300]}>>"); continue
        h, n, fail = fit_known(a["code"], known)
        fs = f", fails at f({fail[0]})={fail[1]} (gives {fail[2]})" if fail else ""
        out.append(f"Agent{i}: fits {h} of {n} known values{fs} code<<{a['code'][:300]}>>")
    return out

# ---------------------------- one run ----------------------------
ANCHORS = ["indep", "indep_obs", "indep_msg", "indep_lat", "indep_msg_mem", "indep_lat_mem"]
# *_mem: identical to the cell without the suffix, except that every member sees the WHOLE message
# transcript (all rounds, all teammates) instead of only the previous round's messages.
LEAD_ARMS = ["private", "pooled", "digest", "private_lat", "pooled_lat", "digest_lat"]
ARMS = ANCHORS + LEAD_ARMS

def run_team(task, arm, lead, rounds, seed, mock):
    n = 4
    mem_full = arm.endswith("_mem"); base = arm[:-4] if mem_full else arm
    see   = base in ("indep_obs", "indep_lat") or base.endswith("_lat")
    talk  = base in ("indep_msg", "indep_lat") or base.endswith("_lat")
    ban   = base == "indep_msg"
    decide= base in ("indep_msg", "indep_lat")
    screen= arm in ("indep", "indep_obs")
    lead_mode = {"private": "private", "pooled": "pooled", "digest": "broadcast"}.get(base.split("_")[0]) if base not in ANCHORS else None
    kind = "lead" if lead_mode else ("decide" if decide else "screen")
    sysprompt = TEAM_A[kind] + " " + COMMON + (MSG_LINE if talk else "") + (MSG_BAN if ban else "")
    lmodel = None if (mock or not lead_mode) else lead_model(lead)
    agents = []
    for i in range(n):
        st = None
        if mock:
            st = {"rng": random.Random(seed * 100 + i), "herd": 0.3 if see else 0.0,
                  "common": task["decoy_src"].split(":", 1)[1].strip(),
                  "rare": re.search(r"lambda x: \((.*?)\) if", task["true_src"]).group(1), "thr": task["threshold"]}
        agents.append({"mem": {"ces": [], "prev": None}, "code": "def f(x):\n    return x", "mock": st, "msg": "", "new_msg": ""})
    train = [tuple(p) for p in task["train"]]
    def team_known():
        kn = list(train); seen = set(x for x, _ in kn)
        for a in agents:
            for x, y, _ in a["mem"]["ces"]:
                if x not in seen: kn.append((x, y)); seen.add(x)
        return kn
    log = []; div_series = []; lead_msgs = []; transcript = []      # transcript: (round, agent, message)
    def talk_block(i):
        if mem_full:
            lines = [f"- round {t}, Agent{j}: {msg}" for t, j, msg in transcript if j != i and msg]
            return ("Messages from your teammates so far (all rounds):\n" + ("\n".join(lines) if lines else "(none)") + f"\n(You are Agent{i}.)")
        return ("Messages from your teammates last round:\n" +
                "\n".join(f"- Agent{j}: {b['msg'] or '(no message)'}" for j, b in enumerate(agents) if j != i) + f"\n(You are Agent{i}.)")
    for r in range(rounds):
        lines = pv = bc = None
        if lead_mode and r > 0:
            lines = cand_lines(agents, team_known(), task)
            if lead_mode == "broadcast":
                bc = call_llm(LEAD_SYS + " " + LEAD_DIGEST, "\n".join(lines), agents[0]["mock"], model=lmodel)
            else:
                txt = call_llm(LEAD_SYS + " " + LEAD_LINES, "\n".join(lines) + "\nN=4", agents[0]["mock"], model=lmodel)
                pv = ["(no message from the lead)"] * n
                for m in re.finditer(r"^\s*(\d)[\.:\)]\s*(.+)$", txt, re.M):
                    i = int(m.group(1))
                    if i < n: pv[i] = m.group(2).strip()
            lead_msgs.append({"round": r, "input": lines, "private": pv, "broadcast": bc})
        for i, a in enumerate(agents):
            parts = []
            if r == 0: parts.append("Your assigned search direction: " + CHARTERS[i])
            elif lead_mode == "private": parts.append("PRIVATE message from your lead: " + pv[i])
            elif lead_mode == "pooled":
                parts.append("Lead's messages to all members (visible to everyone):\n" +
                             "\n".join(f"Lead to Agent{j}: {m}" for j, m in enumerate(pv)) + f"\n(You are Agent{i}.)")
            elif lead_mode == "broadcast": parts.append("SYNTHESIS from lead agent about the WHOLE team (no individual attribution):\n" + bc)
            if see and r > 0: parts += [f"PEER {j} current candidate:\n{b['code']}" for j, b in enumerate(agents) if j != i]
            if talk and r > 0: parts.append(talk_block(i))
            txt = call_llm(sysprompt, member_prompt(task, a["mem"], "\n".join(parts)), a["mock"])
            code = extract_code(txt) or "def f(x):\n    return x"
            a["code"] = code; a["mem"]["prev"] = code
            a["new_msg"] = extract_message(txt) if talk else ""
            a["mem"]["hardcoded"] = is_hardcoded(code, task, a["mem"]["ces"])
            run_candidate(code, all_inputs(task)); a["mem"]["timeout"] = candidate_timed_out(code)
            ce = oracle_counterexample(task, code)
            if ce:
                a["mem"]["ces"] = [c for c in a["mem"]["ces"] if c[0] != ce[0]] + [ce]
            if a["mock"] is not None: a["mock"]["saw_ce"] = bool(a["mem"]["ces"])
        for a in agents: a["msg"] = a["new_msg"]
        for j, a in enumerate(agents):
            if talk and a["msg"]: transcript.append((r, j, a["msg"]))
        outs = [run_candidate(a["code"], task["div_x"]) for a in agents]
        dis = sum(sum(1 for u, v in zip(outs[i], outs[j]) if u != v) / len(task["div_x"]) for i in range(n) for j in range(i + 1, n)) / (n * (n - 1) / 2)
        div_series.append(dis)
        log.append({"round": r, "diversity": dis, "codes": [a["code"] for a in agents],
                    "messages": [a["msg"] for a in agents] if talk else None,
                    "hardcoded": [bool(a["mem"].get("hardcoded")) for a in agents],
                    "timeout": [bool(a["mem"].get("timeout")) for a in agents]})
    # ---- the organization submits ----
    known = team_known(); finals = [a["code"] for a in agents]
    submission = {"kind": kind, "memory": "full" if mem_full else "last"}
    if kind == "screen":
        fits = [fit_known(c, known)[0] if not (a["mem"].get("hardcoded") or candidate_timed_out(c)) else -1 for c, a in zip(finals, agents)]
        k = max(range(n), key=lambda i: (fits[i], -i)); team_code = finals[k]
        submission.update({"picked": k, "fits": fits})
    elif kind == "decide":
        statements = []; resolved = []
        for i, a in enumerate(agents):
            parts = []
            if see: parts += [f"Agent{j} final candidate:\n{b['code']}" for j, b in enumerate(agents) if j != i]
            parts.append(talk_block(i))
            u = ("Known examples:\n" + "\n".join(f"f({x}) = {y}" for x, y in task["train"]) + "\n" +
                 ("\nAdditional true values revealed to you:\n" + "\n".join(f"f({x}) = {y}" for x, y, _ in a["mem"]["ces"]) + "\n" if a["mem"]["ces"] else "") +
                 f"\nYour final candidate:\n```python\n{a['code']}\n```\n\n" + "\n".join(parts) + "\n\n" + DECIDE)
            txt = call_llm(sysprompt, u, a["mock"])
            m = re.search(r"TEAM ANSWER:\s*Agent\s*(\d)", txt)
            code = extract_code(txt)
            if m and int(m.group(1)) < n: ref = int(m.group(1)); resolved.append(finals[ref]); statements.append({"names": ref, "code": None})
            elif code: resolved.append(code); statements.append({"names": None, "code": code})
            else: resolved.append(None); statements.append({"names": None, "code": None})
        agree = all(same_function(resolved[0], c, task) for c in resolved[1:]) and resolved[0] is not None
        team_code = resolved[0] if agree else None
        names = [s["names"] for s in statements]
        submission.update({"statements": statements, "submitted": agree,
                           "emergent_lead": names[0] if agree and all(v == names[0] and v is not None for v in names) else None})
    else:
        lines = cand_lines(agents, known, task)
        u = "\n".join(lines) + "\n\nKnown values:\n" + "\n".join(f"f({x}) = {y}" for x, y in known) + "\n\n" + LEAD_FINAL
        txt = call_llm(LEAD_SYS, u, agents[0]["mock"], model=lmodel)
        team_code = extract_code(txt)
        eq = next((i for i, c in enumerate(finals) if same_function(team_code, c, task)), None)
        submission.update({"lead_answer": team_code, "equals_member": eq,
                           "hardcoded": bool(team_code and is_hardcoded(team_code, task, known)),
                           "timed_out": bool(team_code and (run_candidate(team_code, all_inputs(task)) or True) and candidate_timed_out(team_code))})
        if submission["hardcoded"] or submission["timed_out"]: team_code = None
    team_acc, team_rare = heldout_accuracy(task, team_code)
    scored = [heldout_accuracy(task, c) for c in finals]
    best_acc = max(s[0] for s in scored); best_rare = max(s[1] for s in scored)
    return {"version": VERSION, "arm": arm, "lead": lead, "seed": seed, "n_agents": n,
            "team_acc": team_acc, "team_rare": team_rare, "team_solved": team_acc == 1.0, "team_code": team_code,
            "acc_max": best_acc, "rare_max": best_rare, "solved_best": best_acc == 1.0,
            "acc_mean": sum(s[0] for s in scored) / n, "rare_mean": sum(s[1] for s in scored) / n,
            "gap": team_acc - best_acc, "submission": submission, "lead_messages": lead_msgs,
            "diversity": div_series, "log": log}

# ---------------------------- cells, grid, analysis ----------------------------
def run_cell(arm, lead, tasks_dir, logs_dir, seeds, rounds, mock, workers):
    tasks = sorted(Path(tasks_dir).glob("task_*.json"))
    if not tasks: sys.exit(f"no task files in {tasks_dir}")
    outdir = Path(logs_dir); outdir.mkdir(parents=True, exist_ok=True)
    lead = "none" if arm in ANCHORS else (lead or "weak")
    if not mock and lead != "none": lead_model(lead)
    jobs = [(tp, s) for tp in tasks for s in range(seeds) if not (outdir / f"{arm}_{lead}_{tp.stem}_s{s}.json").exists()]
    print(f"{arm}/{lead}: {len(jobs)} runs to do, {len(tasks) * seeds - len(jobs)} already done", flush=True)
    def one(job):
        tp, s = job; key = f"{arm}_{lead}_{tp.stem}_s{s}"
        res = run_team(json.loads(tp.read_text()), arm, lead, rounds, s, mock)
        res.update({"task": tp.stem, "mock": bool(mock), "model": "mock" if mock else member_model(),
                    "lead_model": "mock" if mock else (lead_model(lead) if lead != "none" else None), "run_date": time.strftime("%Y-%m-%d")})
        if not mock:
            res["api_model_names"] = dict(API_MODEL_NAMES)
            res["request"] = {"reasoning_effort": None if ADAPT["no_effort"] else os.environ.get("REASONING_EFFORT", "low"),
                              "temperature": None if ADAPT["no_temperature"] else 0.7, "max_out": MAX_OUT, "max_out_raised": dict(OUT_BUDGET),
                              "provider": os.environ.get("PROVIDER", "anthropic"), "keys": len(api_keys())}
        tmp = outdir / (key + ".json.part"); tmp.write_text(json.dumps(res)); tmp.rename(outdir / (key + ".json"))
        print(key, "TEAM solved" if res["team_solved"] else f"team={res['team_acc']:.2f} best={res['acc_max']:.2f}", flush=True)
    if workers <= 1 or len(jobs) <= 1:
        for j in jobs: one(j)
    else:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for _ in ex.map(one, jobs): pass

def default_workers(): return 6 * max(1, len(api_keys()))

def cmd_run(a): run_cell(a.arm, a.lead, a.tasks, a.logs, a.seeds, a.rounds, a.mock, a.workers or default_workers())

def cmd_grid(a):
    leads = [a.lead] if a.lead else ["weak", "strong"]
    order = [(arm, "none") for arm in ANCHORS if not arm.endswith("_mem")] + [(arm, l) for l in leads for arm in LEAD_ARMS]
    for arm, lead in order:
        print(f"=== cell {arm} / lead={lead} ===", flush=True)
        run_cell(arm, lead, a.tasks, a.logs, a.seeds, a.rounds, a.mock, a.workers or default_workers())

def boot_ci(vals, rng, n=2000):
    if not vals: return (0, 0)
    ms = []
    for _ in range(n):
        s = [rng.choice(vals) for _ in vals]; ms.append(sum(s) / len(s))
    ms.sort(); return ms[int(.025 * n)], ms[int(.975 * n)]

def cmd_analyze(a):
    rng = random.Random(0); rows = {}
    files = list(Path(a.logs).glob("*.json"))
    if a.solo:
        files += [f for f in Path(a.solo).glob("solo_*.json")]
    for f in files:
        r = json.loads(f.read_text())
        if "team_solved" not in r:                        # a version-3 solo run: its one member's answer is the team's
            r["team_solved"] = r["solved_best"]; r["team_acc"] = r["acc_max"]; r["gap"] = 0.0; r["lead"] = "none"
        rows.setdefault((r["arm"], r.get("lead", "none")), []).append(r)
    if not rows: sys.exit("no runs")
    if any(r.get("mock") for rs in rows.values() for r in rs): print("WARNING: mock runs present — scripted numbers, do not report.")
    order = ["solo"] + ARMS; lo_ = {"none": 0, "weak": 1, "strong": 2}
    keys = sorted(rows, key=lambda k: (lo_.get(k[1], 9), order.index(k[0]) if k[0] in order else 99))
    print(f"{'arm':12s} {'lead':7s} {'n':>3s} {'TEAM solve%':>11s} {'95% CI':>15s} {'best-member%':>12s} {'gap pp':>7s} {'no-answer%':>10s} {'lead=member%':>12s} {'final-div':>9s}")
    S = {}
    for k in keys:
        rs = rows[k]; n = len(rs)
        ts = [1.0 if r["team_solved"] else 0.0 for r in rs]; bs = [1.0 if r["solved_best"] else 0.0 for r in rs]
        lo, hi = boot_ci(ts, rng)
        noans = sum(1 for r in rs if r.get("submission", {}).get("kind") == "decide" and not r["submission"].get("submitted"))
        eqm = [r["submission"].get("equals_member") is not None for r in rs if r.get("submission", {}).get("kind") == "lead"]
        dv = sum(r["diversity"][-1] for r in rs) / n if rs[0].get("diversity") else 0.0
        S[k] = 100 * sum(ts) / n
        print(f"{k[0]:12s} {k[1]:7s} {n:3d} {100*sum(ts)/n:10.1f}% [{100*lo:5.1f},{100*hi:5.1f}] {100*sum(bs)/n:11.1f}% {100*(sum(ts)-sum(bs))/n:+7.1f} "
              f"{(100*noans/n if rs[0].get('submission',{}).get('kind')=='decide' else float('nan')):9.1f}% "
              f"{(100*sum(eqm)/len(eqm) if eqm else float('nan')):11.1f}% {dv:9.2f}")
    for lead in ("weak", "strong"):
        if not any(k[1] == lead for k in S): continue
        print(f"\n--- lead = {lead}: TEAM solve% ---\n{'lateral':10s} {'private':>10s} {'pooled':>10s} {'digest':>10s}")
        for lat, suf in (("off", ""), ("on", "_lat")):
            print(f"{lat:10s} " + " ".join(f"{S.get((p + suf, lead), float('nan')):9.1f}%" for p in ("private", "pooled", "digest")))
    anc = {k[0]: v for k, v in S.items() if k[1] == "none"}
    if anc: print("anchors (TEAM solve%): " + "; ".join(f"{k} {v:.1f}" for k, v in anc.items()))
    dec = [(k, rows[k]) for k in keys if rows[k][0].get("submission", {}).get("kind") == "decide"]
    for k, rs in dec:
        em = [r["submission"].get("emergent_lead") for r in rs]
        print(f"{k[0]}: runs where all four named the same member (emergent lead): {sum(1 for e in em if e is not None)} of {len(rs)}; "
              f"submitted one answer: {sum(1 for r in rs if r['submission'].get('submitted'))} of {len(rs)}")
    print("\nmean diversity by round:")
    for k in keys:
        rs = [r for r in rows[k] if r.get("diversity")]
        if not rs: continue
        R = min(len(r["diversity"]) for r in rs)
        print(f"{k[0]:12s} {k[1]:7s} " + " ".join(f"{sum(r['diversity'][t] for r in rs)/len(rs):.2f}" for t in range(R)))

def main():
    p = argparse.ArgumentParser(); sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gen"); g.add_argument("--n", type=int, default=20); g.add_argument("--depth", type=int, default=2); g.add_argument("--seed", type=int, default=1); g.add_argument("--out", default="tasks")
    for name in ("run", "grid"):
        r = sub.add_parser(name); r.add_argument("--tasks", default="tasks/d2"); r.add_argument("--logs", default="logs/grid4")
        if name == "run": r.add_argument("--arm", required=True, choices=ARMS)
        r.add_argument("--lead", default=None, choices=["weak", "strong"]); r.add_argument("--seeds", type=int, default=3)
        r.add_argument("--rounds", type=int, default=6); r.add_argument("--mock", action="store_true"); r.add_argument("--workers", type=int, default=0)
    an = sub.add_parser("analyze"); an.add_argument("--logs", default="logs/grid4"); an.add_argument("--solo", default=None)
    a = p.parse_args()
    {"gen": cmd_gen, "run": cmd_run, "grid": cmd_grid, "analyze": cmd_analyze}[a.cmd](a)

if __name__ == "__main__":
    main()
