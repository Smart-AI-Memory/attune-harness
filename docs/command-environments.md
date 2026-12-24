# Command participant environments

Harness introduced the opt-in policy in 1.6.0 and includes it in 1.7.0.
If you keep 1.5.1 for rollback, use its original registry because 1.5.1
rejects the `environment` field.

Add `environment` to a trusted `command` participant configuration to opt in to
`command-env-v1`. The policy applies to consultation, review, assessment, repair,
planning and build command participants. Native CLI adapters, provider clients,
signed plugins and the generic process runner keep their existing behavior.

```json
{
  "adapter": "command",
  "command": ["/absolute/path/to/python", "-I", "-X", "utf8", "/absolute/path/to/peer.py"],
  "timeout": 30,
  "tools": [],
  "max_turns": 1,
  "max_tool_calls": 0,
  "environment": {
    "profile": "command-env-v1",
    "passthrough": ["SERVICE_TOKEN"]
  }
}
```

Replace both example paths with existing absolute paths. On Windows, use a
fully qualified drive or UNC path, such as `C:\\Tools\\Python\\python.exe` in
JSON. `C:python.exe`, `\\python.exe` and a bare executable name are refused.
Consultation seats use the same `environment` object with their existing
`identity`, `timeout` and `command` fields.

The passthrough list grants exact variable names from the parent process at
each dispatch. It accepts at most 64 portable ASCII names, each at most 128
characters. Names must be distinct ignoring case. POSIX lookup is case-sensitive;
Windows lookup ignores case and refuses ambiguous spellings. Missing declared
variables and invalid values refuse dispatch. An explicitly present empty value
is allowed. The configuration contains no secret values or wildcards.

The finite baseline contains:

- `PATH`: Python's system default search path on POSIX; absolute `System32` and
  Windows directory entries derived from `SystemRoot` on Windows.
- `HOME`, `TMPDIR`, `TMP` and `TEMP`: directories owned by this invocation.
  Windows also sets `USERPROFILE`, `APPDATA` and `LOCALAPPDATA` under the temporary
  home, and sets `SystemRoot` and `WINDIR` from the validated Windows root.
- `LANG=C`, `LC_ALL=C`, `PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`,
  `PYTHONDONTWRITEBYTECODE=1` and `PYTHONNOUSERSITE=1`.

Python's `-I` and `-E` options ignore `PYTHON*` environment variables. An isolated
Python command must request UTF-8 itself, as `-X utf8` does in the example, or use
binary buffers with explicit UTF-8 encoding and decoding. The environment policy
does not force every program's encoding.

An explicit passthrough grant overrides a baseline value. Granting `HOME`,
`USERPROFILE` or `PATH` deliberately restores access to that parent setting;
consider what the command can then discover or execute. Command wrappers that
use provider authentication must name their required variables explicitly.
The policy does not strip credentials from native CLI or provider adapters.

The scratch parent comes from the host's temp-directory setting, or a fixed OS
fallback when no setting is present. It must exist outside the command working
directory and the host's protected source, corpus and task-state roots. Path
aliases are checked by filesystem identity. The policy ignores `tempfile`'s
cached directory. Scratch remains available until the owned process operation
returns, then cleanup runs. An OS or recursive cleanup failure retains the owned
outcome and records `scratch_cleanup: "failed"`; it does not claim removal.

This policy filters environment inheritance. It is **not an OS sandbox**. It
does not block file access, native credential stores, networking, OS-added
environment variables or a command that reads other host resources. A child
can print a secret it has accessed; the existing output receipts are not a
general secret-redaction system.

## Authority and retained records

The policy object is part of the accepted participant configuration and its
existing digests. Add or change it before preparing or accepting work; changing
accepted configuration requires the owner's existing revision and acceptance
flow. Values are copied only when the command is dispatched. A later accepted
turn can therefore use a rotated named credential without storing its value in
the configuration. Replay of completed work does not rebuild an environment or
dispatch another command.

New command identity metadata records the profile, the policy digest and the
actual environment key names. It records no values or value fingerprints.
Migration notices are added only to display copies and Python warnings at an
actual legacy dispatch. Saved records, receipt bytes, checkpoints, form digests
and acceptance bindings are not rewritten to add notices. An unused legacy
registry entry does not produce a usage notice.

## Migrate legacy configurations

Omitting `environment` retains full parent inheritance during the compatibility
window. Selected legacy commands show notices in CLI and GUI presentations;
Python dispatch emits `CommandEnvironmentDeprecationWarning`. Add the finite
policy and explicit names, validate the absolute executable, then prepare or
revise and accept the configuration through its existing owner.

Harness retains full parent environment inheritance through **1.10.0** for
command participants that omit `environment`.
The earliest removal release is **1.11.0**, and the first notice shipped in
**1.6.0**. See the [machine-readable deprecation register](deprecations.json).

### Refresh a calculator draft after correcting its registry

For an unaccepted calculator draft, you can keep the same task ID after
correcting the executables in its registry. Use this route only when the
registry belongs to this practice task and those paths are the only changed
inputs. Leave shared registries alone. If the project, test or interpreter
also changed, inspect those changes before refreshing the draft.

Run `attune-harness status ~/harness-tasks/starter-plan`. Check the task ID,
the saved registry path in the record and the checkpoint. Correct both command
participants in that registry to use the verified absolute Python path. Run
status again. Expect the same task ID and checkpoint with a stale status.

Save `{}` in a new `corrections.json` outside the checkout. The empty object
keeps your intent fields and refreshes the saved inputs. From that file's
directory, substitute the checkpoint you just inspected and run the command below.

```sh
attune-harness plan --task-dir ~/harness-tasks/starter-plan \
  --revise corrections.json --checkpoint "<current-checkpoint>"
```

Reopen the task with status. Before accepting, verify the same task ID, the
new revision and checkpoint, both participant commands, the registry digest,
the scope and the protected test. The revision requires a fresh approval.
For a task that has already attempted a build, follow its recovery guidance.

### Replace one draft that uses a shared registry

Keep the shared registry intact. Save a private copy outside the checkout
and correct the two participant commands there. Record the original draft's
task directory, task ID, checkpoint and current intent from its saved record.
Use the original request and a new, unused task directory to preview the
replacement. Substitute the project and private registry paths.

```sh
attune-harness plan --request ~/harness-tasks/starter-plan.work.json \
  --project "/path/to/repo" --config "/path/to/private/participants.json" \
  --task-dir ~/harness-tasks/starter-plan-private
```

The replacement has its own task ID. The original request file can lack
edits made after the first preview. Before approval, compare the saved
drafts' intent, scope, constraints, participants, effects and protected
tests. Confirm the replacement points to the private registry and its digest.
For a missing context edit, use the [calculator correction instructions](cli-guide.md#correct-the-calculator-draft)
on the **replacement** directory with its current checkpoint. Reopen and
compare again. Stop if any other difference is unexplained.

When using the replacement, identify it by its directory and task ID.
Reopen the other drafts after a build. A build that changes their checkout
can make their saved evidence stale even though the shared registry and
their approval records are unchanged.
