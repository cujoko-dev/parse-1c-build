# Retain and retire test copies

Use this procedure for pool retention or an explicitly approved legacy
cleanup. Review each legacy copy individually before marking it for removal.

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
