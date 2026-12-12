# Task code review finds little

## 1. Request

User, 2026-12-12: the optional review after each developer task
(`skills/flow/shared/prompts/review-task-code.md`) finds little, especially
repeats of code that lives in other files. Record the findings and problems
gathered in the discussion that introduced and revised this review.

## 2. Current behavior

The task code reviewer is optional and chosen with the model presets at flow
start (since `f46dba0`). Its prompt changed three times:

- `f46dba0`: a colleague helping the developer; skip marginal improvements.
- `639bedf`: the coordinator gives no list of places to check; search for an
  existing helper before proposing one.
- `cf9d082`: report every instance; the coordinator weighs each finding.

The reviewer also gets `reviewer.md`, the general reviewer role; the prompt
overrides its report format.

`coordinator.md` ("Accepting work and findings") tells the coordinator to
check every agent's work itself against the task, requirements, and design.

To preserve: the review stays optional; protection against dogma (fixing every
repeat regardless of cost) lives in the coordinator's decision; the developer
changes only accepted findings.

## 3. Observations

Reviews seen: libra R2d T9, T10 and the T10 correction; upmusic P30 S13b4 T01,
T03, T04, T05. All reviewers ran on Claude Opus with low effort. Independent
audits (one per task, exhaustive brief, default effort) found 21 (T03), 24
(T04) and 26 (T05) items; the flow reviews found 5, 1 and 4 of them.

The flow reviews missed repeats of code in other files and packages, one rule
held in several places, visibility widened for one constant, and repeated
fragments in tests. They treated existing code of the same shape as a
precedent, not as a repeat.

The prompt itself:

- several rules were added after specific misses ("ported is no excuse", most
  of the 11-item list of bad-code kinds);
- it passes on the coordinator's decision criteria and the structure of flow;
- `reviewer.md` is mostly unrelated to this review;
- it states no goal and no method for finding code that does the same job
  under another name, and does not ask what the reviewer did not read.

The coordinator:

- narrowed the review with its own conclusions as "do not report" lists
  (upmusic T04, T05) and a list of hypotheses (libra), although `review.md`
  forbids it;
- accepted a review that said it had not read all touched files (upmusic T04);
- read code itself instead of judging the result against the task and plan;
- bundled its recommendations into one "accept?" question, so its own
  rejections were later passed to reviewers as the user's decisions (libra);
- skipped the fresh review of a correction (upmusic T01).

Experiment on T03, T04, T05, Opus, clean brief (checkout, commits, task,
project rules), no `reviewer.md`. Items of the audit found, one number per run:

| Task | Flow review | C, low | D, low | E, low | D, medium | E, medium | F, medium |
| --- | --- | --- | --- | --- | --- | --- | --- |
| T03 (21) | 5 | 8, 8 | 13, 10 | 8 | 15, 14 | 13 | 16 |
| T04 (24) | 1 | 7, 7 | 10, 8 | 6 | 14, 12 | 10 | 16 |
| T05 (25) | 4 | 5, 10 | 9, 10 | 5 | 14, 12 | 7 | 12 |
| Share | | 32% | 43% | 27% | 58% | 43% | 63% |

The prompts are in [experiment/](experiment/): C is a rewrite with a section on
repeats; D is C plus a short list of problem kinds; E is goal, scope and report
only; F is E plus a search for code doing the same job, applied to all code in
the touched files, and a short list.

Low runs took 4–9 tool calls and under a minute, the same as the flow reviews.
Medium runs took 15–45 tool calls and 2–4 minutes. Effort does not replace the
prompt: without the search and the list (E) the review loses about 15 points at
both levels.

Still missed by every run: about 15 identical text edits in tests (T05). F was
the first to find the field classification repeated in five switches (T05).

Held-out tasks, one run each at medium, hits against the reference (§7a):

| Task (reference items) | D | F |
| --- | --- | --- |
| upmusic T01 (38) | 16 | 21 |
| upmusic T02 (24) | 11 | 16 |
| libra T9 (13) | 8 | 7 |
| libra T10 (20) | 13 | 10 |
| Total (95) | 48 (51%) | 54 (57%) |
| False findings | 5 | 3 |

F missed in libra T10 the long setup helper and its mode flag, the kind F's
list dropped from D's.

Limits: on T03–T05 I matched findings to the audit lists myself and counted
some partial matches; the audit lists are unverified (T05 item 26, on visibility, was
disproved and is excluded); the prompt was written on the same tasks; findings
outside the audit lists were not counted.

Sources: upmusic T03 `c1e03255..d815b0f3`, T04 `60681956..ddd1357c`, T05
`8f720bcb..4976f8c4`; libra T9 `89620baa..d57d889b`, T10 `fb183cb3..c2ad0ce8`.
B ([experiment/](experiment/)) is the current prompt plus a search by behavior
and a coverage report. Reports: audits and medium runs in the codeflow session `1963989e-3435-4421-b4e2-a8f42edf45a1`,
C and D low runs in `9ece2b6a-fb55-4538-9e2e-2078f0094598`, under `subagents/`.

## 4. Desired result

The task code review finds a meaningful share of real problems in
agent-written code, and the coordinator judges its result instead of redoing
or narrowing it.

Not reached. The best variants find about 60% of the reference items at medium
effort, against about 10% for the flow reviews.

## 5. Scope

First changes, already supported by the experiment:

- replace `review-task-code.md` with the prompt in plan.md §2;
- the task code reviewer no longer gets `reviewer.md`; the prompt states what
  it needs from it;
- the coordinator accepts work by meaning in the whole flow: does the result do
  what the task asks within the plan, is the report complete, do findings agree
  with the feature's decisions, which go to the user. It opens code only when a
  finding or a developer's report contradicts what it knows and the decision
  depends on it. A developer may dispute a finding with evidence;
- the coordinator gives every agent what its work needs: the checkout, what to
  work on, and links to agreed documents and project rules; nothing its work
  does not need, including the coordinator's own conclusions. A prompt links
  to the role file its agent needs.

The review process around it. The rules state the goal and a few principles;
where they do not say what to do, the coordinator asks the user.

- Goal: what makes a task's code hard to read, verify, or change is found and
  fixed while the task is fresh, without spending the user's time on details
  and without loops.
- The task code review runs after each task, and after the bug fix in a
  `bugfix`. It covers all code in the touched files and marks each finding new,
  when the task added or changed one of its places, or older.
- Older findings go to `docs/backlog/` without weighing, one item per review.
- The task's developer corrects accepted new findings with the task's own
  prompt; `fix` stays for corrections after the whole-change review.
- A fresh reviewer checks the correction with its own prompt: the findings are
  resolved, nothing new is wrong, behavior is unchanged.
- One correction round runs without the user; what remains goes to the user.
- When no task code review ran on the change, a separate reviewer with its own
  prompt reviews the code of the whole change, once. The code-quality reviewer
  no longer gets `review-task-code`. A fixer corrects its accepted new findings
  with `fix`, and the correction is checked and limited as for a task.
- Each of these two reviews has its own guide for the coordinator, read only
  when that review runs; neither sends the coordinator to the whole-change
  review guide.

These do not solve the problem. Finding the rest stays in scope.

Excluded: other changes to the existing whole-change, simplification, and
document review prompts, except a link to the role file.

## 7. Open questions

- Why the remaining items are missed and what would find them. Unchecked
  ideas: the reviewer skips files it judges trivial; one reviewer cannot cover
  a large task; repeats inside tests and copies under other names need a
  different search; mechanical clone detection.
- How many runs per variant are enough to tell variants apart.

## 7a. Measurement

T03, T04 and T05 are used to design the prompt. Variants are compared on held-out
tasks the prompt is not tuned on: upmusic S13b4 T01 `a2ddc18b..131b1dcb` and
T02 `fdb0e9c8..c1e03255`, libra R2d T9 `89620baa..d57d889b` and T10
`fb183cb3..c2ad0ce8`.

The reference list of each held-out task comes from two independent audits,
merged and checked item by item against the code by a separate agent. Findings
of later runs that are not in the reference are checked the same way and, when
they hold, added to it; variants are compared on the grown reference. Audits
and references are in [experiment/holdout/](experiment/holdout/).

Scoring: a finding that matches a kept reference item is a hit; one that
matches a rejected item counts neither way, because the checkers differ in
strictness (6 of 43 rejected for T01, 20 of 33 for T9); any other finding is
checked, then added to the reference or counted as a false finding.

## 8. Agreement

Decided by the user, 2026-12-12: the coordinator accepts by meaning in the
whole flow; the task code reviewer does not get `reviewer.md`; no high-effort
runs; variant D is the base, not the solution; the held-out tasks and the way
their reference is built (§7a). Decided by the user, 2026-12-12, after walking
the whole review process (findings.md): the review process in §5, written as a
goal and principles, with the coordinator asking the user where they do not
say what to do. Details decided along the way: a backlog item is a research
item listing the older findings with their places and the review they came
from. Decided by the user, 2026-12-12, after the plan review: the brief rule
above, with each prompt linking its role file, which extends the scope to eight
existing prompts. Decided by the user, 2026-12-12, after the task code review of task 2.2: each
review has its own guide for the coordinator; the whole-change code review is
corrected by a fixer with `fix` and checked with the correction review; a
document for one use may repeat a rule shared with other uses. Document
confirmed by the user, 2026-12-12.
