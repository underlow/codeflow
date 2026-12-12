# Plan: task code review quality

Contract: [problem.md](problem.md). More items are added from the results of
item 1.

## 1. Find out why the review misses most problems and design a solution

Done: the experiments in problem.md §3 led to the prompt in §2. Input: the
observations in problem.md §3.

Seen in the 12 experiment runs, per missed item:

- the file was not opened: reviewers pick files from `git diff --stat` and skip
  those whose change looks like access levels only (T04 `PlaylistCommands`,
  `LyricsOperations`);
- the file was read but the repeat was not searched for: searches cover only
  what already looked suspicious, never every new piece of code (T05 third copy
  of the built-in schema block);
- seen and not reported: about 15 identical text edits in tests that three runs
  read in full (T05);
- the task prescribed the shape and the reviewer did not question it (T04
  `public struct PlaylistCommands` was in a diff one run read).

## 2. Accepted changes

From problem.md §5, first list. Commit `ba11aba` did these: `review-task-code.md`
replaced, the task code reviewer without `reviewer.md`, acceptance by meaning,
a review that did not read touched files sent back, a brief without the
coordinator's conclusions. This plan replaces the last two with the brief rule
in `coordinator.md` below and widens the condition for opening the code.

The rest of problem.md §5 is two tasks: 2.1, one brief rule for every agent;
2.2, the review process around the task code review. 2.1 comes first. The
writing rules below apply to both.

### Writing the prompt and rule texts

A prompt is read by an agent that has only the prompt and its brief. A rule in
`references/` is read by a coordinator that has not seen this plan or its
discussion. Therefore:

- a rule states its goal and a few principles; it does not try to cover every
  case. Where the rules do not say what to do, the coordinator asks the user,
  as `coordinator.md` already says;
- no references to this plan, problem.md, findings.md, the experiment, prompt
  variants, the projects and tasks it used, or commits;
- no new terms, labels, or abbreviations; use the words the flow files already
  use. When a prompt needs a word with a special meaning, such as new and older
  findings, define it in plain words where the prompt first uses it;
- a prompt says what the agent does and what it reports; it does not explain
  the flow, the coordinator's decisions, or why a rule exists;
- no rule written to prevent one specific past miss;
- every sentence states a task, a rule, or a fact; no filler; each text as
  short as a reader without context can still follow;
- a document for one use holds everything that use needs and does not send
  the reader to documents of other uses. A rule shared by several uses may be
  repeated in their documents; within one use each rule is written once. A
  prompt stands alone and may repeat what its agent needs;
- after writing each text, read it as its reader would, an agent with only the
  prompt and brief or a coordinator with only the flow files, and answer in the
  report: "Without the context of this discussion, would I understand what I
  must do?" A word that makes sense only from this discussion is a defect; fix
  it before committing.

### Task 2.1: one brief rule for every agent

Result: the coordinator briefs every agent by one rule, problem.md §5, first
list; each prompt links the role file its agent needs. Independent of 2.2.

`references/coordinator.md`:

- "Assigning work": the list of what each agent gets is replaced with: "Give
  each agent its prompt from [phases.md](phases.md#detailed-prompts) and what
  its work needs: the checkout, what to work on (the task, the commits or
  document under review, the findings sent for correction), facts about the
  checkout it cannot see (unrelated user changes, whether running checks is
  safe), and links to the agreed documents and project rules. Give it nothing
  its work does not need, including your own conclusions, places to check, or
  suspected problems."
- "Accepting work and findings": "when a finding contradicts what you know"
  becomes "when what you are told contradicts what you know".
- "Writing for someone without your context", the paragraph "To an agent":
  replaced with "To an agent: brief it as [Assigning work](#assigning-work)
  says."

`claude/SKILL.md` and `codex/SKILL.md`: the sentence "Give each agent the exact
checkout, relevant contract, task, and file boundaries." removed.

`references/review.md`, "Assignment": whole section replaced: "Brief each
reviewer as [coordinator.md](coordinator.md#assigning-work) says, with any
selected aspect file."

Prompts, a first line linking the role file and nothing else changed:

- `implement.md`, `fix.md`, `fix-bug.md`: "Follow
  [developer.md](../references/developer.md)."
- `review-change.md`, `review-plan.md`, `review-problem.md`,
  `review-specification.md`, `review-simplification.md`: "Follow
  [reviewer.md](../references/reviewer.md)."

Checks with `grep`: `coordinator.md` and `review.md` no longer list role files
to give; each of the eight prompts links its role file; `review-task-code`
does not link `reviewer.md`.

### Task 2.2: the review process

Result: the review process in problem.md §5, "The review process around it":
the prompts below and the rule changes under "Task 2.2 changes by file".

#### review-task-code.md

````markdown
Review the code of one completed task for anything that will make it hard to
read, verify, or change for the next person who maintains it. Bugs, behavior,
and test coverage are out of scope.

The change is the commits from the task's base to its current commit. Read
every file it touches in full. Code in those files is in scope whether or not
this task wrote it. Do not change files, commit, or launch agents.

For each function, type, test helper, or block of logic in those files, say
what it does, then search the repository for code that does the same job, by
behavior and not only by name, in production code and tests. Report code that
repeats it, and code that does the same job differently from it.

Also look for:

- code that does nothing or exists only for tests;
- a function or type doing several jobs, or switched between modes by a flag;
- types, members, or files that are more visible than their users need or sit
  in the wrong place;
- one rule or fact held in several places;
- names and values that do not say what they mean;
- tests whose checks cannot fail or whose failures mislead.

List every problem with `file:line` for each place involved, what is wrong, and
what to change. Mark it new when this task added or changed one of its places,
otherwise older. Do not leave out problems as minor; someone else decides what
to fix. If there is a reason to keep the code as it is, give it. Verify each
claim against the code; leave out pure taste. Order by harm.

End with the files you read in full, what you searched for, and what you did
not get to.
````

#### review-correction.md (new)

````markdown
Review a correction made after a code review. Check that the
findings are resolved, that nothing new is wrong, and that behavior is
unchanged.

You are given the findings sent for correction, each with an ID, its places,
and its required outcome; the commit before the correction; and the current
commit. The correction is the commits between them. Read every file it touches
in full. Do not change files, commit, or launch agents.

For each function, type, or block of logic the correction added or changed,
search the repository for code that does the same job, by behavior and not
only by name.

Report, with `file:line` for each place:

1. Each finding's ID and whether it is resolved, partly resolved, or not
   resolved, and what remains to change.
2. Each place where behavior differs from the commit before the correction.
3. Each new problem in code the correction added or changed that makes it
   hard to read, verify, or change: what is wrong and what to change.

Verify each claim against the code. End with the files you read in full and
what you did not get to.
````

#### review-change-code.md (new)

````markdown
Review the code of a complete change, or the part of it named in your
assignment, for anything that will make it hard to read, verify, or change for
the next person who maintains it. Bugs, behavior, and test coverage are out of
scope.

The change is the commits from its base to its current commit. Read every file
in your part that the change touches, in full. Code in those files is in scope
whether or not the change wrote it. Search the whole repository, not only your
part. Do not change files, commit, or launch agents.

For each function, type, test helper, or block of logic in those files, say
what it does, then search the repository for code that does the same job, by
behavior and not only by name, in production code and tests. Report code that
repeats it, and code that does the same job differently from it.

Also look for:

- code that does nothing or exists only for tests;
- a function or type doing several jobs, or switched between modes by a flag;
- types, members, or files that are more visible than their users need or sit
  in the wrong place;
- one rule or fact held in several places;
- names and values that do not say what they mean;
- tests whose checks cannot fail or whose failures mislead.

List every problem with `file:line` for each place involved, what is wrong, and
what to change. Mark it new when the change added or changed one of its places,
otherwise older. Do not leave out problems as minor; someone else decides what
to fix. If there is a reason to keep the code as it is, give it. Verify each
claim against the code; leave out pure taste. Order by harm.

End with the files you read in full, what you searched for, and what you did
not get to.
````

#### task-code-review.md (new, in `references/`)

````markdown
# Task code review

The goal: what makes a task's code hard to read, verify, or change is found and
fixed while the task is fresh, without spending the user's time on details and
without loops.

When the user chose a task code reviewer, a fresh reviewer runs
`review-task-code` on each completed task, and on the bug fix in a `bugfix`,
before you accept it. The reviewer marks each finding new, when the task added
or changed one of its places, or older.

Fix a new finding when the code becomes simpler to read or change. Bring the
user the findings that need a decision about direction.

The task's developer corrects the accepted findings with the task's own prompt;
if that developer is no longer available, a fresh one does. Give each finding an ID,
its places, and the required outcome. A fresh reviewer then runs
`review-correction`. One correction runs without the user; bring what its
review leaves to the user.

Do not weigh older findings. Write one item with `Type: research` in
`docs/backlog/` listing them with their places and naming the task and the
review. Record them even though the backlog skill does not otherwise record
unrequested improvements.
````

#### change-code-review.md (new, in `references/`)

````markdown
# Code review of the whole change

The goal: what makes the change's code hard to read, verify, or change is found
and fixed before delivery, without spending the user's time on details and
without loops.

When no task code review ran on the change, a separate reviewer runs
`review-change-code` once, in the first round of the whole-change review.
Divide it by subsystem when the change is too large for one reviewer, and name
each reviewer's part. The reviewer marks each finding new, when the change
added or changed one of its places, or older.

Fix a new finding when the code becomes simpler to read or change. Bring the
user the findings that need a decision about direction.

A fixer corrects the accepted findings with `fix`. Give each finding an ID, its
places, and the required outcome. A fresh reviewer then runs
`review-correction`. One correction runs without the user; bring what its
review leaves to the user.

Do not weigh older findings. Write one item with `Type: research` in
`docs/backlog/` listing them with their places and naming the review. Record
them even though the backlog skill does not otherwise record unrequested
improvements.
````

#### Task 2.2 changes by file

`references/review.md`:

- "Independent review", first paragraph: replace "When no task code reviewer
  ran, also give the code-quality reviewer `review-task-code`." with: "When no
  task code review ran on the change, also run the code review of the whole
  change as [change-code-review.md](change-code-review.md) says."
- Section "Task code review" removed.

`claude/SKILL.md` and `codex/SKILL.md`: "Read the [review guide](...) before
assigning a reviewer." becomes "Before assigning a reviewer, read the guide for
that review: [review.md](references/review.md) for the whole-change and
document reviews, [task-code-review.md](references/task-code-review.md) for the
task code review."

`references/coordinator.md`:

- "Accepting work and findings": "Weigh review findings as described in
  [review.md](review.md#findings)." becomes "Weigh review findings as the guide
  for that review says."
- "Choosing a model": the link for the task code reviewer goes to
  [task-code-review.md](task-code-review.md).

`references/phases.md`:

- "Detailed prompts" table:
  - `review-task-code` row: "after each task, and after the bug fix in a
    `bugfix`, when the user chose a task code reviewer".
  - New Implementation row: `review-correction` after a correction of task code
    review or whole-change code review findings, reviewer.
  - New Whole-change review row: `review-change-code` when no task code review
    ran on the change, reviewer.
  - Row "Correct findings | `fix`": the first cell becomes "Correct whole-change
    review findings".
- "Implementation": "When the user chose a task code reviewer, run it on each
  completed task before accepting the task, as described in [...]." becomes
  "When the user chose a task code reviewer, follow
  [task-code-review.md](task-code-review.md) before accepting the task."
- The sentence after the table, "Assign reviewers as described in
  [review.md](review.md).", removed.

`references/execution.md`, "Plan directory" commit points: add "a backlog item
for older review findings, with the task or review it came from".

Unchanged: `developer.md`, `reviewer.md`, `aspects/*`.

### Verification after both tasks

A fresh reviewer with only the flow files walks `feature`, `small`, and
`bugfix`, each with and without a task code reviewer chosen. For each step it
names the governing sentence and reports a step two rules contradict, an agent
missing an input or given something its work does not need, or a step no goal
or principle settles where the coordinator would not know to ask the user.

Checks with `grep`:

- `review-task-code` is no longer given to the code-quality reviewer;
- `review-correction` and `review-change-code` do not link `reviewer.md`;
- every prompt named in `review.md`, `task-code-review.md`, or
  `change-code-review.md` has a row in the `phases.md` table;
- `task-code-review.md` and `change-code-review.md` do not link `review.md`;
- no rule ties `fix` to task code review findings;
- no prompt or rule text refers to this plan, the experiment, prompt variants,
  or the projects and tasks it used.

## Outcome

Delivered, 2026-12-12: the first changes of problem.md §5. Commits:

- `ba11aba`: the task code review prompt replaced; acceptance by meaning.
- 2.1, one brief rule for every agent: `899de77`, `c466b38`, `fe28455`.
- 2.2, the review process: `549b312`, `c59cb0a`, `cd4b9ee`. Each code review
  has its own coordinator guide (`references/task-code-review.md`,
  `references/change-code-review.md`); new prompts `review-correction` and
  `review-change-code`; older findings go to the backlog.

Verification: a task code review of each task and a correction review of each
correction, all findings resolved or recorded; the plan's grep checks pass; a
fresh reviewer walked all three profiles with and without a task code reviewer
and found no contradiction in the new rules and no step where the coordinator
would not know to ask. No live flow has run on the new rules yet.

Not reached: problem.md §4. The review still misses about 40% of the reference
items; the research continues in `docs/backlog/2026-12-12-task-code-review-misses.md`.
The user decided to skip the whole-change review of this change. Older
findings: `docs/backlog/2026-12-12-flow-repeated-rules.md`,
`docs/backlog/2026-12-12-flow-walkthrough-gaps.md`; the planning lesson:
`docs/backlog/2026-12-12-flow-plan-task-as-result.md`.
