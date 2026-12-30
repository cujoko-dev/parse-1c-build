# Agent Notes

## Before Making Changes

- Files under `.cursor/rules/` are project-only extras (globs, 1C, terminals),
  not a second copy of the shared rules.

## Project-specific Cursor rules

- `.cursor/rules/bsl-forms.mdc` before changing BSL form parsing, form files,
  or related fixtures.

## Skills To Check

- `.agents/skills/parse-1c-build-architecture/SKILL.md` for parser
  architecture, build parsing flow, and larger design changes.
- `.agents/skills/pdm-dev-workflow/SKILL.md` when choosing the PDM project for dependencies, scripts, tests or a version bump.

<!-- agent-rules:begin | управляется sync-agent-rules.py, правьте dev-utils/agent-rules/ -->

## Workspace map

For cross-project or unclear scope, reuse the task's route or call
`cujoko-dev` (`route_task`, then `get_system` or `get_repo` as needed).
Fall back to `.ai/projects.md` and the system page at `C:\Dev` or `/workspaces`.
Maintain the map in `.ai/`. Shared tools live in `Others/dev-utils`.

For 1C metadata, check the version and date of the XML dump listed in
`.ai/workspace.md` under “1C configuration dumps”.

## External project notes (`.notes/`)

This optional junction holds local context. Start at `.notes/_current.md`
when needed. Prefer `status: active` or `reference` and the task notes in
`10-urgent/` or `20-active/`; treat archived tasks and drafts as history.
Verify notes against code, configuration and tests before relying on them.

## Temporary files go to `.temp/`

Use the checkout's `.temp/` (often a junction to `D:\Temp\<project>`)
for experiments, debug output, builds and transformations. If absent,
use system temp (`$env:TEMP` or `tempfile.mkdtemp()`). Keep outputs out
of tracked fixtures and test data. Never commit `.temp/` contents.

## Python package manager: PDM

Use PDM for dependencies and environments. For requested dependency work,
use `pdm add` / `pdm remove` and `pdm install` / `pdm sync` in the owning
project. Using uv, Poetry or `pip install` against the lock needs an explicit
request.

Keep `PDM_USE_UV` unset across Windows, WSL and containers. It overrides
`pdm.toml`. Before locking, verify `pdm config use_uv` prints `False`.
The uv resolver drops `inherit_metadata`, losing `requires_python` and
`groups` and causing lock churn.

## Python environment safety

Use the project environment for all Python work, including helpers and
`python -c`. With `.dev/pyproject.toml` use `pdm run -p .dev …`
(`.dev/.venv`), otherwise use the root `.venv`. Check `sys.executable`
if uncertain. Reserve base Python for interpreter discovery and stdlib
workspace tools in `Others/dev-utils`.

If a venv or dependency is missing, report the blocked step and continue
independent work. Never install into user-site. Base Python installs need
explicit approval for that exact action. Use `pipx` only for a planned
user CLI install or parity check.

## Ruff after Python edits

From the repository root, run `ruff check --fix` then `ruff format` on
changed Python files only. Review any rewrites. Lint the whole tree only
on request. Use the CLI on PATH. If missing, skip and report it without
installing Ruff or changing dependencies.

## Testing

Run checks through the required project wrapper where applicable.
For the right test command or dependency and version changes, see
[pdm-dev-workflow](.agents/skills/pdm-dev-workflow/SKILL.md).
Add or update focused tests for regressions the current suite would miss.

## Reading files and skills

Before project commands or edits, read the checkout's `AGENTS.md`.
In further checkouts read the local portion and new shared sections
(`cujoko-dev get_agents_md` supports both). Use the target checkout's
`.agents/skills/<name>/SKILL.md` for the relevant workflow, even when
another repository has a skill with the same name.

Reuse unchanged context. Search large files by symbol, summarize logs
and open only the references needed for the current decision.

## Shared agent board

Before edits, shared-resource runs or handoffs, run
`python C:\Dev\Others\dev-utils\board.py read --repo <domain/project>`
(adapt the workspace root on other hosts). Verify relevant posts.
For handoffs use `agent-board` or `board.py post -h`.

**Machine-wide 1C lock.** Use `scripts/run.ps1` in `Python/ctl-1c`,
`Python/codemask-1c-core`, `Python/parse-1c-build` or `Python/protect-1c`.
From another checkout pass `-WorkingDirectory`. Set `-Lock 1c` when detection
may miss a 1C call. Reserve `-Lock none` for work outside 1C. Lock setup
exit 2 means nothing started. For exit 75 wait with `-LockWaitSec`.

## Working style

- Keep read-only tasks read-only and preserve others' changes. Resolve
  reversible blockers within scope. If a step is blocked, finish independent
  work. Ask before substituting a different result or when uncertainty
  affects architecture, security, compatibility, public contracts or
  irreversible actions.
- Scale checks to risk and the affected callers and consumers. Cover gaps
  in existing tests and keep required checks. Verify that the intended cases
  ran and fix in-scope failures. Finish when the requested outcome and
  applicable checks are satisfied.
- Flag significant blockers or scope changes early. Report results with
  evidence. Distinguish observations from assumptions. Explain material
  decisions, failures, skips and remaining risks. In readiness reviews,
  trace service boundaries and give a verdict.
- Apply shared changes to the affected checkouts. Maintain shared rules in
  `Others/dev-utils/agent-rules`. Expose user-facing validation commands
  through the project CLI or menu.
- For BSL edits, follow `Others/dev-utils/skills/bsl-evotor-formatting/SKILL.md`
  and preserve encoding and line endings.

## Code Mode / Code Acting

- Prefer running code for any task or step it can handle reliably and
  cost-effectively, especially deterministic, repetitive, bulk or rule-based
  work. Handle trivial steps directly when that costs less.
- Check for suitable scripts, utilities and libraries before building a tool.
  Reuse or extend existing tools where practical. Write and run temporary
  scripts as needed. Batch similar operations in a single routine when possible.
- Filter, aggregate and transform data in code before bringing it into model
  context. Omit raw data when compact, structured results suffice.
- Verify new or changed tools and check their output against source data or
  known results before relying on it.
- When reuse across sessions is likely and in scope, keep verified tools
  in the project's usual location. Make them easy for other agents to find
  and run through existing entry points or documentation. Keep one-off
  scripts out of the project. Avoid duplicate tools and needless complexity.
- Never substitute heuristics for semantic analysis, engineering judgment
  or decisions that depend on context. Apply the same safety and permission
  limits to writing and running code as to direct actions.

## Invariants and decisions

Preserve established contracts. Check local invariants against requirements,
code and tests. Prefer enforcing them in code, schemas or focused tests.
Ask before relaxing a contract unless the request authorizes it.

For architectural or contract changes, consult relevant `docs/decisions/`
records. Document accepted significant decisions in the project's format.
Supersede an older decision with a new record when it changes.

## Commit messages

Check the target branch before branching, committing or opening a PR.
Commit only on explicit request. For changed repositories, suggest one
concise, imperative commit message in the style of recent commits. Without
an established style, use `scope: description` with the affected component
as scope. Split unrelated changes when preparing commits.

## Test and build runs go through `scripts/run.ps1`

Use `scripts/run.ps1 -Command '<command>' -TimeoutSec <seconds>` for
tests, builds, debugging, UI automation, 1C launches and other long runs.
Keep pytest, PDM, 1C executables and inline automation inside the wrapper.
It runs an isolated PowerShell process and writes stdout, stderr and meta
logs under `.artifacts/test-logs/`.

Run one job at a time. Read the exit code and `==== Summary ====`.
After a timeout or cleanup failure, confirm that the wrapper and its
children have exited. Address the cause before retrying. Detach processes
only on explicit request.

Explain changes to the wrapper before editing it. Cleanup is limited to
its own child tree (`taskkill /T`). Never select processes by name, by
similarity or by command line. Fix how surviving processes were spawned.

## Long runs

Estimate unfamiliar timeouts from `DurationSec` in
`.artifacts/test-logs/*.meta.log`. Start one run. Prefer completion
notifications, an authorized awaiter or spaced checks. Continue independent
work while waiting. After an interruption, locate the existing run and
check its state before retrying any step with side effects.

Read the wrapper's `==== Summary ====` and exit code before deciding whether
to retry. For saved runs, use `Others/dev-utils/summarize-run-log.py`.
Open raw logs around the reported failure or when diagnosing a stalled run.

## Reserve shared 1C infobases on Emma

Use [1c-infobase-management](.agents/skills/1c-infobase-management/SKILL.md)
for Emma registrations and the Emma-VM1 desktop. Keep the machine-wide
1C lock. Managed VM jobs, Exchange `test-1c` and Evotor `ib-process` and
`fresh-extension` reserve their server targets. For direct Vanessa MCP,
COM or Configurator access, reserve before preparation through cleanup.
Wait for others. Never disconnect their sessions, restore over them or
remove their locks.

Run interactive checks on Emma-VM1. Report unsupported profiles or platform
versions before using Emma's desktop. Check form type before choosing Vanessa.
Ordinary forms (including УТ 10.3) need the thick client's ordinary
application mode and manual checks or dedicated UI automation. Report host,
actual platform version and UI coverage separately from syntax and COM.

Use only verified, matching templates for disposable syntax copies.
Save evidence outside the pool and protect needed copies with `.keep`.
Legacy removal needs individual review and explicit approval. Leave manual
bases and archives alone.

<!-- agent-rules:end -->
