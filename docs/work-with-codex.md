# work-with-codex

Discuss a task with Codex as a peer, or delegate implementation or review to it.
For delegation, Claude verifies the result and sends corrections until it
accepts it, then closes the session unless asked to keep it. Changing review
to development requires user authorization and a new launch.

```sh
./install.sh --with-collab --force
```

Requires Python 3, Codex, and Ghostty (AppleScript with `tty` support), cmux
with its CLI, agterm with `agtermctl`, or Rex with `rex`.

Invoke `/work-with-codex [topic or task]`. An explicit model/effort is passed to
Codex; otherwise discussion uses its configured defaults. `develop` and `review`
require a model: Claude asks if none was named. `develop` permits workspace
edits; `review` is read-only. Model aliases live in
`~/.codex/collab/model-aliases.json`. Installing with `--with-collab --force`
replaces this file, including local edits, with the repository defaults.
An invalid model returns choices before opening a terminal.

The launcher reads the brief from stdin and passes it directly to Codex.
It detects the originating terminal and prints its new terminal's real ID,
a native `SEND` command, and a native `CLOSE` command. Replace `MESSAGE` with
shell-quoted text. Codex receives a native command for replying to Claude.
No session registry, prompt files, logs, send wrappers, or relay processes are used.

- agterm: `session new --parent <origin> --no-select` creates a companion under
  the originating session without changing focus. If the origin is itself a
  companion, agterm uses its parent. Requires `agtermctl` with `--parent` support.
  Messages use `session type` with paste framing and Enter.
- Rex: `window new` opens the companion as a tab without focus and moves it right
  after the origin's tab; Rex has no session tree. Messages use `rex send` with
  paste framing and Enter; `rex block close` closes it.
- cmux: `new-surface --focus false`; `paste --submit` for Codex and `agent message`
  for Claude. Native Claude messaging requires `cmux hooks setup claude`.
  Native messages cannot wake an already-idle Codex.
- Ghostty: AppleScript creation, input with Enter, and close. Ghostty itself may
  activate the app when creating a tab.

Codex executes reply commands with the terminal access its sandbox requires;
the installer does not grant blanket terminal-control permissions.

The launcher is `scripts/collab.py`; `--task discuss` (the default), `develop`,
or `review` selects the Codex prompt from `prompts/`. Instructions are in
`SKILL.md`; terminal operations are in `scripts/terminals/`, Ghostty's bridge is
`scripts/ghostty.applescript`, and model resolution is `scripts/resolve-model.py`.
