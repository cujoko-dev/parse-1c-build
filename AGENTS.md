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

## Workspace map

For work that crosses checkouts or has unclear scope, use the `cujoko-dev`
MCP (`route_task`, then `get_system` or `get_repo` as needed). If unavailable,
use `.ai/projects.md` and the relevant system pages at the workspace root
(`C:\Dev` or `/workspaces`). Include `Others/dev-utils` for shared tooling.
Follow each affected checkout's local `AGENTS.md` before project commands or
edits. Maintain the product map in `.ai/`.

For 1C metadata, see the XML dumps documented under “1C configuration dumps”
in `.ai/workspace.md`. Check the dump's version and date before using it.

## External project notes (`.notes/`)

This optional junction holds local context. Start at `.notes/_current.md`
when needed. Prefer `status: active` or `reference` and the task notes in
`10-urgent/` or `20-active/`; treat archived tasks and drafts as history.
Verify notes against code, configuration and tests before relying on them.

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

Run Python checks with `pdm run -p .dev …` through the project's run wrapper
where required. Add or update focused tests when existing checks would miss
a meaningful regression.

## Reading files: keep the context small

Search for relevant symbols, then read the necessary ranges of large files.
Summarize large logs or datasets with tools before opening details. Reuse
files already read unless they changed or the relevant context is missing.

For the first checkout, read its applicable `AGENTS.md`. In other checkouts,
read the local portion and any new shared sections. When available,
`cujoko-dev get_agents_md` returns the local portion and shared headings,
and can return an individual shared section.

## Shared agent board

Use `python C:\Dev\Others\dev-utils\board.py` from Windows (the same script
under the workspace root on other hosts).

- Before edits, shared-resource runs or a handoff, read the board with
  `board.py read --repo <domain/project>`, using the path relative to the
  workspace. Verify relevant posts against current evidence.
- Use the `agent-board` skill to post or finish a handoff. Without the skill,
  see `board.py post -h`.
- **Machine-wide 1C lock.** Drive 1C through `scripts/run.ps1` in
  `Python/codemask-1c-core`, `Python/ctl-1c`, `Python/parse-1c-build`, or
  `Python/protect-1c`. If your checkout has no wrapper, use one of these
  and pass `-WorkingDirectory`. If a command may drive 1C without triggering
  auto-detection, use `-Lock 1c`. Exit 2 from lock setup means the command
  did not start.
  Exit 75 means the resource is busy: wait with `-LockWaitSec` to avoid
  repeated launches.
  Use `-Lock none` only for commands that do not touch 1C.

## Working style

- Distinguish verified facts, evidence-based conclusions, working assumptions
  and unverified claims. Check material assumptions against relevant code,
  configuration, documentation or observed command and test output. Confirm
  APIs, options and behavior before relying on them. Cite evidence for material
  claims and state the risk of assumptions you cannot verify. For read-only
  requests, gather evidence without changing state.
- Try safe, in-scope fixes for blockers and continue independent work when
  possible. Make low-impact, reversible choices yourself. Ask when uncertainty
  materially affects architecture, security, compatibility, public contracts
  or irreversible changes. Tell the user about material blockers and explain
  any proposed scope change as it arises.
- Before closing, check the deliverable against the original requirements and
  acceptance criteria. Run relevant tests, builds, static analysis or other
  checks on the intended result. Fix underlying failures within scope while
  preserving the intended coverage and acceptance criteria. Implement the
  full contract, including cases absent from current tests.
- In the final report, say what was delivered and how it was checked. Report
  observed passes and failures, runner skips, unavailable checks and checks
  you chose to omit. Identify partial delivery, unmet requirements,
  material blockers, limits, known defects and risks. State the assumptions,
  tradeoffs and independent decisions that shaped the result. Omit empty
  sections and keep the detail proportional to the task.
- Apply shared changes across affected checkouts when the task calls for it.
  Maintain shared agent rules in `Others/dev-utils/agent-rules`.
- For BSL edits, use `Others/dev-utils/skills/bsl-evotor-formatting/SKILL.md`
  and preserve the project's encoding and line endings.
- In readiness reviews, trace service boundaries through dependencies and call
  paths and give a readiness verdict.
- Expose new validation commands through the project's CLI or menu entry points
  when users need to run them.

## Invariants and decisions

- Preserve established invariants. A local `## Invariants` section can name
  each contract and its enforcement. Verify proposed invariants against user
  requirements or existing code and tests. Prefer enforcement in code,
  schemas or focused tests.
- Ask before relaxing a contract unless the requested change already authorizes it.
- Check `docs/decisions/` for relevant decisions. Record significant choices
  using the repository's existing format once accepted. Supersede an earlier
  decision with a new record when the choice changes.

## Commit messages

Commit only on explicit request. For changed repositories, suggest one
concise, imperative commit message in the style of recent commits. Without
an established style, use `scope: description` with the affected component
as scope. Split unrelated changes when preparing commits.

## Test and build runs go through `scripts/run.ps1`

`scripts/run.ps1` is the only entry point for tests, builds, UI automation, 1C
launches, and other long commands in this repository. Pass the applicable
test or build command through the wrapper.

The wrapper runs the command in an isolated PowerShell process with a timeout.
It writes stdout, stderr, and meta logs to `.artifacts/test-logs/` and ends with
a `==== Summary ====` block.

- **How to run.** Pass the command with `-Command` and `-TimeoutSec`. Do not
  start a test, build, or debug run by calling any of these directly: `pytest`,
  `pdm run -p .dev pytest`, `1cv8`/`1cv8c`, `cmd /c` orchestration, or inline
  automation scripts.
- **One run at a time.** Read the exit code and summary. After a timeout or
  cleanup failure, confirm that the wrapper and its children have exited
  before starting another run.
- **No retry loops.** Inspect the failure and address its cause before rerunning.
- **No detached background processes** unless the user asked for them.
- **Changing `scripts/run.ps1`.** Explain why first. It may clean up only its
  own
  child process tree (`taskkill /T`):
  - never kill processes by name;
  - never scan for "similar" processes or match command lines.

  A process that survives the timeout was spawned wrongly. That is no reason to
  widen the cleanup.

## Long runs

Estimate the timeout from prior `DurationSec` entries in the runner's
`.artifacts/test-logs/*.meta.log`. Start one run; prefer completion
notifications or spaced checks. Use an awaiter when available for long
wrapper runs. Continue independent work while waiting.

Read the wrapper's `==== Summary ====` and exit code before deciding whether
to retry. For saved runs, use `Others/dev-utils/summarize-run-log.py`.
Open raw logs around the reported failure or when diagnosing a stalled run.

<!-- agent-rules:end -->
