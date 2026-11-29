# Save memories and task intent

`attune-harness memory saved` explicitly saves a memory or task for another
session. Files are authoritative; Redis is an optional rebuildable index. Saving
a task records intent and a next action. It does not start work or claim execution
ownership.

## Configure and save

For saved intake answers across browser sessions, see the
[1.5.1 continuity walkthrough](tutorials-1.5.1.md#session-continuity-saved-answers-in-another-session).
The form task record and this explicit saved-memory store are separate surfaces.

Use a dedicated absolute store directory in your configuration:

```json
{"saved":{"root":"/absolute/path/to/saved-memory"}}
```

Create a request file, for example `save.json`:

```json
{
  "request_id": "save-example-1",
  "kind": "task",
  "scope": {"kind": "project", "project": "/absolute/path/to/project"},
  "title": "Document installation",
  "content": "Explain installation from an installed wheel.",
  "source": {"author": "Patrick", "reference": "planning session"},
  "next_action": "Draft the installation steps"
}
```

Run `attune-harness memory --config config.json saved save --request save.json`.
The result includes the stable record ID, revision and `index_status`. A memory
uses `"kind":"memory"` and omits `next_action`. Scope is always explicit: use
`{"kind":"global"}` for global records. Project paths are canonicalized;
project and global results are never implicitly combined.

## Find, inspect and change

Put the exact scope object in `scope.json`. With the same `memory --config
config.json saved` prefix, use:

| Command | Effect |
| --- | --- |
| `list --scope scope.json` | List visible records in that scope |
| `search "installation" --scope scope.json` | Search authoritative saved text |
| `show RECORD_ID --scope scope.json` | Inspect a visible record |
| `show RECORD_ID --scope scope.json --history` | Include history, even after withdrawal |
| `revise RECORD_ID --request revise.json` | Apply an optimistic revision |
| `forget RECORD_ID --request change.json` | Withdraw from ordinary recall; retain history |
| `complete RECORD_ID --request change.json` | Complete an unlinked task |
| `reindex --scope scope.json` | Reconcile that scope's optional Redis index |

A revise request contains `scope`, a new `request_id`, `expected_revision`, and
`changes`, for example `{"next_action":"Review the draft"}`. Forget and complete
use the same envelope without `changes`. Status is changed only by its explicit
operation. Revision conflicts refuse a stale update.

Reuse a request ID only to retry the identical operation. Retained replay evidence
returns its original result, even if a later revision exists; a changed operation
with the same ID is refused. Records, revision history and retry identities commit
in one atomic file replacement under a bounded writer lock. An `uncertain` outcome
means the replacement may have committed: inspect the record or retry the same
request, rather than inventing a new request ID.

## Follow a saved task through revision and withdrawal

Use a fresh store in `config.json` as described above. Save the following
three files beside it. This example uses global scope throughout.

`save.json`

```json
{
  "request_id": "csv-save", "kind": "task", "scope": {"kind": "global"},
  "title": "Review filtered CSV", "content": "Check the public export",
  "source": {"author": "Fixture", "reference": "CSV example"},
  "next_action": "Inspect exported rows"
}
```

`revise.json`

```json
{
  "request_id": "csv-revise", "scope": {"kind": "global"},
  "expected_revision": 1, "changes": {"next_action": "Check public column names"}
}
```

`forget.json`

```json
{"request_id": "csv-forget", "scope": {"kind": "global"}, "expected_revision": 2}
```

Put `{"kind": "global"}` in `scope.json`. Save the task and copy `record.id`
from the response. Substitute that ID for `RECORD_ID` in the remaining commands.

```sh
attune-harness memory --config config.json saved save --request save.json
attune-harness memory --config config.json saved revise RECORD_ID --request revise.json
attune-harness memory --config config.json saved save --request save.json
attune-harness memory --config config.json saved show RECORD_ID --scope scope.json
```

The repeated save returns the original receipt. Its `record.revision` is 1
and its next action is “Inspect exported rows.” The **`show`** response reads
the current record. Its `revision` is 2 and its next action is “Check public
column names.”

```sh
attune-harness memory --config config.json saved forget RECORD_ID --request forget.json
attune-harness memory --config config.json saved show RECORD_ID --scope scope.json
attune-harness memory --config config.json saved show RECORD_ID --scope scope.json --history
```

After withdrawal, ordinary lookup exits 2 with `not_found`. Run the final
command to read revision 3, its `withdrawn` status and the history of the
save, revision and withdrawal.

## Stop mid-task and resume an opportunity review

A saved task may carry an optional `opportunity_review` checkpoint. Session
closure does not complete the task or its review. Put this object in the save
request, or inside `changes` in a normal revise request:

```json
{
  "opportunity_review": {
    "status": "pending",
    "goal": "Find useful follow-up work from the installation change",
    "progress": "Reviewed the Mac evidence; Windows remains to assess",
    "reason": "Deferred at session close",
    "next_action": "Inspect the Windows results and update the opportunity log",
    "evidence": ["docs/opportunity-log.md", "receipts/installation-checks.json"]
  }
}
```

`show`, `list` and `search` return an `opportunity_review_notice` with the pending
status, stopping reason and resume action. Search includes the current review
goal, progress, reason, next action and outcome summary. Find unfinished reviews in the exact
scope with:

```sh
attune-harness memory --config config.json saved list --scope scope.json --pending-review
```

Completed tasks remain in this result while their reviews are pending. Withdrawn
tasks are hidden from ordinary recall; their checkpoint remains available through
`show --history`, labeled read-only rather than offering a resume action.
Resume an active record by reading the checkpoint and its references, then revise
`progress` and `next_action` as needed. Keep provisional findings labeled in the
progress text. This does not dispatch a review, schedule a reminder or block task
execution. An urgent stop may happen before a checkpoint is saved; do not claim a
successful save unless the command confirms it.

To explicitly close the review, replace the entire checkpoint through `revise`:

```json
{
  "opportunity_review": {
    "status": "completed",
    "goal": "Find useful follow-up work from the installation change",
    "progress": "Reviewed the Mac and Windows evidence",
    "evidence": ["docs/opportunity-log.md#installation-follow-up"],
    "outcome": {"kind": "logged", "summary": "Recorded the Windows follow-up"}
  }
}
```

Alternatively, `outcome.kind` may be `no_change` with a reasoned summary;
`evidence` may then be empty. These are caller-reported outcomes, not host-verified
claims: the host never opens or fetches these opaque references. Inspect the
actual log or draft before reporting completion. No checkpoint on an older task
means none was recorded, not that its review completed. Existing checkpoints
cannot be cleared with `null`; revising other task fields preserves them. A new
pending checkpoint can explicitly reopen a completed review, and revision history
retains the earlier state.

Review checkpoints belong only to tasks. Goal, progress, next action and outcome
summary each allow 8 KiB; reason allows 2 KiB; evidence allows at most 16 references
of 2 KiB each. The overall request/state limits below still apply. Review completion
and Harness execution state remain independent.

## Reference Harness execution

A project task may include
`"execution":{"directory":"/absolute/path/to/harness-task","task_id":"TASK_ID"}`.
Inspection reads existing Harness execution state and checks its identity and
project. Missing, corrupt or mismatched execution is reported as unavailable.
This read never dispatches work, creates execution state or interprets missing
evidence as completion. Linked tasks cannot be locally completed: Harness owns
execution status. Global tasks cannot link execution because they have no project
binding.

## Optional Redis index

Add `"redis":{"url_env":"SAVED_REDIS_URL","namespace":"personal"}` inside
`saved`, and provide the connection URL through that environment variable. The
adapter loads Redis lazily and uses a dedicated `attune:harness:saved:v1:` keyspace
with hashed scope and record identities. Connection and read waits are bounded; URL query options are refused because
they can override those bounds.

`index_status` is `disabled`, `indexed`, or `pending`. An unavailable dependency,
missing connection setting or index failure leaves an already committed save
readable and reports pending work. Reindex retries current records and withdrawn
record removals. Reads use files, so stale Redis entries cannot resurrect a
withdrawn record. Injected adapter tests cover failure boundaries. The
[October 30 disposable-service verification](redis-option-verification.md) also
checked real saved-record upsert, revision, withdrawal, pending indexing during an
outage, and reindex with exact mirror readback after a clean restart. That bounded
macOS check does not establish general live-service, crash or Windows qualification.

## Storage limits and supported profile

The current implementation includes local POSIX and native Windows backends.
Windows storage requires fixed local NTFS. Configure an absolute drive-letter
path. Network shares, removable volumes and unsafe path aliases are refused.
See the [Windows capability table](supported-journeys.md#windows-capabilities-and-reliability)
for the current workflow limits.

Windows concurrent-write and power-loss durability validation remains incomplete.
Full saved-store acceptance and the cause of the historical eight-writer busy
failure remain open in the [Windows checkpoint](specs/windows-parity/tasks.md).
Keep an independent copy of important data. WSL has not been qualified as an
alternative. The implementation does not establish reliability for every Windows
configuration; the [reliability reference](windows-reliability.md) records the
remaining requirements.

A store is private to its configured root. Do not manually edit its versioned
state or lock files. Unsafe symlink/hardlink targets, malformed state and
unsupported versions are refused.

Limits are UTF-8 bytes: title 1 KiB, content 64 KiB, each source field 2 KiB,
next action 8 KiB, request 128 KiB, total state 8 MiB. Lock acquisition waits at
most two seconds. History and retry evidence count toward the state limit;
withdrawal retains them and is not erasure. No automatic extraction, scheduling,
background hooks or migration of existing memories is performed.

### Historical 1.4.0 profile

Release 1.4.0 supported local POSIX filesystems with advisory locks and atomic
replacement. Its Windows path refused before creating the store. The later
fixed-local NTFS implementation, merged in
[PR #275](https://github.com/Smart-AI-Memory/attune-harness/pull/275), does not
change that historical release boundary or establish full Windows parity.
