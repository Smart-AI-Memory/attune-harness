# Workflow reference

Read the selected route's installed `--help` before constructing a command.
The examples below match the CLI this skill ships with. Paths, participant names and
checkpoints are placeholders, not default choices or authorization.

## Calculator walkthrough

Use this recipe when someone asks ChatGPT, Perplexity, or another host to try
the starter calculator. In a disposable Git checkout, commit a `calc.py` whose
`add(a, b)` returns `a - b` and a protected `tests/test_calc.py` that asserts
`add(2, 2) == 4`. Activate the Harness environment with Python and pytest.

Locate the [tutorial participant registry](../assets/calculator/participants.json)
in the installed skill. It includes a scripted worker that replaces `a - b`
with `a + b` and a reviewer that acknowledges the proposal. If the host exposes
only the skill text, obtain `examples/starter/participants.json` from the source
commit for the installed Harness release. Save it outside the calculator checkout.

Run **`init`** to freeze the scope and protected test. It also writes a
review-only `participants.json` in the checkout. For the first **`plan`**
preview, pass the absolute path to the tutorial registry in `--config`.
Keep the task directory outside the checkout.

<!-- journey: skill-calculator-preview -->
```sh
attune-harness init --for plan --goal "Repair addition" \
  --project "/path/to/repo" --scope calc.py \
  --interpreter "/path/to/venv/bin/python" --tests tests/test_calc.py \
  --task-dir ~/harness-tasks/starter-plan
attune-harness plan --request ~/harness-tasks/starter-plan.work.json \
  --project "/path/to/repo" \
  --config "/path/to/attune-harness-skill/assets/calculator/participants.json" \
  --task-dir ~/harness-tasks/starter-plan
```

Before asking for approval, open the draft's `record_path` and verify that
`request.config.path` points to the selected tutorial registry. Show the
checkpoint, the permitted change to `calc.py`, and the protected test. Stop
there for a preview. When the user approves the checkpoint and requests the
build, accept it and run **`build`** in the same checkout with `--allow-external`
for the scripted participants.

## Plan and build

Prepare `work.json` from the user's intent, explicit participant assignments,
inputs, budgets, controls and ordered tasks. Select prompt, XML or Spec according
to the work's requirements; do not turn a simple task into mandatory spec work.
For file construction, freeze supported effects and protected verification before
acceptance. Do not guess the request/effect schema from these command examples.

In a Harness source checkout, read `docs/cli-guide.md`,
`docs/specs/plan-build/dependent-build.md` and the request construction in
`scripts/check_installed.py` (`FREEZE` and `journey_checks`). For an installed-only
environment, consult the same files at the installed version's repository tag;
the CLI guide at
`https://github.com/Smart-AI-Memory/attune-harness/blob/vVERSION/docs/cli-guide.md`,
with the installed version for `VERSION`, is the baseline for this skill. If matching schema documentation is unavailable,
report that gap instead of fabricating a build manifest.

```sh
attune-harness plan --request work.json --project /path/to/checkout \
  --config /path/to/participants.json --task-dir /path/outside/checkout/task
```

Read returned questions and the current checkpoint. If a configured planner is
needed and dispatch is authorized, use `plan --task-dir TASK --run` with its
authorized dispatch flags, then `--stage --checkpoint CHECKPOINT`. Stage retains
a new unaccepted draft; it is not scope approval. Resolve retained findings and
questions before accepting the current draft:

```sh
attune-harness plan --task-dir TASK --accept --checkpoint CHECKPOINT
attune-harness build TASK --allow-external --max-operations 4
attune-harness status TASK
attune-harness resume TASK --allow-external
```

Native participants additionally require `--allow-native`. Add flags only within
authorization; accepting the plan alone is insufficient. Importing a legacy plan
with `--import-plan` never imports its approval. An outside-project import needs
the explicit `--allow-outside-project` flag and retains a conversion receipt.

Plan/build pause returns 1; blocked/failed execution returns 2. Exit 0 still needs
the result's status to distinguish draft, accepted and completed work.

## Review

Prepare the document, local evidence corpus and verification-context JSON. The
registry selects an assessor and, for independent review, a separate reviewer.
Collect missing inputs through the returned form. `--accept --intake-only`
prepares accepted inputs without execution; use acceptance only for a scope the
user has authorized. An execution example is:

```sh
attune-harness review --goal "Check the guide against project evidence" \
  --project /path/to/project --config /path/to/participants.json \
  --document docs/guide.md --context context.json --corpus docs \
  --query "retention policy" --criteria "Identify unsupported claims" \
  --assessor alpha --accept --task-dir /path/to/review-task
```

For a second assignment add `--plan independent-review --reviewer beta`.
Command/native participants need `--allow-external` and the corresponding user
authorization. `--pause-after 2` saves an interruption; inspect `status TASK`,
then `resume TASK`. A completed review is not proof that its narrative is correct.

## Fix

Use an exclusively owned clone with a local `.git` directory, not a linked
worktree. Keep task state outside it. The bounded POSIX profile replaces listed
existing UTF-8 files; creation, deletion, renames and links are unsupported. Read
the installed route and platform limits before preparing a repair.

Prepare the failing probe before dispatch: `argv`, `cwd`, `timeout`,
`max_output_bytes`, `environment` and `oracle_paths`. Keep the probe and its
oracles protected from the worker. Inspect the registry and choose the authorized
review policy. Example after concrete scope acceptance:

```sh
attune-harness fix --goal "Repair addition" --project /path/to/parent \
  --checkout /path/to/parent/dedicated-clone --scope src/math.py \
  --probe /path/to/probe.json --config /path/to/participants.json \
  --worker alpha --reviewer beta --review required \
  --criteria "The frozen probe passes without changing its oracle" \
  --task-dir /path/outside/clone/fix-task --accept --allow-external
```

The host applies the proposed replacement and records failed-before/passed-after
evidence. Required native review needs a different configured model. Inspect
uncertain writes before using `reconcile-task`; never treat cancellation as rollback.

## Test

Select a supported local POSIX Git checkout, working-tree change scope and an
interpreter containing the project's test dependencies. State capture and actual
pytest execution are separate steps:

```sh
attune-harness test --project "/path/to/repo" --scope src/example.py \
  --interpreter "/path/to/venv/bin/python" --task-dir "/path/outside/repo/test-task"
attune-harness test --task-dir "/path/outside/repo/test-task" \
  --checkpoint PREVIEW_CHECKPOINT --accept
attune-harness status "/path/outside/repo/test-task"
attune-harness resume "/path/outside/repo/test-task"
```

Present the preview's selected checks and excluded coverage before acceptance.
To test completed repair/build output, use `--from-task TASK` instead of
project/scope, with a new task directory; the test preview needs its own acceptance.
Changed source or completion evidence invalidates that handoff.

The interpreter supplies pytest and dependencies. Plugin autoload is disabled;
use `--pytest-plugin` only for required project plugins. `test`/`resume` return
0 for passed tests, 1 for preview/failure/no executed tests, and 2 for interrupted
or blocked execution. Collection-only and all-skipped runs are not passing tests.

## Status and resume

Use the task directory returned by the workflow, not a guessed task ID. `status`
is read-only; inspect its outcome rather than equating exit 0 with verified work.
`resume` may dispatch participants or effects under the saved policy. Confirm the
remaining work is within authorization. Completed attempts replay saved evidence;
uncertain attempts require inspection/reconciliation, not automatic repetition.

## Pause and return to work

Use the existing [CLI pause-and-return procedure](https://github.com/Smart-AI-Memory/attune-harness/blob/main/docs/cli-guide.md#pause-and-return-to-work)
for one saved `feature-work-v1` task. Inspect its actual directory with
`status --format json`; read its current status, identity, revision and next
action. Verify the profile from the validated saved owner; feature-work status
JSON does not repeat `task_profile`. If another profile owns the task, preserve
its existing status/recovery
route rather than manufacturing a feature-work record.

Before leaving, retain a new caller-owned UTF-8 continuation note outside the
effects checkout. Copy the observed task identity/revision and record current
time with timezone, source, actual stopping point and attributed external
reports. Preserve old note versions. Do not silently rewrite saved answers,
guess progress or scan for a different task. The note schema and optional
briefing are documented in the linked procedure; no new storage or automatic
capture is implied.

Generate static HTML with `status --format html --continuation FILE`. Use one
verified installed environment and save output only after a successful command,
as the documented wrapper does. Retain task, note and report paths in the
existing handoff/chat. On return, inspect and regenerate before opening that
report. Keep an older report visibly historical if current inspection fails.
The released forms companion does not expose this general briefing.
If the host blocks local HTML, use the same task/note with `--format markdown`
and return the readable briefing and handoff in the conversation or file viewer.
This text fallback has no interactive reply controls and does not establish
rendered-browser behavior. Do not treat a queued opening request as visible output.

Let the user recover the goal, stopping point, evidence, uncertainty and next
action. The report's **Continue with guidance**, **Correct context** and
**Ask a question** controls prepare local text; **Copy reply** does not send,
accept or execute it. A current design question uses **Discuss next decision**.
Reinspect task/note when
the user returns a reply. Reopening a briefing alone never calls `resume`.

Without a note, render Markdown/HTML without `--continuation` and disclose the
missing stopping point/baseline. Historical notes and stale/uncertain task
guidance must not become retry instructions. The note applies only to the primary
task in an explicit collection. No filesystem discovery, background refresh,
automatic sending, paid dispatch or new execution authority is added.
