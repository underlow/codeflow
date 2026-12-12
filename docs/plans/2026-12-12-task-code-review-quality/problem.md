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

To preserve: the review stays optional; protection against dogma (fixing every
repeat regardless of cost) lives in the coordinator's decision; the developer
changes only accepted findings.

## 3. Observations

Reviews seen: libra R2d T9, T10 and the T10 correction; upmusic P30 S13b4 T01,
T03, T04, T05. All reviewers ran on Claude Opus with low effort.

Recall against independent audits (one auditor per task, exhaustive brief,
higher effort):

| Task | Audit items | Found by the flow reviewer |
| --- | --- | --- |
| T03, menu reads | 21 | 5 |
| T04, public types | 24 | 1, "everything else is clean" |
| T05, cue sheet model | 26 | 4 |

Missed in every review:

- repeats of code in other files and packages, for example `menuTracks`
  against `ListEntry.query`, a third copy of the built-in schema block (others
  in `AlbumInputs`, `ListenFields`), a FLAC builder copied from another
  package's tests;
- one rule held in several places (five `switch` statements in T05);
- visibility widened for one constant (T04);
- repeated fragments in tests (about 15 identical text edits in T05);
- existing code of the same shape is treated as a precedent, not as a repeat
  (`ModelRead` against `ModelCommand`).

Depth: reviewers made 4–9 tool calls in under a minute and say themselves that
they did not read all files. Auditors made 21–45 calls in 3–5 minutes, with a
different brief and effort.

Coordinator briefs narrowed the review: a "Focus" list of hypotheses (libra),
"do not re-report" lists and "expected because copied" (upmusic).

Coordinator behavior around the review:

- bundled its recommendations into one "accept?" question, so its own
  rejections were later passed to reviewers as the user's decisions (libra);
- skipped the fresh review of a correction (upmusic T01).

Experiment on T03 and T05, Opus low, one run each:

- A: current prompt, brief without exception lists;
- B: A plus searching by what the code does and a coverage report.

Both found the main T03 repeat that the flow review missed, and the
cross-package FLAC copy in T05. Without the exception lists, facts were lost as
well (the linter bans comments), which produced false findings. B found a few
more copies and listed what it did not check. No run found the hardest items
listed above.

Sources: upmusic T03 `c1e03255..d815b0f3`, T04 `60681956..ddd1357c`, T05
`8f720bcb..4976f8c4`; libra T9 `89620baa..d57d889b`, T10 `fb183cb3..c2ad0ce8`.
Reviewer reports are in the Claude transcripts of those projects; audit and
experiment reports are in the codeflow session
`1963989e-3435-4421-b4e2-a8f42edf45a1` under `subagents/`.

Limits of this evidence:

- few tasks, one run per variant;
- the audit lists are unverified; on T05 visibility the auditor and a
  reviewer contradict each other;
- variant B was written after seeing the misses and tested on the same tasks.

Hypotheses, not shown: insufficient depth (effort or instructions); no method
for finding code that does the same job under another name; briefs that exempt
areas.

## 4. Desired result

Review of agent-written code finds a meaningful share of real problems,
measured on tasks the prompt was not written against. Changes to the review are
accepted by measurement, not by the latest misses.

## 5. Scope

Included:

- a set of 6–8 Codex tasks from libra and upmusic with verified reference
  findings, part held out from prompt design;
- 2–3 runs per variant;
- variants: prompt, model and effort, rules for the coordinator's brief, and
  mechanical clone detection given to the reviewer.

Excluded: the whole-change review and the other reviewers.

## 7. Open questions

- Who verifies the reference findings: the coordinator against the code, the
  user, or both?
- What share of found problems is enough?
- Do the coordinator problems (one bundled "accept?" question, skipped
  correction review) belong here or in a separate flow?
- Budget: about 8 tasks × 3 runs × number of variants.

## 8. Agreement

Recorded for discussion at the user's request, 2026-12-12. Not yet confirmed;
open questions above remain.
