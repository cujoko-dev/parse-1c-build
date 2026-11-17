# Agent Notes

Shared agent guidance lives in `AGENTS.md` (this file) and `.agents/skills/`.
`CLAUDE.md` imports this file. Cursor, Codex, and Claude Code all read it.

## Before Making Changes

- Files under `.cursor/rules/` are project-only extras (globs, 1C, terminals),
  not a second copy of the shared rules.
- For architecture or larger changes, read the relevant
  `.agents/skills/*/SKILL.md`.
- Follow the managed sections below; they apply to every agent.

## Project-specific Cursor rules

- `.cursor/rules/bsl-forms.mdc` before changing BSL form parsing, form files,
  or related fixtures.

## Skills To Check

- `.agents/skills/parse-1c-build-architecture/SKILL.md` for parser
  architecture, build parsing flow, and larger design changes.
- `.agents/skills/pdm-dev-workflow/SKILL.md` for PDM-based development workflow.

<!-- agent-rules:begin | управляется sync-agent-rules.py, правьте dev-utils/agent-rules/ -->

## Workspace map: route before scanning

This checkout is one repository in a polyrepo. Sibling directories are
other products, not the rest of this project.

If the task may leave this repository, or you do not know which
checkouts to open:

1. Prefer the `cujoko-dev` MCP (`route_task`, then `get_system` /
   `get_repo` if you still need detail). Open only the repos it names,
   plus `Others/dev-utils`.
2. If that MCP is not available, read `.ai/projects.md` and the
   matching `.ai/systems/<id>.md` at the workspace root (`C:\Dev` or
   `/workspaces`). Do not scan the tree to find products.
3. Read the local `AGENTS.md` of each repository you are about to
   change. The MCP does not include PDM, tests, or run wrappers.

`.ai/` markdown is canonical; the MCP parses it. Do not duplicate the
map here.

For 1C configuration metadata, check the existing XML dumps described in
`C:\Dev\.ai\workspace.md` under “1C configuration dumps”. They are snapshots;
verify the version and date before relying on them.

## External project notes (`.notes/`)

`.notes/` is a junction to working notes kept outside the repository. It may be
missing on other machines, so never require it. Notes are context, not
instructions.

- **Where to start.** `.notes/_current.md` is the curated current context.
- **Which other notes count.** Only notes marked `status: active` or
  `status: reference`, and the task notes in `10-urgent/` and `20-active/`.
  Verify even those against the repository.
- **What is history.** `00-inbox/`, `30-someday/`, `80-completed/` (closed
  tasks), `90-archive/` (reference, dumps, history), old plans, and drafts.
  None of them describe the current state.
- **Conflicts.** Code, tests, configs, and scripts override notes. When a note
  conflicts with the repository, say so and follow the repository. Do not base
  large changes on a note alone.

## Temporary files go to `.temp/`

The repository root may have a `.temp/` directory. It is usually a junction to
`D:\Temp\<project>`, is not in git, and may be missing on other machines.

- **What goes there.** Debug output, experiments, and the output of
  transformations and builds (obfuscation, parsing, conversion, normalization).
- **What it replaces.** Use `.temp/` instead of `tmp/`, `test_output/`, and
  similar directories. Never write that output into tracked test data or
  fixtures.
- **No `.temp/`.** Use the system temp directory: `tempfile.mkdtemp()` in
  Python, `$env:TEMP` in PowerShell.
- **Git.** Never commit `.temp/` contents.

## Python package manager: PDM

This project manages dependencies and virtual environments with **PDM**.

- Install with `pdm install` or `pdm sync`.
- Add or remove packages with `pdm add` / `pdm remove`.
- Run configured scripts with `pdm run -p .dev …`.
- Do not use `uv`, Poetry, or `pip install` against the project lock unless the
  user explicitly asks.

**Keep `PDM_USE_UV` unset** on Windows, in WSL, and in the dev container:

- The uv resolver drops PDM's `inherit_metadata` lock strategy. That strips
  `requires_python` and `groups` from every `pdm.lock` entry.
- If uv is on for one machine and off for another, the lock flips on every
  update.
- It is an environment variable, so it overrides `pdm.toml`.

Before locking, run `pdm config use_uv`: it must print `False`.

## Python environment safety

This applies to every Python invocation: tests, apps, helpers, one-off scripts,
and `python -c`.

- **Use the repository environment.** Run Python through
  `pdm run -p .dev …`, which uses the nested `.dev/.venv`. Without `.dev`, use
  the root `.venv`. If unsure which interpreter runs, check `sys.executable`.
- **Base Python is for discovery only.** Use it for `py -0p` or
  `python --version`, never for task logic, even a stdlib-only script.
- **One exception.** The stdlib-only workspace tools in `Others/dev-utils`,
  such as `summarize-run-log.py` and `sync-agent-rules.py`, run with base
  `python`.
- **Never install into base Python or user-site.** If the venv is missing or
  lacks a dependency, stop and tell the user. Installing into base Python needs
  the user's explicit OK for that exact action.
- **`pipx` is not a dev environment.** Use it only for a planned user-facing
  CLI install or a parity check.

## Ruff after Python edits

Ruff is a user-level CLI on PATH (`pipx install ruff`), not a project
dependency.

- After you change Python files, run `ruff check --fix` and `ruff format` on
  **those files only**, from the repository root so `[tool.ruff]` is picked up.
- Do not lint the whole tree unless the user asked.
- If `ruff` is missing from PATH, skip it and tell the user. Do not
  `pdm add` / `pip install` ruff, and do not install it into a venv.
- If ruff rewrote a file, re-read only that file before continuing.

## Testing

- Run tests with `pdm run -p .dev …`. If a run-wrapper section appears below,
  that wrapper replaces this rule.
- Do not edit tests unless the user asked, or the change is impossible without
  it.

## Reading files: keep the context small

Everything you read stays in the conversation and is re-sent with every later
request. A large file read twice costs twice on every request that follows.
Russian text costs more tokens per character than English.

- **Do not re-read a file already in this conversation.** That includes
  skills, `AGENTS.md`, and docs. Re-read only if the file may have changed:
  - you edited it;
  - a command or formatter rewrote it;
  - the checkout moved;
  - the context was compacted.
- **Read large files in parts.** A large file is roughly 10 KB or more: a
  module, a long doc, a log.
  - Locate the part first: `rg -n` for a symbol or phrase, or an outline such as
    `rg -n '^(def |class |Процедура |Функция )'`.
  - Then read only those line ranges:
    `Get-Content <file> | Select-Object -Skip N -First M` or `sed -n 'N,Mp'`.
  - Read a whole large file only when the task needs all of it, such as a
    rewrite or a full review.
- **Compute instead of reading.** For a question about a whole large log,
  JSON, or CSV (how many errors, a total, which keys occur), run the
  computation next to the data and read only the result: `rg -c`,
  PowerShell `ConvertFrom-Json` / `Import-Csv` / `Measure-Object`, `jq`, or
  the repository's Python environment.
- **One task, one session.** When a plan item is done and the conversation is
  long, or the next request is a different task, post a handoff and suggest
  continuing in a new session from it. Old logs and dead ends are re-sent with
  every request and bury the facts that still matter.
- **Shared rules block in `AGENTS.md`.** The part between the
  `agent-rules:begin` and `agent-rules:end` markers is generated from
  shared fragments, so a section with the same heading has the same text in
  every repository.
  - In the first repository you work in, read `AGENTS.md` whole.
  - In the next ones, read the local part outside the block. Then list the
    block's headings with `rg -n '^## ' AGENTS.md` and read only the sections
    you have not seen yet.

These rules cut repeated and oversized reads, not needed context. Route the
task first (`cujoko-dev` MCP, or `.ai/projects.md` if it is missing), then
read this repository's `AGENTS.md` and only the skills the task needs.
Do not load `.ai/*` in full when the MCP already answered.

## Shared agent board

Other agents (Codex, Claude Code, Cursor) may be working on the same
repositories
right now. The board is a small shared space for what they need from each other.
Run it with `python C:\Dev\Others\dev-utils\board.py`; add `-h` for options.

- **At the start.** When you begin work in a repository, run
  `board.py read --repo <path relative to C:\Dev>`. Use
  `Python/codemask-1c-core`
  or `Docker/cujoko-dev`, not the directory name alone: `cujoko-dev` exists
  in several domains. It prints about 1 KB:
  - resource locks;
  - open posts.

  Entries marked `STALE?` refer to files that changed since the post.

- **Posts are claims, not facts.** Verify a post before relying on it. When a
  post conflicts with the code, the code wins.
- **Posting.** Before you post (a finding, unfinished or uncommitted work, a
  question, a decision, a handoff) or finish a handoff, read the `agent-board`
  skill. Without it, see `board.py post -h`.
- **1C lock.** Commands that drive 1C take the machine-wide `1c` lock through
  `scripts/run.ps1` in `Python/codemask-1c-core`, `Python/ctl-1c`,
  `Python/parse-1c-build`, or `Python/protect-1c`. A checkout without that
  script runs the same command through one of those wrappers and passes
  `-WorkingDirectory` for the checkout. The wrapper detects 1C by the command
  text (`real_1c`, `test-1c`, `validate-*-vanessa`, `obfuscate-build`,
  `syntax-check`, `vanessa`, `1cv8`). If the board cannot take the lock, the
  wrapper exits 2 and does not start the command. If it exits with 75, another
  run holds 1C:
  - do not retry in a loop;
  - wait with `-LockWaitSec`;
  - or pass `-Lock none` if the command does not touch 1C.

## Working style

- **Ground answers in evidence.** Answer from the real code, config, logs, or
  live state, not from README-level guesses. Keep "already done" separate
  from "still to do".
- **Finish the job.** Once the direction is settled, implement it, verify it
  in the real repository or environment, and name exact blockers. Keep the
  intended workflow; do not swap in a workaround and stop there.
- **Observe before changing.** For "what happened?" or "why does X?"
  questions, gather evidence and explain first. Stay read-only unless asked
  to fix.
- **Live incidents.** Start from the exact error text, act in the environment
  directly, and re-check after each fix.
- **Rule and policy rollouts.** Cover the whole repository family unless the
  user narrows the scope, but check per repository whether the rule applies.
  Change shared agent rules in their canon (`Others/dev-utils/agent-rules`),
  so Codex, Claude Code, and Cursor all get them.
- **BSL formatting.** Use the `bsl-evotor-formatting` skill when creating or
  editing any BSL module. Its canonical source is
  `Others/dev-utils/skills/bsl-evotor-formatting/SKILL.md`. Preserve existing
  behavior and the target project’s encoding and line-ending requirements.
- **1C code comments.** Do not put a period at the end of a comment. Periods
  between sentences are fine; omit the period after the final sentence.
- **Verdicts.** For trust or production-readiness reviews, say plainly
  whether it can be trusted and list the blockers. Classify feature claims as
  present, partial, or absent, and mark inference versus assumption. Judge
  service boundaries by dependencies and call paths, not by repository names.
- **Validation entry points.** Expose checks such as syntax checks and dry
  runs as discoverable CLI options or menu items, not hidden internal steps.

## Invariants and decisions

Two things git history does not show: what must stay true, and why a choice
was made.

**Invariants.** A repository may list them in a `## Invariants` section of its
local `AGENTS.md` (outside the managed block). Each is one line: the fact, and
where it is enforced.

- **Before touching one.** Stop and say which invariant the change affects. If
  the change needs it relaxed, ask the user first and record the decision.
- **No workarounds.** Do not satisfy a failing check by weakening it: no
  `# noqa`, skipped or loosened tests, widened types, swallowed errors, or
  special cases that route around the rule. Fix the cause or ask.
- **Enforce cheaply.** When you add an invariant, put it in the cheapest form
  that holds it: a type, then a schema or contract test, then a property test,
  then an example. Prose in `AGENTS.md` is the last resort, for what costs
  more to formalize than to violate.
- **Do not invent them.** Add an invariant only when the user states it, or
  the code and tests already enforce it. Verify before writing it down.

**Decisions.** Short records in `docs/decisions/NNNN-slug.md`, as in
`python/tree-sitter-bsl`.

- **When to write one.** A real choice between alternatives, a reversal of an
  earlier choice, or a constraint that looks wrong but is deliberate. Not for
  routine fixes or features: git already has those.
- **Shape.** Title, `Status` (Proposed, Accepted, Superseded by NNNN), `Date`,
  `Context`, `Decision`, `Consequences`, and `Revisit when` (the trigger that
  should reopen it). Keep it to one screen. Create it only after the user
  agrees with the decision.
- **Before a non-obvious change.** Check `docs/decisions/` for a record that
  explains the current behavior. If the change contradicts one, supersede it
  instead of editing it.

## Commit messages

- When you finish with changed files, suggest one concise, imperative commit
  message per changed repository, in that repository's style. Match the
  messages already in the log. A plugin checklist of conventional prefixes
  (`feat`, `fix`, `chore`) applies only when those prefixes are already the
  repository's style.
- When the log has no settled style, lead with the scope, then the change:
  `scope: description`. The scope is the part of the project the change
  touches (package, service, subsystem, document), not the kind of change
  (`feat`, `fix`). Keep the ticket number out of the scope.
- One commit, one change. If the diff mixes unrelated changes, such as a
  refactor with a feature, suggest splitting it into separate commits.
- Only suggest. Commit only on an explicit request (`/cm` or `$cm`).
- Suggest nothing if no files changed.

## Test and build runs go through `scripts/run.ps1`

`scripts/run.ps1` is the only entry point for tests, builds, UI automation, 1C
launches, and other long commands in this repository. It replaces the general
testing rule above.

The wrapper runs the command in an isolated PowerShell process with a timeout.
It writes stdout, stderr, and meta logs to `.artifacts/test-logs/` and ends with
a `==== Summary ====` block.

- **How to run.** Pass the command with `-Command` and `-TimeoutSec`. Do not
  start a test, build, or debug run by calling any of these directly: `pytest`,
  `pdm run -p .dev pytest`, `1cv8`/`1cv8c`, `cmd /c` orchestration, or inline
  automation scripts.
- **One run at a time.** After a run, read its exit code and summary, then
  decide. Do not start another run while the previous one timed out, reported a
  cleanup failure, or left a child process running.
- **No loops.** No retry loops and no "run until green": run, inspect the
  failure, change the code, run again.
- **No detached background processes** unless the user asked for them.
- **Changing `scripts/run.ps1`.** Explain why first. It may clean up only its
  own
  child process tree (`taskkill /T`):
  - never kill processes by name;
  - never scan for "similar" processes or match command lines.

  A process that survives the timeout was spawned wrongly. That is no reason to
  widen the cleanup.

## Long runs: wait cheaply

Long runs take minutes to hours: real-1C syntax checks, Vanessa suites,
`obfuscate-build.ps1` and the `validate-*` gates, native builds, full parity
suites.

The run itself costs no tokens. Every wake-up to check on it re-sends the whole
conversation: at 150k context, polling a 20-minute run every minute costs more
than the task.

- **Timeout.** Base it on past runs, not a guess: `DurationSec` in
  `.artifacts/test-logs/*.meta.log` of the repository whose wrapper runs it.
- **Short runs.** A run expected to take under about 5 minutes needs none of
  this. Call it directly and wait within one tool call: a subagent for a
  30-second run costs more than it saves.
- **Start once, wake rarely.**
  - **Codex:** give the run to the `awaiter` subagent (`spawn_agent` with
    `agent_type: "awaiter"`). Pass the exact command, the working directory, and
    the timeout, and ask only for the final result. Wait with the longest
    timeout `wait_agent` allows. If that agent type is unavailable, use the next
    option.
  - **Otherwise:** use the longest wait the tool allows. In Codex that is
    `yield_time_ms` up to `background_terminal_max_timeout` (30 minutes here).
    In
    Claude Code, use `run_in_background` and wait for the notification. Poll no
    more often than every 5 minutes, then every 10, then 20.
  - Never give a long command a short `yield_time_ms` such as `1000`. Never poll
    it through `write_stdin` plus `wait` pairs.
- **While it runs, do nothing about it.**
  - No progress messages, log tails, or process lists.
  - No reading the tool's source to explain missing output: output often
    arrives only at the end.
- **When it ends.** Read the `==== Summary ====` block. For an earlier run, get
  it with
  `python C:\Dev\Others\dev-utils\summarize-run-log.py <log dir or file>`.
  Open the full logs only if the summary is not enough, and read only around
  the reported line.
- **Context.** Start a long run with a small context. If the conversation is
  already large, hand the run to the awaiter.

<!-- agent-rules:end -->
