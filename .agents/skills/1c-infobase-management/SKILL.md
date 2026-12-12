---
name: 1c-infobase-management
description: "Coordinate 1C jobs on Emma and Emma-VM1, reserve infobases for direct Vanessa MCP or COM, diagnose contention, use disposable syntax copies and manage retention of test databases."
---

# 1C infobase reservations

Use the same queue as the project. On Emma, `ONEC_VM_QUEUE` can override the
default UNC path. Inspect ownership before retrying a blocked job.

```powershell
$ib = 'C:\Dev\Others\dev-utils\ib-resources.py'
python $ib status
```

## Choose one entry point

- Current `run-1c-vm.py syntax --ib-name …`, `protect-build`, Vanessa jobs,
  Exchange `test-1c` and both Evotor `ib-process` and `fresh-extension`
  tools reserve their server targets. Do not nest them in `hold` or `run`.
  Keep using the workspace
  wrappers, snapshots and the guest desktop for interactive jobs.
- For a direct Vanessa MCP session, run the command below in a persistent
  terminal with a TTY. Replace the example registration with the one
  actually used by the manager. Repeat `--ib-name` for any additional test
  client registrations. Wait for `Reserved` before clearing BSP overrides
  or interacting with 1C. Keep the terminal open throughout the session.

```powershell
python $ib hold --ib-name rozn2.3_dev --desktop --purpose Vanessa-MCP
```

Close only your clients and manager. Confirm their exit, then send Enter to
the holding terminal. If the session must stay open, retain ownership until
it is handed over. For a standalone foreground operation without built-in
reservations use `python $ib run --ib-name <name> -- <command> <args>`
inside the normal wrapper. Include `--desktop` for direct guest GUI work.
Never use this for a launcher that exits before its clients.

## Busy or interrupted jobs

Exit 75 indicates contention. Check the owner, job ID and worker state.
Prefer a bounded wait using `--wait` on the resource CLI or `--queue-timeout`
on the VM runner. A client timeout can leave an active guest. Check the
job's `result.json` and the actual 1C sessions before resubmitting.
If the worker died with an unfinished job, preserve the evidence and report
the job ID. Never delete lock files or assume that an old timestamp is safe.

## Disposable syntax checks

Use a current, validated guest template only when its configuration,
extensions and platform match the requested check. Add
`--pool-sha256 <approved-template-digest>` to the normal named syntax job.
The worker creates and cleans the instance. Report the mode and digest.
Keep data-dependent tests, server behavior checks and passwords on their
designated bases. For an unavailable or mismatched template report the
failure without switching targets. Follow the pool procedure in
`Others/dev-utils/1c-vm/README.md` for setup and cleanup.

## Retain and retire test copies

Avoid ad hoc copies. Store test reports and scripts outside the database
directory. Run these commands on Emma-VM1 under the worker account.

```powershell
$ib = Join-Path $env:LOCALAPPDATA '1c-vm-syntax\worker\ib-resources.py'
python $ib pool list
```

The pool removes successful instances on release, keeps failed checks for
3 days from completion and reclaims abandoned or incomplete copies after
7 days from the last write. To preserve an instance or template, set
`$slot` to its exact `slot` from the list and run
`python $ib pool keep --slot $slot`. This adds `.keep`.
`python $ib pool unkeep --slot $slot` resumes normal cleanup on the next
pass. Never remove another owner's markers, including `.reserved`.

For a legacy test copy outside the pool, verify the completed task, confirm
the database is disposable and preserve any evidence first. Set `$relative`
to the exact database directory under the local queue, `$name` to its
reservation name and `$reason` to the completed task and reason for removal.
Only approve individual copies in supported `receipts-*/ib` or
`evotor-*/file-bases*/e1c8_cmp_*` test layouts. Exclude manual work and
archives.

```powershell
python $ib --queue C:\1c-vm legacy approve --path $relative --ib-name $name --purpose $reason
python $ib --queue C:\1c-vm legacy list
```

The worker can remove the approved directory on its next sweep once
14 days have passed since the latest file write. It rechecks directory
and file identities, sizes, timestamps, reservations and open handles.
A changed copy needs fresh review. A `.keep` file in the database directory
protects it. To revoke approval and keep the files, run
`python $ib --queue C:\1c-vm legacy forget --path $relative`.
