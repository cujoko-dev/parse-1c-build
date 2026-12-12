---
name: 1c-infobase-management
description: Reserve Emma infobases or the Emma-VM1 desktop for Vanessa, COM and Configurator. Handle contention, syntax copies and retention.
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
  Keep the machine-wide 1C lock, project wrappers and required snapshots.
  Use the guest desktop for interactive jobs.
- For direct Vanessa MCP or another interactive session, use a persistent
  terminal with a TTY. Replace the example registration with the actual one.
  Repeat `--ib-name` for additional test clients. Wait for `Reserved` before
  clearing BSP overrides or interacting with 1C. Keep the terminal open.

```powershell
python $ib hold --ib-name rozn2.3_dev --desktop --purpose Vanessa-MCP
```

Close only the sessions you started. Confirm their exit, then send Enter to
the holding terminal. If the session must stay open, retain ownership until
it is handed over.

For standalone foreground work such as a direct COM query, use
`python $ib run --ib-name <name> -- <command> <args>` inside the normal
wrapper with `-Lock 1c`. Include `--desktop` for direct guest GUI work.
Use `hold` if a launcher exits before its clients. Keep the reservation
from preparation through cleanup. Do not acquire the same resource twice.

## Busy or interrupted jobs

Exit 75 indicates contention. Check the owner, job ID and worker state.
Prefer a bounded wait using `--wait` on the resource CLI or `--queue-timeout`
on the VM runner. A client timeout can leave an active guest. Check the
job's `result.json` and the actual 1C sessions before resubmitting.
If ownership is unclear or the worker died with an unfinished job, preserve
the logs and report the job ID. Leave the desktop, sessions and reservations
untouched until ownership is confirmed. Never delete lock files or infer
release from an old timestamp.

## Disposable syntax checks

Use a current, validated guest template only when its configuration,
extensions and platform match the requested check. Add
`--pool-sha256 <approved-template-digest>` to the normal named syntax job.
The worker creates and cleans the instance. Report the mode and digest.
Keep data-dependent tests, server behavior checks and passwords on their
designated bases. For an unavailable or mismatched template report the
failure without switching targets. Follow the pool procedure in
`Others/dev-utils/1c-vm/README.md` for setup and cleanup.

## Retention

Keep evidence outside database directories. The pool removes successful
copies on release, retains failures for 3 days and reclaims abandoned copies
after 7 days without writes. Use `.keep` to preserve needed copies.
Legacy cleanup needs individual review, explicit approval and 14 days
without writes. See [retention](references/retention.md) for protection,
approval and revocation commands. Leave manual bases and archives alone.
