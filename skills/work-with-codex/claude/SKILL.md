---
name: work-with-codex
description: Discuss a task with Codex, or delegate implementation or review to it and verify the result. Use for "work with codex", "discuss with codex", "brainstorm with codex", "delegate to codex", "делегируй codex", "пусть codex поревьювит", or /work-with-codex.
argument-hint: "[topic, task, or review scope, optionally model]"
---

Choose the task: `discuss` for a peer discussion, `develop` for changes,
`review` for a read-only review.

```sh
<skill-dir>/scripts/collab.py start --task <discuss|develop|review> [--model <model>] [--effort <effort>] <project-root> <<'EOF'
<brief>
EOF
```

Pass model/effort only when the user specified them; `develop` and `review`
require a model, so ask for one if none was named. If model resolution fails,
show the returned choices and ask; do not substitute a model.

Remember the returned terminal ID and `SEND`/`CLOSE` commands. To send, replace
`MESSAGE` in `SEND` with shell-quoted text prefixed `[claude]`. Continue your own
work or end your turn to receive the reply; do not poll.

## Discuss

Form your own assessment, then ask Codex for an independent one. Give it the
problem, relevant files, user decisions, and open questions; include your
conclusion only when asking for a critique of it.

Compare assessments, check material disagreements, and send new findings or
questions. Do not repeat agreements or manufacture another discussion round.
Bring the resulting proposal and unresolved decisions to the user.

Keep Codex open until the user ends the discussion, then run `CLOSE`.

## Develop or review

Give Codex a self-contained assignment: desired result, files/diff to inspect,
user decisions, scope, existing work to preserve, and completion checks.
Work outside Codex's assigned files meanwhile.

Verify the actual changes/checks or review evidence. Send concrete corrections
and inspect the next result. Report meaningful results and unresolved decisions
to the user; do not relay routine progress or repeat the entire assignment.
A blocker leaves the task open. Changing review to development needs the user's
authorization and a new launch.

After accepting the result, run `CLOSE` unless the user asked to keep the session.
