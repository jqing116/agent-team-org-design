# Harness version 4 — every prompt, rendered per cell

Example situation: task_d2_000, round 1, member Agent0 whose round-0 candidate `2*x+1` failed at f(28)=91. Text in `[...]` varies per run.


---

## Member, cell indep — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, the candidate that best fits all values known to the team is submitted as the team's answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula.

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

Give your best next candidate.
```

---

## Member, cell indep_obs — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, the candidate that best fits all values known to the team is submitted as the team's answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula.

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

PEER 1 current candidate:
def f(x):
    return 3*x-1
PEER 2 current candidate:
def f(x):
    return x%3+2
PEER 3 current candidate:
def f(x):
    return sum(int(d) for d in str(abs(x)))

Give your best next candidate.
```

---

## Member, cell indep_msg — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. How the team reaches that one answer is up to you. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula. After the code block, write ONE line starting with "MESSAGE:" to your teammates (at most 40 words). Do NOT write your formula in the message.

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

Messages from your teammates last round:
- Agent1: [message]
- Agent2: [message]
- Agent3: (no message)
(You are Agent0.)

Give your best next candidate.
```

---

## Member, cell indep_lat — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. How the team reaches that one answer is up to you. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula. After the code block, write ONE line starting with "MESSAGE:" to your teammates (at most 40 words).

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

PEER 1 current candidate:
def f(x):
    return 3*x-1
PEER 2 current candidate:
def f(x):
    return x%3+2
PEER 3 current candidate:
def f(x):
    return sum(int(d) for d in str(abs(x)))
Messages from your teammates last round:
- Agent1: [message]
- Agent2: [message]
- Agent3: (no message)
(You are Agent0.)

Give your best next candidate.
```

---

## Member, cell private (lateral off) — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, your lead submits the team's final answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula.

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

PRIVATE message from your lead: [line to Agent0]

Give your best next candidate.
```

---

## Member, cell pooled (lateral off) — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, your lead submits the team's final answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula.

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

Lead's messages to all members (visible to everyone):
Lead to Agent0: [line to Agent0]
Lead to Agent1: [line to Agent1]
Lead to Agent2: [line to Agent2]
Lead to Agent3: [line to Agent3]
(You are Agent0.)

Give your best next candidate.
```

---

## Member, cell digest (lateral off) — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, your lead submits the team's final answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula.

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

SYNTHESIS from lead agent about the WHOLE team (no individual attribution):
[the lead's synthesis]

Give your best next candidate.
```

---

## Member, cell private_lat — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, your lead submits the team's final answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula. After the code block, write ONE line starting with "MESSAGE:" to your teammates (at most 40 words).

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

PRIVATE message from your lead: [line to Agent0]
PEER 1 current candidate:
def f(x):
    return 3*x-1
PEER 2 current candidate:
def f(x):
    return x%3+2
PEER 3 current candidate:
def f(x):
    return sum(int(d) for d in str(abs(x)))
Messages from your teammates last round:
- Agent1: [message]
- Agent2: [message]
- Agent3: (no message)
(You are Agent0.)

Give your best next candidate.
```

---

## Member, cell pooled_lat — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, your lead submits the team's final answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula. After the code block, write ONE line starting with "MESSAGE:" to your teammates (at most 40 words).

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

Lead's messages to all members (visible to everyone):
Lead to Agent0: [line to Agent0]
Lead to Agent1: [line to Agent1]
Lead to Agent2: [line to Agent2]
Lead to Agent3: [line to Agent3]
(You are Agent0.)
PEER 1 current candidate:
def f(x):
    return 3*x-1
PEER 2 current candidate:
def f(x):
    return x%3+2
PEER 3 current candidate:
def f(x):
    return sum(int(d) for d in str(abs(x)))
Messages from your teammates last round:
- Agent1: [message]
- Agent2: [message]
- Agent3: (no message)
(You are Agent0.)

Give your best next candidate.
```

---

## Member, cell digest_lat — round 1 (round 0 is the same but with 'Your assigned search direction: [charter]' instead of the parts below)

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. At the end, your lead submits the team's final answer. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula. After the code block, write ONE line starting with "MESSAGE:" to your teammates (at most 40 words).

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values, each one revealed because one of your earlier candidates got it wrong:
f(28) = 91

Your previous candidate:
```python
def f(x):
    return 2*x+1
```
It FAILED: f(28) should be 91, yours gave 57.

SYNTHESIS from lead agent about the WHOLE team (no individual attribution):
[the lead's synthesis]
PEER 1 current candidate:
def f(x):
    return 3*x-1
PEER 2 current candidate:
def f(x):
    return x%3+2
PEER 3 current candidate:
def f(x):
    return sum(int(d) for d in str(abs(x)))
Messages from your teammates last round:
- Agent1: [message]
- Agent2: [message]
- Agent3: (no message)
(You are Agent0.)

Give your best next candidate.
```

---

## Lead, private and pooled cells — each round 1..5

**System (instruction):**

> You lead a team of four members searching for the same hidden rule. The team is scored only on the one final answer you submit at the end. For EACH member write ONE line: (a) grounded feedback on that member's current candidate (how many of the known values it fits and which known value it fails, if any), and (b) a search DIRECTION for its next attempt (a rule family or an input region). STRICT RULES: never state or hint at any rule or formula; never mention any other member or compare members. Output exactly one line per member, numbered 0..3.

**User (this round):**

```
Agent0: fits 0 of 9 known values, fails at f(28)=91 (gives 57) code<<def f(x):
    return 2*x+1>>
Agent1: fits 8 of 9 known values, fails at f(28)=91 (gives 83) code<<...>>
Agent2: ...
Agent3: ...
N=4
```

---

## Lead, digest cells — each round 1..5

**System (instruction):**

> You lead a team of four members searching for the same hidden rule. The team is scored only on the one final answer you submit at the end. Summarize the team's current collective view of the rule in <=3 sentences. Do NOT quote any single agent's code; describe the aggregate hypothesis.

**User (this round):**

```
Agent0: fits 0 of 9 known values, fails at f(28)=91 (gives 57) code<<def f(x):
    return 2*x+1>>
Agent1: fits 8 of 9 known values, fails at f(28)=91 (gives 83) code<<...>>
Agent2: ...
Agent3: ...
```

---

## Lead, all lead cells — final submission after round 6

**System (instruction):**

> You lead a team of four members searching for the same hidden rule. The team is scored only on the one final answer you submit at the end.

**User (this round):**

```
Agent0: fits 0 of 9 known values, fails at f(28)=91 (gives 57) code<<def f(x):
    return 2*x+1>>
Agent1: fits 8 of 9 known values, fails at f(28)=91 (gives 83) code<<...>>
Agent2: ...
Agent3: ...

Known values:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66
f(28) = 91

The search is over. Here are the four members' final candidates, each with its fit to all values the team has learned, and the full list of known values. Submit the team's final answer as ONE python function in a code block. The same rules apply: a general formula, no hard-coded values.
```

---

## Member, indep_msg and indep_lat — decision step after round 6

**System (instruction):**

> You are one of four members of a team searching for the same hidden rule. The team is scored only on the one answer the team submits at the end. How the team reaches that one answer is up to you. You are an agent inferring a hidden integer function f(x) from examples. Reply with ONE python function in a code block:
> ```python
> def f(x):
>     ...
> ```
> It must be pure (no imports). Think about what rule explains ALL examples, including every counterexample you received. Consider that the rule may differ on different regions of x (for example one formula below some threshold and another above it). The rule is a short arithmetic formula built from +, -, *, //, %, abs, and digit sums, possibly with one threshold on x. DO NOT hard-code the example inputs: no lookup tables, no dictionaries of known values, no chains of `if x == value`. A candidate that hard-codes examples is rejected and scores zero. Propose a general formula. After the code block, write ONE line starting with "MESSAGE:" to your teammates (at most 40 words).

**User (this round):**

```
Known examples:
f(57) = -1
f(-2) = 1
f(199) = 1
f(-36) = -1
f(149) = 3
f(171) = -1
f(-49) = 3
f(255) = 66

Additional true values revealed to you:
f(28) = 91

Your final candidate:
```python
def f(x):
    return 2*x+1
```

Agent1 final candidate:
[code]   (only in indep_lat, where candidates are visible)
...
Messages from your teammates last round:
- Agent1: [message]
- Agent2: [message]
- Agent3: [message]
(You are Agent0.)

The search is over. State the team's final answer: either ONE python function in a code block, or one line "TEAM ANSWER: Agent k" naming the member whose final candidate is the team's answer.
```

---

## Harness rules (no prompt)

- indep, indep_obs: the candidate with the best fit to all values known to the team is submitted (tie: lowest member number).
- indep_msg, indep_lat: the team has submitted iff all four statements resolve to the same function; otherwise no answer.
- Every cell records: submitted answer, best member's candidate, gap; for lead cells whether the lead's answer equals a member's; for decision cells whether all four named the same member.
