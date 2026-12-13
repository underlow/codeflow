# The task code reviewer does not read the files it must read

Draft, not confirmed.

## 1. Request

User, 2026-12-13: the task code reviewer in upmusic did not read the touched
files in full; this looks like a systemic problem; open a separate flow for it.
Also proofread the flow prompts and rules for text the reader does not need,
such as a coordinator brief that told the developer "it links your role file
…/developer.md".

## 2. Current behavior

`skills/flow/shared/prompts/review-task-code.md` says: "Read every file it
touches in full." It ends with: "End with the files you read in full, what you
searched for, and what you did not get to."

The user picks the task code reviewer's preset at flow start; the presets
include low and medium effort (`references/models.md`).

The coordinator accepts work by its meaning, including whether the report is
complete (`references/coordinator.md`, "Accepting work and findings").

## 3. Observations

upmusic, flow `docs/plans/2026-12-12-p30-s13b4-commands`, task T08, commit
`45ecd3f5` (base `e33d5c3f`): 17 files, about 5,600 changed lines. Task code
reviewer `claude opus low`. Transcript: upmusic session
`203c277a-bc9c-4c0c-b9a0-087614fc981a`, `subagents/agent-a57cc886253f012e0`.

| Pass | What the reviewer read | Findings (new / older) |
| --- | --- | --- |
| 1 | 2 files in full, the rest by diff; unread files listed under "Not reached" | 12 (11 / 1) |
| 2, after the coordinator asked to read 14 files in full | 6 files still read in part | 14 (9 / 4) |
| 3, after "every line, no partial reads" | all 17 files | 10 (3 / 8) |
| Total | | 36 (23 / 13) |

Asked why, the reviewer said it judged the diffs enough; budget was not the
limit and it understood the instruction. It did not report the gap as a
problem, only listed it at the end.

Earlier, in the experiment of
[the previous flow](../completed/2026-12-12-task-code-review-quality/plan.md)
(§1), the most common miss was a file not opened because its change looked
trivial. Low-effort runs there took 4–9 tool calls, medium runs 15–45.

The coordinator's brief for this review also held its own conclusions and
instructions not to report ("skip it", "do not report them"), a restated role
rule ("Read only; do not change files"), and "it links your role file if any".

### Second problem: the coordinator puts its own conclusions into briefs

The coordinator knows the rule (`references/coordinator.md`, "Assigning
work": give an agent nothing its work does not need, including your own
conclusions, places to check, or suspected problems) and still breaks it.
Its own explanation, quoted by the user on 2026-12-13:

> Правило я прочитал в начале сессии и знал его. Но когда писал брифы, я
> сверял их не с правилом, а со своим представлением о хорошем результате.
> Например, про baseline я уже убедился сам и решил избавить ревьюера от
> лишней работы. В исправлениях я уже знал, как, по-моему, должно выглядеть
> каждое, и вписал это, чтобы Codex сделал именно так.
>
> Агенту я не доверил прийти к выводу самостоятельно. Это и есть то, что
> правило запрещает: агент получает мой вывод вместо своей независимой
> проверки. Перед отправкой я ни разу не перечитал бриф и не спросил себя,
> есть ли в нём что-то, кроме задачи, мест и требуемого результата.

Another example. `coordinator.md` says: "The prompt links the role file its
agent needs; do not give role files yourself." The rule is addressed to the
coordinator; the coordinator retold it to the agent in the brief ("it links
your role file …"). Each next brief was copied from the previous one, so the
line spread. The coordinator's explanation:

> В coordinator.md есть фраза: «The prompt links the role file its agent
> needs; do not give role files yourself». Это правило для меня: не
> передавать агенту файл роли. Я пересказал его самому агенту в скобках.
> Потом каждое новое задание я писал по образцу предыдущего, не
> перечитывая, и приписка переходила из задания в задание.
>
> Правило говорит, что про файл роли заботится сам prompt, а мне его
> трогать не надо. Я файл не передал, но вставил в задание напоминание о
> нём. По смыслу это то самое, что правило запрещает.

In correction briefs the coordinator added its own required outcome to review
findings, and the code got worse (upmusic P30 S13b4, audited 2026-12-13):

- T08 F2: the reviewer offered "inline everywhere, or one shared way"; the
  brief required "build it once per call site group". Two correction rounds
  followed; the result holds an optional source set before the `switch` for
  every request, and is less clear than the original one-line helper.
- T11 D3: the brief required "one property name, no alias property"; the fix
  added `let root = temporary.root` to 21 tests.
- T10 F8: the reviewer offered "one path, or make the reason visible in
  names"; the brief picked one path, and an ordering test then passed only by
  chance. The coordinator later wrote "my F8 instruction was wrong".

User's proposed direction, not yet agreed: replace that sentence with
something like "the prompt holds everything the agent needs; add something
yourself only if it became important after development started".

## 4. Hypotheses, unchecked

1. Low effort: the reviewer saves work, and reading whole files is the most
   expensive part.
2. The prompt offers an exit: "what you did not get to" reads as an acceptable
   outcome, not as unfinished work.
3. Size: one reviewer in one pass cannot cover a task this large.

A single medium-effort run of the same review on T08 was proposed to tell
hypothesis 1 from 2 and 3; the user declined it on 2026-12-13.

## 5. Desired result

To be agreed.

## 6. Scope

To be agreed: whether the proofreading of prompts and rules belongs to this
flow or a separate one.

## 7. Agreement

Not confirmed. Saved at the user's request, 2026-12-13.
