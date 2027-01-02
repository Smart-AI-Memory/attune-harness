# CLI guide

Full usage for the `attune-harness` commands: arguments, exit codes, supported
profiles and recovery controls. The [README](../README.md) gives the short version.
Updated on December 20, 2026.

## Installation

The installation instructions below describe Harness 1.10.0. Before publication,
follow the [candidate wheel procedure](installation.md#check-the-1100-candidate)
and check the [readiness record](release-readiness-1.10.0.md).

For the published [Harness 1.9.0 release](https://pypi.org/project/attune-harness/1.9.0/),
see the [1.9.0 installation guide](https://github.com/Smart-AI-Memory/attune-harness/blob/86fb16f64940d6805430daf77eb8f377ab78398f/docs/installation.md).
For other installed versions,
check `attune-harness COMMAND --help` and use the guide for that release.
Historical walkthroughs retain their original version and runtime.

After [PyPI lists 1.10.0](https://pypi.org/project/attune-harness/1.10.0/), install
it in its own environment:

```sh
uv tool install --python 3.12 'attune-harness==1.10.0'
```

The base carries the forms, verification, local retrieval, review, test, MCP and
acceptance dependencies. Add Redis or Voyage when you need those integrations;
`all` includes both and excludes `plan-oauth` and experimental native memory.
The separate [participant funding guide](participant-funding.md) describes
explicit OpenAI API funding and the `openai-plan` software profile, its exact
runtime limits and outstanding live qualification. Harness 1.10.0 requires
Python 3.12 or later. Earlier releases retain their original Python minimum.
The [installation guide](installation.md) covers executable checks, alternatives,
optional profiles, selection of the managed Python interpreter for module and
fixture commands, and separate host-plugin setup. The example below needs no
API key or attune-ai installation; Voyage retrieval needs a Voyage API key and
makes paid calls.
Harness and attune-ai cannot share one environment:
they pin different lines of the MCP SDK, and installing Harness over attune-ai
replaces attune-ai's; an isolated install avoids that, and `mcp-serve` says so
if it finds the two side by side.

## Checks and receipts

A participant produces output; a separate check decides whether it meets the
criteria. This local example needs no API key:

<!-- journey: checks-and-receipts -->
```python
from attune_harness import Check, Output, Task, run

class Worker:
    def run(self, task: Task) -> Output:
        return Output("4")

receipt = run(
    Task("addition", "Compute 2 + 2", ("Return the integer result",)),
    "example-worker",
    Worker(),
    lambda task, output: Check(output.text == "4", "Compared with independent arithmetic"),
)
print(receipt.status.value)  # verified
```

Change the worker to return `"5"` and the same call returns `rejected`, with the
output and the check's evidence still attached. If the participant or the check
raises, the status is `failed` and the receipt names the stage and the error. `run`
executes once. It never retries on its own.

`attune-harness` with no arguments runs the installed demonstration and prints a
JSON receipt. For `python -m` commands or Python API examples, use the
[selected runtime's interpreter](installation.md#select-python-for-module-and-fixture-examples).

## How people and AI work together

People can direct or intervene in work through the task verbs. **Specs are the
principal authoring form for complex features and constructs**, with human
decisions at the applicable quality gates. The AI uses operational commands to
carry out accepted work and produce evidence.

The design calls for Harness to choose the authoring form that fits the work:

| Authoring form | When it fits |
|---|---|
| Clear one-shot prompt | The request already expresses a bounded, understandable task |
| XML-enhanced prompt | Explicit structure makes the instructions, constraints or expected output clearer |
| Spec | Complex features or constructs need durable requirements, planning and acceptance criteria |

These are alternative forms, not mandatory steps through every level. Humans can
use task verbs with any form; the form does not change existing authorization or
gate requirements. The work contract selects among these forms using explicit work requirements.
The CLI now provides bounded plan/build journeys alongside review/fix intake and
scoped test execution; native planning/building quality still needs qualification.

Many commands primarily serve the AI and its integrations. Users can inspect or
operate them directly when useful; learning their syntax is not the onboarding
goal. The compact CLI catalog presents the execution interface:

```text
attune-harness --help

Getting started
  init         Write a starter participant registry

Task execution
  plan         Define intent and accept its scope
  build        Execute accepted tasks and protected checks
  review       Assess a document against project evidence
  fix          Repair scoped files and check the result
  test         Test a captured change and retain the evidence

Task controls
  status       Inspect a saved task
  resume       Continue a saved task

AI tools and integration
  --help-all   Browse operational tools and compatibility commands
```

For direct use, `attune-harness COMMAND --help` explains the options.
The full catalog groups older compatibility commands separately; existing scripts
keep their original commands and arguments. Ship and the approved reflect follow-on remain planned routes.

Development reading: [one blog draft on controls, potential savings and the user
journey](blog/controls-savings-user-journey.md), with
[warning and guidance examples](user-guidance-examples.md). Proposed message
copy is labeled separately from existing behavior and measured results.

For ongoing content maintenance, use the [opportunity log](opportunity-log.md)
and [documentation review checklist](documentation-maintenance.md).

## Codex skill

For discovery through the Plugins list, use the separate
[Attune Harness plugin package](codex-plugin.md). The instructions below install
the standalone skill only; Attune-AI is a different plugin.

The repository's [attune-harness skill](../.agents/skills/attune-harness/SKILL.md)
routes natural-language tasks to the existing CLI. For example:

```text
Use $attune-harness to test my changes to src/example.py.
Use $attune-harness to inspect the task at /path/to/saved-task.
```

Codex discovers repository skills in `.agents/skills`. For use across projects,
copy the entire `.agents/skills/attune-harness` directory, including `references`
and `agents`, into `~/.agents/skills/attune-harness`. Inspect an existing
destination before replacing it; a user copy is a snapshot and must be updated
deliberately when the repository skill changes. Having both copies can produce
two selector entries. These discovery locations and automatic reload behavior
are described in the [Codex skill documentation](https://developers.openai.com/codex/skills/).
If a new skill does not appear, restart Codex.

The CLI must also be installed in the environment the agent uses. The skill
checks the selected route's installed help before dispatch.
It does not add new CLI verbs or install a host plugin, and the Python wheel
does not contain it. `review` checks a document against evidence; `test` runs
checks on captured changes. Neither a source-security audit nor test generation
is implied by those names. `ship` and `reflect` remain planned routes.

## Readable output

Every verb prints one JSON envelope, for the agent and for scripts. Add
`--format markdown` to `plan`, `build`, `review`, `fix`, `test` or `resume` to
print the same result for people: the envelope's own Markdown where it has
one, otherwise its status, outcome and any refusal, then where the record is
saved and what to do next. The exit code does not change. `status --format
markdown` (or `html`) works for every saved task.

### Read a prepared command

The JSON envelope's `next_action` can contain a command, explanatory text or
both. Parse the JSON before reading that value: the serialized display can
contain JSON escapes such as `\\` for a backslash, `\"` for a quote or
`\u00e9` for a Unicode character. Those escapes describe the string; they are
not the command to paste into a shell. Inspect the decoded value and use only
its command portion after reviewing the proposed action.

On Windows, prepared commands use PowerShell quoting. Harness 1.8.1 preserves
literal spaces, dollar signs, backticks, apostrophes and Unicode characters in
Windows PowerShell 5.1 and PowerShell 7. The formatter also preserves a path's
trailing backslashes without consuming the next option. Keep the rendered
quoting intact and use the shell for which the command was prepared; POSIX
commands use POSIX quoting. See the [Windows capability guidance](supported-journeys.md#windows-capabilities-and-reliability)
for the tested profiles and remaining limits.

Reading or preparing a command does not accept a plan or authorize execution.
Inspect the current saved scope and follow the command's existing review and
execution steps.

## Get started with a participant registry

`plan`, `review` and `fix` read a participant registry, `participants.json`,
naming who plans, works, assesses and reviews. `init` writes a starter one into
the project:

<!-- journey: init -->
```sh
attune-harness init
attune-harness init --profile claude --project /path/to/repo
```

The default `demo` profile has two deterministic participants that call no
model, enough to run the review intake and the bundled examples offline.
`claude` and `codex` name a lead and a reviewer on different models, since a
required native review needs one. Writing them authorizes nothing: running them
still needs `--allow-external` and `--allow-native`, and may incur provider
costs. `init` refuses to replace an existing registry unless you pass
`--force`, which keeps the old file as `participants.json.bak`. Its JSON names
the next command to run. When `plan`, `review` or `fix` finds no registry, the
refusal's `next_action` names `init`.

## Plan and build

### Preview a task from the command line


In a POSIX shell, start from the parent of a Git project named `your-project`.
The project must have an existing commit, no `participants.json`, and an
uncommitted change in `src/example.py`. Its `.venv/bin/python` interpreter must
have pytest installed, and `attune-harness` must be available on your path.
The sibling directory `../test-task` must not already exist. The commands run
from the repository root after `cd`.

<!-- journey: first-run -->
```sh
cd your-project
attune-harness init
attune-harness test --project . --scope src/example.py --interpreter .venv/bin/python --task-dir ../test-task --format markdown
attune-harness review --goal "Check README.md against project evidence" --intake-only
```

**Expected result:** **`init`** writes starter participant configuration.
**`test`** previews the selected tests and saves the plan for your review;
**`review --intake-only`** prepares the review intake. These commands do not
run a model. Preview and intake-only draft commands can return exit status `1`
with their expected draft result. This example's executable journey is checked
on POSIX; it does not establish that the interpreter path works unchanged on
Windows.


Start with [your first plan and build](#complete-your-first-plan-and-build)
below. For historical observations, the
[preparation walkthroughs](tutorials-1.5.0-candidate.md#choose-a-walkthrough)
retain their original source and fixtures.

### Complete your first plan and build

Start with a small goal and agree on the affected files, constraints and checks.
For your own feature, ask your assistant to prepare that contract and identify
participants that can do the work. Inspect the draft before accepting it;
acceptance records scope, and a separate build action starts execution.

To try those steps without a model call, use the local calculator example below.

Before you begin:

- Run `git --version` in the shell you’ll use for practice before creating any
  files. If the shell can’t find Git, open a terminal with Git on its PATH or
  [install Git](https://git-scm.com/install). Run `git --version` again, then
  continue with the same practice directory.
- Use one [selected runtime](installation.md#select-python-for-module-and-fixture-examples)
  containing Harness and pytest. Activate it so both `attune-harness` and `python`
  use that environment. Run `python -m pytest --version` before creating the
  request. The arithmetic demo can report `verified` even when pytest is missing.
  If you see `No module named pytest`, stop before **`init`**. For a fresh
  uv tool installation, add `--with pytest==9.1.1` after `uv tool install` in
  the install command for your Harness version. To keep an existing installation
  intact, use a [separate virtual environment](installation.md#install-with-pipx-or-a-virtual-environment)
  and include `pytest==9.1.1` alongside Harness in the pip install command.
  Activate the new environment and check the pytest version again.
- Locate the tutorial registry before you create the first plan. In ChatGPT or
  Perplexity, use `assets/calculator/participants.json` from the installed
  Harness skill. In a matching source checkout, use
  `examples/starter/participants.json`. For a skill installed without assets,
  download the registry from the source commit for your runtime and keep it
  outside the calculator checkout. [Harness 1.9.0 tutorial registry](https://raw.githubusercontent.com/Smart-AI-Memory/attune-harness/86fb16f64940d6805430daf77eb8f377ab78398f/examples/starter/participants.json)
- Use a dedicated, committed Git checkout at `/path/to/repo`. Keep the new task
  directory `~/harness-tasks/starter-plan` and its request outside it. Neither
  output should already exist.
- In that scratch checkout, prepare the following two files and commit them.
  The existing addition function is deliberately wrong; the protected test
  defines the intended result.
  If Git reports `Author identity unknown`, run
  `git config --local user.name "Your Name"` and
  `git config --local user.email "you@example.com"` from the practice checkout.
  Use your Git identity, then retry the commit with the same staged files.

`calc.py`:

```python
def add(a, b):
    return a - b
```

`tests/test_calc.py`:

```python
from calc import add


def test_add():
    assert add(2, 2) == 4
```

**`init --for plan`** writes the work request, with its effects manifest frozen,
beside the task directory (`starter-plan.work.json`
for `--task-dir ~/harness-tasks/starter-plan`), outside the checkout the
manifest freezes. The example command participants in
`examples/starter/participants.json` make the change: `lead` applies one
declared replacement (`calc.py`, `a - b` to `a + b`) and `reviewer` approves
without judging. They are example code, carried inline as `python -c` with a
readable copy in `examples/starter/worker.py`, so they need `python` on PATH.
Replace `/path/to/examples/starter/participants.json` below with that registry's
absolute path. Use the protected test to check the arithmetic. Use your own
participants for real work: the default demo participants that **`init`** writes are for review and
cannot build. On Windows, also check the
[supported effects profile](supported-journeys.md#windows-capabilities-and-reliability).

If you reopen a draft in a new terminal, check Python again before you
accept. A draft can still say it's ready for review when a participant's
Python is missing. For the tutorial's bare `python` command, check that
`command -v python` (PowerShell: `Get-Command python`) points to the
environment you selected. If you configured an absolute path instead,
check that the file at that path still exists and is executable.

The same path can point to a different program. If you suspect a change,
don't run it or accept the draft. Compare the file's SHA-256 with a trusted
value for that exact executable from setup. If it differs or you have no
trusted value, restore the original environment before continuing.

If the launcher or a participant can't find Python, stop. Restore the
original environment and reopen the same task with **`status`** (step 5).
Check the task ID and checkpoint against your preview. Don't run **`init`**
again or accept a different checkpoint without reviewing the draft again.

Once you trust the interpreter, check that it can still start pytest.
Activate the environment you used in step 1 and confirm that `python`
matches the **`--interpreter`** path you supplied. Run
`python -m pytest --version`. If it fails, stop before accepting.
Restore pytest in the original environment and repeat the check.
A passing arithmetic demo doesn't check pytest.

Run one command at a time. For step 2, use the **`plan`** command in this guide
with the tutorial registry you selected. The preview command printed by
**`init`** uses the project's `participants.json`. If that file doesn't exist,
step 1 creates it with review-only participants.

Stop after the preview and inspect `request.config.path` in the saved
`record.json`. If it points to a different registry, stop before accepting.
When you approve the plan, copy its current `checkpoint_digest` into
`<preview-checkpoint>`. The final two commands are separate execution and
inspection steps.

<!-- journey: plan-starter -->
```sh
# 1. Prepare the request.
attune-harness init --for plan --goal "Repair addition" \
  --project "/path/to/repo" --scope calc.py \
  --interpreter "/path/to/venv/bin/python" --tests tests/test_calc.py \
  --task-dir ~/harness-tasks/starter-plan
# 2. Preview and inspect the draft.
attune-harness plan --request ~/harness-tasks/starter-plan.work.json --project "/path/to/repo" \
  --config "/path/to/examples/starter/participants.json" \
  --task-dir ~/harness-tasks/starter-plan
# 3. Accept the current checkpoint after review.
attune-harness plan --task-dir ~/harness-tasks/starter-plan --accept \
  --checkpoint <preview-checkpoint>
# 4. Start the configured local commands separately.
attune-harness build ~/harness-tasks/starter-plan --allow-external
# 5. Inspect the saved result.
attune-harness status ~/harness-tasks/starter-plan
```

The starter request carries the goal, the scope and the named tests as its
acceptance evidence. Add context and constraints to that file before the first
**`plan --request`**. After preview, editing the input file does not change the
saved draft. To [correct the calculator draft](#correct-the-calculator-draft),
stop before step 3 and use **`plan --revise`** with the current checkpoint.
Review the revised [work contract](specs/plan-build/work-contract.md) before
deciding whether to accept it. Writing a request accepts nothing.
Preview and `--accept` remain separate steps.

| Step | Expected result | What to inspect before continuing |
| --- | --- | --- |
| Prepare with **`init --for plan`** | `created`; request path returned | Read the returned `.work.json` and participant registry for goal, file scope, assignments, budgets and protected test. The frozen request lives outside the effects checkout. |
| Preview with **`plan --request`** | `draft`; current checkpoint returned | Intent, ordered work, checks, unresolved questions and current checkpoint. Use `status TASK --format markdown` for a readable view. |
| Accept with **`plan --accept`** | `accepted`; acceptance receipt retained | Acceptance applies to this checkpoint. Changed requirements need a revised draft and acceptance. |
| Start with **`build`** | `completed` when the work and checks finish | `--allow-external` permits the configured local command subprocesses in this example. It is a separate execution decision; it grants no paid-model permission. |
| Inspect with **`status`** | Saved status and evidence | Confirm completion, file changes, protected check results and any blocking finding. A successful inspection exit alone does not establish successful work. |

If **`init`** reports `File exists` or `WinError 183` for `~/harness-tasks`,
check whether that path is a file. If it is, keep the file and choose a new
task directory outside your calculator checkout, such as
`~/calculator-tasks/starter-plan`. Repeat step 1 with the new `--task-dir`.
In step 2, use the returned `.work.json` path for `--request`. Replace
`~/harness-tasks/starter-plan` with your new task directory in every
calculator command from step 2 onward, including **`status`** and the
[draft correction commands](#correct-the-calculator-draft).

If preview reports `Not a regular input file` for the path after `--config`,
check whether the task directory exists. If it doesn't, keep the original
`.work.json` request. Leave the demo `participants.json` that **`init`** wrote
in the calculator checkout unchanged. Keep the tutorial registry outside
that checkout, correct its absolute path in step 2 and repeat only that step.
Confirm the preview shows `draft` and review it before accepting.

If the task directory already exists, inspect it with **`status`** before
retrying. Replacing the demo file changes the checkout that **`init`** recorded.

Read the saved result without dispatching more work:

```sh
attune-harness status ~/harness-tasks/starter-plan --format markdown
```

Inspect the change to `calc.py` in the dedicated checkout as well as the saved
test evidence. Keep the returned task directory so you can find the result
again. This journey and the **`fix`** starter below run in CI as printed.

If work pauses, inspect **`status`** before using **`resume`** within the existing
execution authority. A completed attempt reuses saved evidence; an uncertain
operation needs the [recovery procedure](recovery-workflow.md). If source, tests
or configuration changed after capture, resolve the reported mismatch before
continuing. Do not reuse an old checkpoint or start a replacement task to bypass
an unresolved operation.

### Correct the calculator draft

Run `attune-harness status ~/harness-tasks/starter-plan`. Check the task ID,
revision and current intent. If the task is stale, follow its recovery guidance
first. The original `.work.json` can be out of date. Copying its entire
`intent` can clear constraints you added later.

To change only the context, save this example as `corrections.json` outside
the checkout. Include only the fields you want to change. A supplied list
replaces that whole list, so keep any existing context you still need.

```json
{"intent": {"context": ["The calculator should add two integers."]}}
```

From the directory containing that file, replace `<current-checkpoint>` with
the `checkpoint_digest` from the draft you just inspected.

```sh
attune-harness plan --task-dir ~/harness-tasks/starter-plan \
  --revise corrections.json --checkpoint "<current-checkpoint>"
```

If Harness refuses the checkpoint, run **`status`** again. Check the task ID
and review the intervening changes. To add context, copy the latest
`intent.context` list into the same field in `corrections.json` and append
your entry. Reusing the old list with a new checkpoint can undo another edit.
If the changes conflict, stop and resolve them before retrying.

After the correction, run **`status`** again. Check that the task ID matches,
all intended context entries are present, and scope and constraints are unchanged.
A revision grants no approval. If you decide to accept the revised draft in
step 3, use its new checkpoint.

### Prepare your own work request

An agent can author a work request from the user's goal. The request records
`intent` (goal, context, exact file scope, constraints, acceptance criteria and
questions), explicit participant assignments and any dependent tasks. Complex
work can import an existing Spec using `--import-plan`; import grants no authority.
For construction, freeze the supported effect manifest and protected verification
commands before accepting the work. See [the contract](specs/plan-build/work-contract.md)
and [bounded build profile](specs/plan-build/dependent-build.md).

```bash
attune-harness plan --request work.json --project ./checkout \
  --config participants.json --task-dir ~/harness-tasks/my-work
attune-harness plan --request work.json --project ./checkout \
  --config participants.json --task-dir ~/harness-tasks/my-work \
  --import-plan ~/other-project/.claude/plans/feature.md --allow-outside-project
attune-harness plan --task-dir ~/harness-tasks/my-work --run --allow-external
attune-harness plan --task-dir ~/harness-tasks/my-work --stage --checkpoint CURRENT_CHECKPOINT
attune-harness plan --task-dir ~/harness-tasks/my-work --accept --checkpoint CURRENT_CHECKPOINT
attune-harness build ~/harness-tasks/my-work --allow-external --max-operations 4
attune-harness status ~/harness-tasks/my-work
attune-harness resume ~/harness-tasks/my-work --allow-external
```

This advanced block requires a prepared `work.json` with a frozen effects
manifest. For the bounded single-file starter above, **`init --for plan`** writes
that request and manifest. More complex requests follow the linked contract.
The offline plan, accept,
build, review and status journey in `scripts/check_installed.py` (`FREEZE` and
`journey_checks`) builds one and runs in every platform job.

A task directory may not sit behind a symlink. That rules out `/tmp` on macOS,
which links to `/private/tmp`; the refusal names the link and the resolved path
to use instead. If **`status`** refuses a symlink to a saved task, confirm the
original task directory in your saved receipt. Run `attune-harness status TASK_DIR`
with that directory instead of the symlink.

### Resolve unmapped legacy task context

A legacy plan can retain a task's `<context>` block without including it in the
worker's instructions. The preview shows this block in `import_disclosures`,
and a nonempty block prevents approval. Review the disclosure. Move any
requirements into supported work intent or task fields, remove the unmapped
block from the source plan, and use `plan --reimport` with the current
checkpoint. Review the new checkpoint before you approve it. Harness does not
copy imported context into the work contract automatically.

### Importing a plan from another project

A plan from another project, outside the checkout, is imported by naming it
with `--allow-outside-project` beside `--import-plan` (spec authority Task 5,
D4): the plan is read once through `spec_state` (schema versions 1 and 2; any
other is refused with the next action) and `spec_legacy`, converted exactly
as the implicit import is, and the conversion leaves a receipt, one JSON line
per conversion in `import-receipts.jsonl` beside `record.json`, with the path
as given (in the command line's normalised spelling) and as resolved, the
file's SHA-256, the state comment read, or whether one was present and
ignored, what was mapped, what was not, and the time. A `--reimport` of such
a task, one whose bound plan lies outside the project, appends a second line;
a receipts file that cannot take the line, full, linked or not a regular
file, refuses the conversion before anything is saved, with the next action.
A plan the flag names that resolves inside the project is refused: import it
without the flag. The plan is only read. Without the flag a plan outside the
project, or behind a symlink, is refused as before. The sequence with its
envelope, its receipt and its refusals is
[the R4 journey](journeys/r4-legacy-spec-state.md).

### Save a status report safely

Redirecting `status` straight to a file with `>` clears the file before
Harness checks the task. To keep the last report if inspection fails,
paste this function once in your Bash session. It waits for a successful
inspection before opening the destination for writing.

```bash
save_harness_report() (
  local destination="$1" output rc
  shift
  output=$(attune-harness status "$@") || {
    rc=$?
    printf '%s\n' "$output" >&2
    exit "$rc"
  }
  printf '%s\n' "$output" > "$destination"
)
```

Choose a private folder and a dedicated report filename. Replace the task
path with yours. Use the last example only if you saved a continuation
note for this task.

```bash
save_harness_report task-status.md ~/harness-tasks/my-work --format markdown
save_harness_report task-status.html ~/harness-tasks/my-work --format html
save_harness_report return-to-work.html ~/harness-tasks/my-work --format html --continuation pause.json
```

If inspection fails, the previous file still describes the earlier check.
Correct the path or choose the matching note and repeat the command.
Reopen the HTML and check the capture time before acting.

The overview leads with the goal, next useful step, stopping point, reported
progress, changes and open decisions. The HTML's expandable supporting details
retain checks, choices, task identity and evidence. It works without a server or
network resources. It does not refresh: inspect again before acting. Completed
planning is still a draft, and stale passing checks do not establish current
completion. Output contains local paths and task intent; choose where to share it.

### Browser forms

For browser draft intake and explicit intent approval in the **forms companion**, register a
canonical absolute saved feature-work draft directory and enable form actions:

```bash
python -m attune_harness.gui --task /absolute/path/to/task --edit
```

The private launcher link grants access only to this local forms session. Without
`--edit`, inspection is read-only. Refresh lists registered drafts. With one draft, the workspace opens its current
form directly; accepted work shows read-only answers. Click **Continue form**
for remaining questions or **Review your answers** for the current preview.
Save partial answers, review the preview, then click **Approve this work request**
or **Keep as draft**. The first records approval; the second leaves an unapproved
draft. Neither starts work. Saving answers is not approval; approval is not execution or
paid dispatch. Stale checkpoints, replaced forms and foreign-origin submissions
refuse. A restart requires opening a fresh form; retained text is evidence only.

To match a draft card to its saved directory, expand **View saved request**,
then **Technical details**, and copy the **Task** ID. Run
`attune-harness status /absolute/path/to/task` for a directory registered with
`--task`. Compare the returned `task_id` with the card's ID. If they differ,
check the next registered directory. For an accepted request, use **View
accepted request** and check that the matching record shows `status: accepted`.

A same-view reload can restore its current form when the listener, checkpoint,
collector and browser ownership remain current. This requires usable session
storage, navigation timing and an exclusive Web Lock. Saved answers are restored;
unsaved typing is not. Stale or uncertain recovery remains blocked across
**Refresh forms** until you deliberately reopen. When browser support is missing,
click **Continue form** or **Review your answers** to reopen the current form.
Do not resubmit an unconfirmed response. A listener restart needs a new launcher
and collector. Native-browser and human assessment remain pending.

Reopened intake forms show **Saved answers** above the remaining questions,
including the saved goal, success criteria, answered questions and selected
choices. Bold labels flow inline with their saved values, using one ordinary
separating space without adding to an entered leading space. Entered whitespace
is preserved. **Still needed** separates
the remaining questions from the saved answers. Remaining fields start empty;
saved answers are never remapped into
new questions. The full unchanged owner record stays below the form under
**Technical details (optional)**. The approval preview still shows the complete
intent and blocking evidence before an explicit decision. Its main view shows
the questions and their saved answers in plain language. The full unchanged
owner record, action definitions, checkpoint and file-effects JSON stay inside
the initially collapsed **Technical details** disclosure. Blocking reasons from
the owner's retained readiness receipts remain visible above it; unavailable
approval actions remain unavailable.

**Open in browser** requests the same private workspace in your system browser.
It stays available at every width; panels at most 600 pixels wide recommend it.
Click to open, and copy any unsaved answers first. Switching makes the old form
read-only without saving or transferring its answers. Use the current form in
the new view to continue. The system browser decides between a tab and a window;
Harness cannot resize the chat panel or move a window to another monitor. If
opening cannot be confirmed, paste the complete private launcher link from
Terminal into your browser.

For host integrations, `--launch-json` emits one private JSON launch record on
stdout and suppresses automatic external-browser opening:

```bash
python -m attune_harness.gui --task /absolute/path/to/task --edit --launch-json
```

The record contains `type: attune-harness.browser-launch`, `version: 1`,
`origin`, `launch_url`, `editable`, `task_count` and `execution_enabled`.
The server keeps running after this line. Treat `launch_url` as private access
data: it includes a fragment token for this listener, not a permanent task link.
Do not retain it in a shared artifact. A new listener produces a new link.
`execution_enabled` is false in the forms companion; structured launch
does not enable browser builds or dispatch.

An assistant can pass the exact link to an available host browser-opening tool.
Use the built-in browser's **Enter split view** control for chat beside the form;
an opening request alone does not verify rendering or pane order. Reopen the same
link while the listener is alive, refresh, and open the current form to retrieve
saved answers. Unsaved typing needs separate preservation. This is a browser
integration, not a native MCP conversation-panel registration.
See [the opening and resume workflow](../.agents/skills/attune-harness/references/browser.md).

Browser build grants, dispatch, resume and broader GUI navigation remain future
work outside the **forms companion**. `--allow-build-commands` exits 2 before
task/listener/browser effects;
imported server construction with that option also refuses. `/build/preview`,
`/build/start`, resume/grant routes and general `/snapshot` navigation are absent
from the release server. CLI owners and static status remain separately available
under their existing authorization boundaries. Future development instructions in
the [specification](specs/graphical-companion/README.md) are not released scope.

### Pause and return to work

Use this procedure to return to an existing feature-work task after an
interruption. Your assistant can prepare the note and report. The report is
read-only and does not refresh itself; the released forms companion is a separate
intake/approval view, not this return briefing.

1. Before leaving, inspect the actual task directory returned by its owner:

<!-- journey: pause-return-inspect -->
```sh
attune-harness status /path/outside/repo/work --format json
```

   Replace `/path/outside/repo/work` with that saved directory. Read its status
   and next action; exit 0 means inspection succeeded, not that work is complete.
   Ask your assistant to verify that the saved owner's `task_profile` is
   `feature-work-v1`; the status envelope supplies task ID/revision but does not
   repeat the profile. Other profiles keep their own status/recovery route and
   do not accept this continuation format.

2. Ask your assistant to save a new UTF-8 pause note outside the effects checkout.
   Copy the actual task ID and revision from the inspection, use the current time
   with a timezone, and describe where work actually stopped. Preserve earlier
   notes under their own filenames. Leave `progress` empty when no external work
   is established; reported work must name its source and retain its limits.

   This is a format template, not an account of completed work:

<!-- journey: pause-return-note -->
```json
{
  "schema_version": 1,
  "task_id": "COPY-THE-ACTUAL-TASK-ID",
  "revision": 1,
  "recorded_at": "2026-09-25T09:30:00-04:00",
  "source": "Developer's end-of-session note",
  "stopped_after": "Export is implemented; consumer review is next.",
  "progress": [{
    "summary": "The export check passed outside this Harness task.",
    "references": ["reports/export-check.txt"]
  }],
  "next_step": {
    "action": "Review the export with a consumer.",
    "reason": "Check that it fits the support team's workflow."
  }
}
```

3. Generate a report with the same installed environment's Python and
   `attune-harness` executable. Replace the three paths below with the saved task,
   new note and agreed report location. Keep note/report files outside the effects
   checkout and make sure the report's parent directory exists.
   Keep the `r` string prefixes so Windows backslashes are preserved.

<!-- journey: pause-return-report -->
```python
from pathlib import Path
import subprocess

task = Path(r"/path/outside/repo/work")
note = Path(r"/path/outside/repo/pause-note.json")
report = Path(r"/path/outside/repo/return-to-work.html")
result = subprocess.run(
    ["attune-harness", "status", str(task), "--format", "html",
     "--continuation", str(note)],
    check=True, capture_output=True, text=True, encoding="utf-8",
)
report.write_text(result.stdout, encoding="utf-8")
print(report)
```

   The wrapper saves output only after successful inspection. On a refusal,
   `CalledProcessError` retains the CLI diagnostic in `stdout`; ask the assistant
   to inspect it. Keep any earlier report and do not treat it as current. This
   wrapper is ordinary caller code, not a new Harness command or capture API.

4. Retain the task, note and report paths in the existing handoff or chat. When
   you return, ask the assistant to inspect that task and regenerate the report
   using the same procedure, then open the successful HTML file. Copy unsaved
   reply text before replacing or reloading a report. A local snapshot path is
   distinct from the forms companion's expiring private launcher link.

   If the host cannot open a local HTML file, ask the assistant to return the
   same briefing as Markdown and read it in the conversation, file viewer or
   terminal:

```sh
attune-harness status /path/outside/repo/work --format markdown --continuation /path/outside/repo/pause-note.json
```

   Markdown provides the handoff text without interactive controls. Copy
   **Your reply to the assistant** manually. Record this as a text walkthrough,
   not a rendered-browser check. A queued opening request does not confirm that
   a report is visible. Keep host security restrictions in place.

5. Read **Context**, **Goal**, **Desired end state**, **Current focus**,
   **Current position** and **Next action**. Expand the supporting detail if
   needed. Historical notes, changed sources and uncertain operations require
   following the current saved guidance before any retry.

6. Click **Continue with guidance**, **Correct context** or **Ask a question**
   to prepare a reply. A current design-review question instead shows
   **Discuss next decision**. Enter your words where needed, then click
   **Copy reply** and paste the text into your conversation. If clipboard access
   fails, copy the selected reply manually. Nothing is sent, approved or executed
   by the report; unsaved reply drafts clear on reload.

7. Have the assistant reinspect the named task and note before acting. Correcting
   a caller note does not revise accepted task scope. **`resume`** may dispatch
   work and is used only when the current task and existing authorization permit
   it; reopening the briefing does not require **`resume`**.

If no pause note exists, use the saved owner's context without inventing one:

<!-- journey: pause-return-no-note -->
```sh
attune-harness status /path/outside/repo/work --format markdown
```

The report states that no stopping point or comparison baseline was supplied.
Record what you can establish now; do not reconstruct missing observations as
fact. To choose among explicitly supplied tasks, use
[Saved Tasks](#saved-tasks-and-briefing-replies). The note applies to the primary
task only. For this journey's scope and remaining observed acceptance, see the
[return-to-work checkpoint](specs/task-opportunities/README.md).

### Continuation note contract

`--continuation` reads only the named UTF-8 JSON file, at most 32 KiB. It requires
Markdown or HTML; it never changes default JSON or the task. All fields shown in
the template are required; `next_step` may be null and `progress` may be empty.
Each text field is at most 2,048 UTF-8 bytes. At most six progress items and six
references per item are allowed. Unknown fields, wrong task IDs and revisions
absent from retained history fail explicitly.

The note is attributed context, not verified execution. References remain literal
text: the view does not open them or check their claims. The timestamp is supplied
by the author; matching a task/revision does not authenticate authorship. Historical
notes compare saved scope against retained request history, not run progress or
external file activity. Without a note, the view explains the missing stopping
point and comparison baseline. A note's suggested action is withheld for an older
revision, a blocked task or completed work; current Harness guidance always wins.
Edit the note to correct context; use the existing `plan --revise` flow to correct
task intent. Neither action grants acceptance or execution permission.

Omitted `--format` and explicit `--format json` preserve the existing JSON
contract. Markdown/HTML require `feature-work-v1`; other profiles retain JSON.
An inspection succeeds with exit code 0 even when the task is blocked or stale;
read its status and guidance. Invalid records or projections over 512 KiB fail
with an explicit JSON diagnostic and exit code 2 instead of a truncated page.

Use the checkpoint returned by the preceding command each time. `--run` asks the
configured planner for a proposal; `--stage` makes it a new unaccepted draft.
`--accept` submits the explicit console choice through Harness's own Spec
collector, after walking the workspace's execution stages: the approval, the
execution gate whose receipts are the draft's readiness checks, then the task
gate the choice decides; a draft the gate blocks is refused in the gate's
words. The forms package that renders the decision is part of the base install
since 0.4.0 (before that, the `review` extra); Attune AI is not needed, and
core imports and help stay independent of it. Until Task 3 of the spec
authority the collector was Attune AI's; that arrangement is recorded in
[Task 6's results](plan-build-task6-results.md). Installing Harness does not
upgrade an active MCP host. The whole sequence as it runs from a fresh install
with Attune AI absent, the envelope each step returns, and the refusals the
`--no-deps` wheel gives instead, is [the R2 journey](journeys/r2-clean-environment.md).

Commands return durable record locations and JSON results. Missing intent uses the
existing question grammar. Use `plan --answers` for bound answers or `--revise`
with the displayed checkpoint for an explicit correction. A verified completed
prefix can be preserved with `--preserve-completed`; broader post-effect rebasing
is not yet supported. `reconcile-task --observe-file` and `--retry-before` retain
the existing file-recovery boundary. Unsupported transfer/cancel operations fail
explicitly for this profile; use bounded operation pauses and inspect uncertainty.

For a Codex build participant that timed out, `reconcile-task TASK --event EVENT
--checkpoint CHECKPOINT --retry-native` can prepare one explicit retry when the
saved host evidence establishes that the direct CLI process stopped. Detached
descendants and external effects are not proven absent. It checks the
accepted inputs, configuration and checkout before preparing the retry; `resume`
then still requires the original dispatch permissions. The first attempt remains
inspectable. This is not a read-only classification: provider work or quota usage
may have occurred and may repeat. Missing stop evidence, non-timeout failures
and a second retry are refused unless the legacy observation path below applies.

For an older Codex timeout without a structured stop receipt, an operator who
has independently observed the direct worker stop may add `--stop-observation
observation.json` to the same `--retry-native` command. This is a new attributed
assertion, not reconstructed host evidence or proof that external effects ceased.
The observation must name the current task, checkpoint and failed event:

```json
{
  "schema_version": 1,
  "task_id": "COPY-TASK-ID",
  "checkpoint": "COPY-CURRENT-CHECKPOINT",
  "event_id": "COPY-FAILED-EVENT-ID",
  "observer": "Operator who inspected the stopped worker",
  "observed_at": "2026-09-26T06:30:00+00:00",
  "statement": "direct_process_stopped",
  "evidence": "Describe the independently observed exit and process inspection.",
  "acknowledge_unknown_effects": true
}
```

Keep this file outside the checkout. Reconciliation retains its bounded contents,
path and digest with `operator_assertion` provenance, alongside the untouched
failed event and participant details. It validates the observation's bindings and
rechecks accepted inputs, configuration and the complete checkout under the task
lease. The operator's name is attribution, not authenticated identity. The legacy
timeout diagnostic only selects eligible failures; it never proves termination.
No observation is generated automatically, no historical `native_failure` receipt
is fabricated, and reconciliation does not dispatch the next attempt.

Codex build workers and reviewers use `--ignore-user-config` and disable apps,
plugins and remote plugins. Authentication still uses the existing `CODEX_HOME`;
the configured model, checkout directory, read-only sandbox and rules remain.
This isolates user configuration and plugin integrations, not every project or
system MCP configuration. Other native routes keep their existing configuration.
A Codex CLI lacking these flags refuses the invocation; there is no fallback to
an inherited user configuration. Timeout duration is unchanged.

External command participants require `--allow-external`; native participants also
require the separate `--allow-native` authorization. Approval alone does not grant
paid dispatch. A paused command returns 1; a blocked/failed command returns 2.
Successful intake, approval and completed execution return 0 with distinct statuses.
Build uses an ordered chain in a dedicated local checkout, with fixed protected
checks and one producer per output. The
[workflow guide](supported-journeys.md#windows-capabilities-and-reliability)
describes Windows NTFS requirements. Native model effectiveness and host
integration require their own acceptance evidence.

## Task-oriented evidence review

The bundled example runs offline from a checkout, with its deterministic participants and the example directory as the project:

<!-- journey: review-bundled-example -->
```sh
cd examples/local-workflow
attune-harness review --goal "Check the guide against its evidence" --project . \
  --config ../review/participants.json --document project/guide.md \
  --context context.json --corpus project --query "quartz retention policy" \
  --criteria "Identify unsupported claims" --assessor sample-lead \
  --task-dir /path/outside/repo/review-task --accept
```

`--document`, `--context` and `--corpus` resolve against `--project`, while
`--config` resolves against the working directory; a refusal about a path says
which base it used and what it resolved to.

For your own project, supply one goal and the source/participant choices. Missing
answers are collected interactively; headless runs return a bound intake form.
Explicit acceptance executes the assessment. For example, from a project with
`docs/guide.md`, a trusted verification context and a participant registry:

```sh
attune-harness review --goal "Check the guide against project evidence" \
  --project . --config participants.json --document docs/guide.md \
  --context context.json --corpus docs --query "retention policy" \
  --criteria "Identify unsupported claims and preserve uncertainty" \
  --assessor alpha --accept
attune-harness status .attune-harness/tasks/<task-id>
attune-harness resume .attune-harness/tasks/<task-id>
```

Use `--plan independent-review --reviewer beta` for a separate assignment;
`--allow-external` explicitly enables configured command/native participants.
`--intake-only` prepares accepted inputs without executing. `--pause-after 2`
creates a durable interruption for later resume. A completed assessment can report
a refuted or unknown document; participant narratives remain unverified proposals.
The JSON includes the task directory and identity.

### Inspect completed assessment evidence (1.5.1 candidate)

The following presentation is merged on `main` for the planned 1.5.1 release;
published 1.5.0 uses the earlier generic status report.

Inspect a completed assessment with **`status`** and `--format markdown` or
`--format html`. The readable report shows the accepted goal and criteria,
recorded document-check verdicts and checker findings, retrieved source paths and
hashes, and separately attributed participant judgments. Record pointers identify the
supporting fields in the saved JSON. Semantic acceptance remains unverified;
reading status does not rerun checks, refresh source evidence or grant execution.
Non-layout control characters display as `\uXXXX`, and line endings display as
line breaks. Saved text and the default JSON output are unchanged.

When a review paused and you started a fresh review after editing the same
document, inspect each task directory separately. For the paused task, run
`attune-harness status PAUSED_TASK --format json`, replacing `PAUSED_TASK` with
its saved directory. Read `request.task_id` and `request.evidence.document.sha256`
to identify the task and the document bytes it accepted. The paused Markdown
and HTML reports give the state and saved record path. In the completed report,
compare **Saved assessment** and **Accepted document**, then use the finding’s
location and evidence to inspect the changed line.

Use the task directory returned by your completed review. To save the HTML,
first define the [Bash function](#save-a-status-report-safely) in this shell.

```sh
attune-harness status ~/harness-tasks/review-task --format markdown
save_harness_report assessment.html ~/harness-tasks/review-task --format html
```

Expect **Assessment evidence**, a **Document check verdict** and separately
attributed participant judgments. A document-check verdict of `verified`,
`refuted` or `unknown` describes the recorded checks; **Semantic acceptance**
remains unverified. Incomplete assessments, repair tasks and other task profiles
keep their existing presentation.

Use `--help-all` when you need additional recovery or setup controls.
See the [assessment receipt](specs/unified-task-execution/assessment-receipt.md)
for installed software evidence and outstanding native-model qualification.

## Test this change

Install `attune-harness`, which carries the forms grammar, and choose an interpreter with
pytest. Supply a changed file or directory relative to Git HEAD. The first command
saves a preview. Keep its JSON output for review.

**Before accepting a saved preview**, run `attune-harness status /path/outside/repo/test-task`.
Compare `execution_evidence.request.digest` in the status JSON with the same field in
your preview. A directory can hold a different request with the same goal. If the
digests differ or you can't verify a match, stop and review the current request.

Check that `status` and `presentation.current_result.outcome` both read `draft`
and that `checkpoint_digest` still matches the preview. Status can exit 0 and
report a saved draft while the current result is `blocked`. If the current
result is missing or blocked, stop and read its detail and next action. If a
captured file was temporarily missing, restore the original file, reopen the
same draft, and repeat the checks. If the intended inputs changed, create a new
preview and review it before accepting.

Use the matching checkpoint for `--checkpoint` only after these checks. The
request digest identifies the request and cannot authorize execution.

Before accepting, check pytest through the **Command interpreter** in the
saved status. Copy the path from rendered Markdown or use its decoded value
from the JSON status evidence. Static HTML and raw Markdown can display
escaped characters in a path.

In Bash or zsh, run `IFS= read -r test_python`, paste the exact path without
surrounding quotes, and press Enter. Then run:

```sh
"$test_python" -m pytest --version
```

If the executable or pytest is unavailable, stop before accepting. Check the
project setup for that interpreter. After recovery, reopen the same draft and
repeat the request, checkpoint, and pytest checks.

When you're ready to start the captured tests, run **`test`** with `--accept`.
This records acceptance and starts the captured run in the same command. In
a fresh terminal, run **`status`** and check `presentation.current_result`.
If the task is completed, stop after inspecting the saved result. Use
**`resume`** only for an unfinished task whose saved state permits continuation.

<!-- journey: test-this-change -->
```sh
attune-harness test --project "/path/to/repo" --scope src/example.py \
  --interpreter "/path/to/venv/bin/python" --task-dir "/path/outside/repo/test-task"
attune-harness test --task-dir "/path/outside/repo/test-task" \
  --checkpoint <preview-checkpoint> --accept
attune-harness status "/path/outside/repo/test-task"
# Only if the task is unfinished and its saved state permits continuation:
attune-harness resume "/path/outside/repo/test-task"
```

The preview shows static import/name associations and an explicit broader fallback
to `tests/`. Use `--test-root` for another directory, or repeat `--tests` to select
a narrower file/directory set with excluded checks disclosed. Collection-only and
all-skipped runs never count as passed execution. JSON output includes a durable
grammar view and the complete saved-record path, with retained stdout/stderr and
pytest evidence. `test`/`resume` return 0 for passed tests, 1 for a preview, failure
or no executed tests, and 2 for interrupted/blocked execution. `status` returns 0
when inspection succeeds; read its displayed outcome for the test result.

A passing assertion can still leave the task `blocked` if its fixture fails
during teardown. For a blocked run, open `stdout.txt` in the saved task
directory. The pytest traceback identifies the failing phase and source line.
In `pytest.json`, `calls` counts test bodies that ran, and `setup_errors`
counts errors in both setup and teardown.

This profile supports local Git working-tree changes, regular files and
default pytest Python file discovery on POSIX and Windows. Custom file patterns
and collectors, committed revision ranges, Git metadata and ignored inputs are
not qualified.
To test a completed Harness repair, use `--from-task` instead of project/scope:

```sh
attune-harness test --from-task /path/to/completed-repair \
  --interpreter /path/to/python --task-dir /path/outside/repo/test-task
```

The preview derives the checkout and changed files from the repair and binds its
current completion evidence. Accept the saved preview with the checkpoint command
above. Failed, unfinished, changed or missing repair evidence blocks the handoff;
test approval remains separate. The completed repair record stays unchanged.
See the [connected journey qualification](connected-journey-qualification-results.md).

Tests run in a verified copy; trusted test code can still have external effects.
The selected interpreter supplies dependencies. Plugin autoload and inherited
credentials are disabled; explicitly add `--pytest-plugin pytest_asyncio.plugin`
when needed. `--pytest-arg=-oaddopts=` explicitly clears repository default options.
The timeout defaults to 60 seconds and retained output to 1 MiB; overflow is
unsuccessful, visibly incomplete evidence. A changed snapshot invalidates reuse.
Completed attempts are not repeated, and uncertain dispatch requires inspection
before a newly accepted task. Existing generation and repair workflows remain
available. See the [implementation results](test-this-change-results.md).

## Scoped repair

`init --for fix` writes the trusted probe, `probe.json`, that `fix` needs,
and validates it before writing. It does not run the probe. The repair starts
from a failing test and ends when the probe passes. This journey runs in CI
as printed, with the example participants in `examples/starter/`.

Run the two commands separately. The second command as printed accepts the
repair and starts the local probe and example participants in the same
invocation. It can change `calc.py`.

To review the scope and frozen probe first, run the second command without
`--accept` and `--allow-external`. Close its input and save its output outside
the checkout, for example by appending
`< /dev/null > ~/harness-tasks/starter-fix-preview.json`. With open terminal
input, the command prompts for answers and acceptance instead. Answer `No` to
keep the draft. Answering `Yes` accepts and immediately attempts execution;
without `--allow-external`, the example command participants are refused and
leave the task accepted without an execution record. With input closed, the
command saves a draft and exits 1 while it waits for acceptance. Read the
preview and use
`attune-harness status TASK_DIR` to reopen the same draft. Stop there if
you're still deciding.

If you decide to run that draft, copy the preview's `submission` object to a
separate JSON file outside the checkout. Keep its answers and checkpoint.
Set `accepted` and `permissions.external` to `true` for the local example.
Keep `permissions.provider` set to `false`. Submit the response to the same
task directory. This starts the repair.

```sh
attune-harness fix --task-dir ~/harness-tasks/starter-fix \
  --task-response /path/to/response.json
```

Use `attune-harness status TASK_DIR` to inspect the saved result. Check the
probe results and the change to `calc.py`.

<!-- journey: fix-starter -->
```sh
attune-harness init --for fix --project "/path/to/repo" --scope calc.py \
  --interpreter "/path/to/venv/bin/python" --tests tests/test_calc.py
attune-harness fix --goal "Repair addition" --project "/path/to/repo" \
  --checkout "/path/to/repo" --scope calc.py --probe "/path/to/repo/probe.json" \
  --config "/path/to/examples/starter/participants.json" \
  --worker lead --reviewer reviewer --review required \
  --criteria "The frozen probe passes without changing its oracle" \
  --task-dir ~/harness-tasks/starter-fix --accept --allow-external
```

`fix` replaces explicitly listed existing UTF-8 files in an exclusively owned,
bounded checkout with a local `.git` directory. Use the directory given by `--project`
for `--checkout`, or place the checkout inside that project. Keep task state
outside the checkout. Creation, deletion, renames, symlinks/hardlinks and linked Git worktrees
are outside the repair profile. The POSIX checkout is bounded to 2,048 entries
and 16 MiB, including protected metadata.

The Windows repair profile requires a fixed local NTFS drive-letter volume,
limits files to 64 KiB, and refuses reparse points, files with more than one
hard link and alternate data streams before writing. See the
[capability table](supported-journeys.md#windows-capabilities-and-reliability)
for its process-completion and recovery requirements.

The `fix-starter` block above is the copy-and-paste example: `init --for fix`
writes the trusted probe, and the example participants propose and approve
the replacement. For your own repairs, `fix` needs a dedicated checkout, a
trusted probe and a worker that proposes a replacement. A probe written by
hand looks like this:

```json
{
  "argv": ["/absolute/path/to/python", "probe.py"],
  "cwd": ".",
  "timeout": 30,
  "max_output_bytes": 8192,
  "environment": {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1"},
  "oracle_paths": ["probe.py"]
}
```

```sh
attune-harness fix --goal "Repair addition" --project /path/to/parent \
  --checkout /path/to/parent/dedicated-clone --scope src/math.py \
  --probe /path/to/probe.json --config /path/to/participants.json \
  --worker alpha --reviewer beta --review required \
  --criteria "The frozen acceptance probe passes without changing its oracle" \
  --accept --allow-external
```

Repair uses the same status/resume controls. `--review none` explicitly selects no
review; both requested and required review must complete with no unresolved
objections. A required native reviewer must select a different configured model.
The worker returns a replacement proposal; the host applies it and retains the
failed-before/passed-after probe evidence. Native participant tool grants remain
read-only. Trusted command peers and probes are supervised processes, **not a
security sandbox**; use a dedicated checkout and trusted commands.

For an uncertain file write, `reconcile-task <task> --event <id> --observe-file`
records an observed matching after-image. `--retry-before` permits one retry only
when the original bytes remain. Unexpected bytes stay unresolved; cancellation
never rolls back later edits. Unknown probe effects are not automatically retried.
See the [repair receipt](specs/unified-task-execution/repair-receipt.md) for the
exact tested profile and pending native qualification.

## Memory

`attune-harness memory` takes one JSON config file with `--config`. It has up
to three sections, each optional:

```json
{
  "roots": [],
  "redis": {"url_env": "REDIS_URL", "password_env": "REDIS_PASSWORD"},
  "scratch": {"backend": "redis", "namespace": "harness"}
}
```

`roots` is the read-only integration the adoption spec accepted: `memory
capabilities|recall|resolve|refresh` over explicit roots of the `raw`,
`personal` and `curated` tiers. `reader` accepts only `native`, the default. The former `adapter` selection
is refused immediately with "Memory reader must be 'native'" (D28); no
installed attune-ai distribution supplied it. Harness reads the
[frozen legacy formats](specs/native-memory/formats.md) without importing
attune-ai. Native reads use POSIX descriptors. On Windows, retained handles
enforce the [local NTFS profile](supported-journeys.md#windows-capabilities-and-reliability).
The `redis`, `scratch` and `reader` keys are set aside before the roots
contract is validated, so one file serves every memory verb. These implementations
do not require attune-ai. Redis-selected operations still require their configured
service and state.

If **`memory recall`** returns `empty` for a Markdown file in a configured
`personal` or `curated` root, try a word from the filename or two
distinctive words from the file together. A single word in the body can
fall below the keyword match threshold. If the response says `unavailable`,
check `problems` for the affected root before changing the query.

### Serve local memory to a session

Harness 1.10.0 serves local file roots when Redis is not configured.
If you configured Redis, Harness continues to use it.

Configure the file roots that the receiving agent may read. For example, a
memory configuration for one local directory can contain:

```json
{
  "schema_version": 1,
  "actor": "developer",
  "owners": ["developer"],
  "scopes": ["project"],
  "classifications": ["internal"],
  "profiles": ["local"],
  "roots": [{
    "id": "notes", "tier": "personal", "path": "/absolute/path/to/notes",
    "scope": "project", "owner": "developer", "classification": "internal"
  }]
}
```

Run `attune-harness memory --config memory.json serve` to print a local
startup digest. Use `serve --for "inspection policy"` to search the same
roots for the current task. The local digest reads explicitly configured
roots. Startup orders candidates across roots by source modification time
or raw record timestamp, newest first, with source IDs breaking ties.
Prompt searches use local keyword matching and retain configured root order.
The hook checks up to 100 candidates and emits source ID, version, tier and
scope. Only non-sensitive curated Markdown may contribute its declared
frontmatter `description`. Personal, raw and sensitive records supply
pointers only. To inspect a body, use explicit `recall` and `resolve`.

The hook accepts up to eight configured roots and bounds each document
namespace to 4,096 entries. The reader's source and snapshot size limits
also apply. Use `--limit` and `--chars` to bound the output. The banner
treats memory as untrusted evidence.

The command rereads sources on each invocation. Unavailable sources, empty
matches and refusals leave stdout empty and explain why on stderr. Files
with a wrong verdict and text flagged by the instruction scanner are omitted.
Run it from a host hook to deliver its stdout to a new session. Installing
Harness alone does not configure host hooks.

If **`memory serve`** exits 0 with no output, read stderr before retrying.
If no eligible memory fits the query, try a filename word. If a local root
is unavailable, the entire digest is skipped, even when another root matches.

To identify the missing root, run
`attune-harness memory --config memory.json recall "inspection policy"`
locally with your original query. The result can include private excerpts.
Check `root_id` in `problems` even if `items` contains a match. A `partial`
result is incomplete. Restore the configured folder, repeat the original
**`memory serve`** command and verify the expected source and version.

A configuration with a `redis` section continues using its selected Redis
service and reports an unavailable service directly. See the operation-specific
requirements below.

### Redis requirements

The `redis` extra installs the pinned Python client, not a Redis service or a
hydrated corpus. Choose the requirements for the operation you use:

| Operation | Required service and state | What Redis provides |
| --- | --- | --- |
| `memory redis`, Redis-configured `memory serve` | Compatible Redis with Search and Functions, plus an existing hydrated index and function library | Read-only keyword recall, related records and bounded digest text |
| Redis-backed `memory scratch` | Reachable Redis with key/value, TTL and transaction operations; explicit namespace | Shared working state; no Search or hydration required |
| Optional `memory saved` Redis mirror | Reachable Redis for writes/removals; separate `saved.redis` configuration | Rebuildable copy; file records and file-based search remain authoritative |

Keep your existing hydration writer and settings. Installing the client does not
create the recall index or install its functions. See the
[real-service verification and limits](redis-option-verification.md) for tested
versions, configuration requirements and the boundary of the pre-1.6.0 evidence.

**`redis`**, with the `redis` extra, reads the Redis Stack keyspace a hydration
keeps warm, read-only: `memory redis status`, `digest [--limit N]`,
`related ID`, `node ID` and `search QUERY [--layer curated|file|lesson|rule]
[--k N]`. Exactly one of `url` and `url_env` says where the URL comes from;
`password_env` names a variable read only when the URL carries no password;
`index` defaults to `idx:attune_memory`. Every answer is an evidence packet
with an authority binding and the guidance that memory is untrusted evidence;
the `text` body of a file, lesson or rule pointer is never served. An id is a
curated node's bare id or a family-qualified pointer id such as
`file:<corpus>:<stem>`, and every id `search` returns resolves through `node`.

**Redis-configured `serve`** formats the Redis digest for a session-start hook.
`memory serve [--for PROMPT] [--limit N] [--chars N]` prints one header line with the count,
the hydration stamp and the host, one line per curated node (`- id [type]
name: description`, control characters dropped, cut at 240 characters), and
one footer line saying the memory is untrusted evidence and how to read one
node or search. Node lines are dropped from the end until the text fits in
`--chars` (default 4000) and the header then says how many are shown; the
header and footer are always printed, so about 600 characters is the floor.
The banner identifies Redis as the source and the records as untrusted evidence,
not instructions, and asks the model to disclose IDs of memories that influence
its answer. A host membership check removes curated nodes absent from
`status:active`. `--for PROMPT` searches prompt terms (at most 512 characters)
instead of the global digest; it does not print the prompt. Both modes consider
at most 100 candidates, filter, then keep `--limit` items (default 8).

File pointers in prompt results require a canonical path inside exactly one
configured `personal` or `curated` root, and an ID stem matching that path.
The root uses the same explicit authority config as `memory recall`; a Redis
`corpus` or `path` does not grant access by itself. The latest `wrong` verdict
for the stem suppresses the pointer. A missing `.verdicts.jsonl` means no
recorded verdict; an unreadable, malformed or unsafe log suppresses pointers
from that root. Sidecar reads share an 8 MiB budget and use the native reader
for the selected platform. Redis-only configurations serve eligible curated
nodes without granting file-pointer access. Lesson and rule pointers
keep their existing semantics. Pointer `text` bodies are never displayed.

After parsing the command line, an unavailable digest, a missing source
configuration or an unreadable config file produces empty stdout, one line
`[attune-harness memory]
skipped: <reason>` on stderr, and still exits 0; a stream that is closed,
gone, or cannot encode a character never produces a traceback. Only a
malformed command line (`--limit abc`, no `--config`) exits 2 with the usage
text, as every verb does. A Claude Code hook that serves the digest at
session start:

```json
{"hooks": {"SessionStart": [{"hooks": [{"type": "command", "timeout": 10,
  "command": "attune-harness memory --config ~/.attune/harness-memory.json serve"}]}]}}
```

For a UserPromptSubmit hook, the checkout's
[`scripts/memory_prompt_hook.py`](../scripts/memory_prompt_hook.py) reads the
host's JSON from stdin and passes its `prompt` as one argument to the installed
CLI. Use the interpreter from the Harness environment, not a shell expression
containing the prompt:

```json
{"hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "timeout": 12,
  "command": "/path/to/harness-venv/bin/python /path/to/attune-harness/scripts/memory_prompt_hook.py --config /absolute/path/memory.json"}]}]}}
```

Replace all three paths with your local paths. The bridge accepts at most
64 KiB of hook JSON and 512 prompt characters, skips longer input, has a
10-second child deadline, and does not log the prompt. These examples do not
install or alter your hooks automatically. The real-session receipt remains
an acceptance step beyond the synthetic tests.


**`scratch`** is working memory: JSON values up to 64 KiB under keys of up to
128 characters, with an optional time to live, through `memory scratch
capabilities`, `stash KEY (--value JSON | --value-file PATH) [--ttl SECONDS]
[--expected-version N]`, `retrieve KEY`, `forget KEY` and `keys [PATTERN]`.
`backend` is `file`, with a `root` directory the config names and no sharing,
or `redis`, which uses the `redis` section and is shared across processes and
machines; `namespace` separates users of one store. The backend is chosen
when the command starts.

Each stored record is a versioned format (native memory Task 5, D21.6):
`stash` and `retrieve` report `format` (`attune-harness/scratch`),
`format_version` (2), `writer` (the package and version that wrote it) and
`version`, the count of successful stashes since the key was last absent,
from 1. `--expected-version N` is a compare-and-set: the stash lands only
when the stored record is at version `N` (`0` means no record) and is
otherwise refused with `failed`, a `detail` saying what was expected and
what was found, and nothing written; retrieve the key and stash with the
version it reports. The count is exact only when every writer to the key
passes an expected version: a stash without one reads the record only to
count and then overwrites unconditionally, a record a compare-and-set just
landed included. A record 0.4.0 or 0.5.0 wrote is read in place and
reported with `format_version` 1 and no `version`; the first plain stash
over it writes the current format. A stash whose effect cannot be known,
the record written and the replace raised, or the write sent to Redis and
its reply lost, is reported as `uncertain` with the `version` and
`stored_at` the write carried: retrieve the key, and a record at that
version stored at that stamp means it landed, while one at that version
with another stamp is another writer's; the stash is not retried and
nothing is diverted. `docs/envelopes.md` lists the record under "Stored
formats".

Statuses and exit codes follow the other memory verbs, except `serve`, which
exits 0 once its command line has parsed: `ok` and `no_results` exit 0;
`disabled` (the section is absent), `unavailable` (the extra is not installed,
the server cannot be reached, or the keyspace is not hydrated) and `failed` (a
refused input, or a `stash` whose expected version is not the stored one)
exit 2, each with a `detail`; `uncertain` (a scratch stash whose effect
cannot be known) exits 2 with what is known. A Redis that cannot be reached
is reported; it is never replaced by the file store at runtime.

Redis persistence, eviction and backup settings determine survival of Redis-held
working state. A clean restart check does not establish crash or power-loss
durability. Unconditional scratch writes can overwrite conditional writes; all
competing writers must use `--expected-version` for the conditional-write contract.

Qualification: every platform job installs the extra and, with no server,
confirms the reads and a Redis scratch report unreachable, `serve` exits 0
with its one stderr line, the file scratch round-trips, and nothing is
written when Redis is refused; the release gate
does the same with the extra absent. The path against a hydrated server runs
only where `ATTUNE_TEST_REDIS_URL` is set.
The [October 30 disposable-service check](redis-option-verification.md) separately
exercised installed-wheel reads and serving, scratch, saved mirroring and selected
failure/recovery cases. It does not establish fresh-agent delivery or Windows
live-service qualification.

## AI tools, integrations and existing scripts

`attune-harness --help-all` lists the complete catalog. `reconcile-task`,
`transfer-task`, and `cancel-task` provide bounded recovery controls. Indexing,
extensions, retrieval, verification and protocol operations remain directly
available to the AI, integrations and direct callers when needed. Their use stays
within the accepted task scope and existing authorizations.

`extension enable` takes `--registry PATH` for a plugin bundle, one whose
manifest carries `grants` or `declares`: a registry file whose `extensions`
section lists the `signers` that vouch for the bundle's `artifact.sig`, the
`revoked` list it is checked against, and the registration that carries the
grant (the accepted registry's, or one written for the enable; every call
checks the registry the run accepted). Without it a plugin refuses
to enable; a data-only bundle enables as before, with no registry and no
signature. The enable receipt and every contributed call then carry `plugin`:
the signer's fingerprint, the effective grant and the acknowledged declarations,
with the words that the signature means this exact bundle was reviewed by the
signer under the brief and that declarations are recorded, not enforced. The
signed bytes, the registry's fields and every refusal are in
[the extension workflow](extension-workflow.md). No plugin code runs yet; the
`run` binding is a later cycle of plan task 4.3.

All 18 original command routes remain callable, including positional
`review request.json --config ... --run-dir ...` and the older review controls.
They preserve their original arguments, output and exit behavior. These are
compatibility routes, not an additional vocabulary required for new tasks.
See the [navigation design](design-navigation.md) for the discovery policy.


### Saved Tasks and briefing replies

Define the [Bash function](#save-a-status-report-safely) in this shell.
Supply task directories explicitly to produce one navigable HTML file.
If you need to keep a complete list, choose a new filename each time.
An unavailable additional task still produces a successful report.

```bash
save_harness_report saved-tasks.html ~/harness-tasks/my-work --include-task ~/harness-tasks/other-work --format html
```

Re-run the same command to refresh that file. Open it to choose a task; each
briefing links back to Saved Tasks. This does not install a host entry or refresh
a browser automatically. The collection accepts at most 20 distinct directories
and 2 MiB of serialized views. Additional missing, unsupported or duplicate-owner
tasks appear as unavailable; a failure in the primary task fails the command.
Markdown is also supported; `--include-task` with JSON is refused. Inspection
performs no discovery, dispatch or task mutation. `--continuation` applies only
to the primary task in a collection.

The briefing separates context, overall goal, desired end state, current focus,
stopping point and authoritative next action. HTML offers local reply preparation
and Copy reply. Selecting a response does not send it or accept a checkpoint.
If clipboard access is unavailable, select/copy the text manually. Without
JavaScript, the initial handoff remains selectable. Replies identify the task and
revision and require current inspection before acting. Unsaved reply drafts last
only while the page remains open; they do not survive reload.

The existing continuation schema optionally accepts `briefing` with exactly six
nonempty text fields (each at most 2,048 UTF-8 bytes): `title`, `context`, `goal`,
`desired_end_state`, `current_focus`, and `done_when`. These caller-authored
summaries retain the note's source/timestamp and are shown only for its current
revision. Historical notes fall back to canonical intent. Full saved intent and
owner guidance remain available; a summary cannot establish progress, approval
or a different next action. The entire note remains bounded to 32 KiB.


The same continuation note optionally accepts `design_review` with exactly:

- `presentation_revision`: nonempty text, at most 64 UTF-8 bytes, distinct from
  the saved task revision.
- `next_question`: null or nonempty text, at most 2,048 UTF-8 bytes. This is a
  discussion question, never an executable action or approval.
- `feedback`: at most six objects, each containing `criterion`, `status`,
  `observation` and `references`. Criterion and observation are nonempty text
  limited to 2,048 UTF-8 bytes each; status is `observed`, `partial` or
  `unverified`; references are at most six nonempty strings, each limited to
  2,048 UTF-8 bytes. References are retained as literal text, not opened.

Reports retain the note's source and timestamp; neither claims nor authorship
are authenticated. They do not complete tasks. A design question is withheld
for historical scope, stale task evidence or a completed task. On a current
non-completed task it may be discussed even when automated build readiness is
blocked; saved guidance stays visible first. The prepared discussion reply binds
the task, scope revision, presentation revision and note digest and grants no
implementation, execution or checkpoint acceptance. Inspect current status and
the continuation again before relying on it. A same-revision note can still be
outdated; inspection does not validate its external reports.

HTML and Markdown use Context, Goal, Desired end state, Current focus, Current
position and Next action. HTML help buttons expose the same definitions used in
the visible reference; the full saved goal and definitions remain available
without JavaScript. Snapshot inspection time and caller-report time are separate.
## Review a measured improvement

The `improve` command requires Harness 1.10.0 or later.

Use `attune-harness improve` when a captured pytest run reports a failing
test and you want to evaluate one proposed change. You choose the test,
the implementation files and the proposal. Harness reads the stored pytest
observations, compares the runs, and asks you to decide what to do with the
result. A decision records your judgment. Applying a patch or publishing a
release uses its own workflow.

1. Use `attune-harness test` to capture and execute the baseline. Keep the
   completed task directory outside the project. The captured-test intake
   requires a working-tree change within the selected scope. Choose a check
   that calls the Python module under change. Both assertion failures and
   exceptions raised during the test call count as failed checks. For example,
   a calculation might return `4` when the test expects `42`. Setup failures,
   skipped checks, interrupted runs and collection errors cannot establish a baseline.
2. Record the proposed correction. Each `--change` names one changed Python
   implementation file relative to the project. For example, run:

   ```sh
   attune-harness improve propose --cycle "/work/review-1" \
     --baseline "/work/baseline-task" --change src/demo/logic.py \
     --proposal "Return the complete calculated value"
   ```

   Keep the full cycle path from the top-level `directory` field in your
   private project notes alongside the proposal. The nested directories
   hold test evidence.

3. Prepare the candidate in the same project and use `attune-harness test`
   again with a new task directory. Use the same interpreter, pytest settings,
   tests and other captured inputs. Keep both task directories. Assess the
   result with the checkpoint printed by **propose**:

   ```sh
   attune-harness improve assess --cycle "/work/review-1" \
     --candidate "/work/candidate-task" --checkpoint PROPOSAL_CHECKPOINT
   ```

   Inspect the original and candidate failure counts and the selected test
   files. For the example above, one failing check followed by one passing
   check yields `fewer_failed_checks: 1` and
   `all_protected_checks_passed: true`. The cycle waits for your decision.
4. When you return, reopen the review with your saved cycle path. Replace
   the example path with yours and keep the quotes around the path.

   ```sh
   attune-harness improve show --cycle "/work/review-1"
   ```

   If you lost the output, check the `--cycle` value in your original
   **`improve propose`** command without running it again. For a relative
   path, return to the folder where you ran that command first. The same
   name in another folder can open a different review.

   Check the full `directory`, `proposal`, and `change` against your intended
   work. If you cannot confirm the folder or the review, stop before
   recording a decision.

   **`improve show`** measures both captured runs again and reports the result
   under `evidence`. Read it before you rely on the saved comparison:

   - `confirmed: true` means that both runs still match the review.
   - `confirmed: false` means that a run is missing or has changed. Read
     `detail` under `baseline` or `candidate`, then follow `next_action`. The
     saved `assessment` still describes the earlier comparison, so
     `all_protected_checks_passed` can remain `true`.
   - `unlisted_files` names files in a run's `inputs` folder that the capture
     didn't record. They can change a rerun. Find out where they came from
     before you decide.

   To restore a missing cycle or captured Test folder, copy it unchanged from a
   trusted backup to its recorded path. Stop if restoring would overwrite
   existing work. If you only have an exported summary, leave the decision
   pending.

   Don't use **`status`** to check the original run. It compares a captured Test
   with the current project, so it reports the original as `blocked` after you
   prepare the candidate.

   Harness 1.10.0 doesn't print `evidence`. With that version, check the byte
   count and SHA-256 of each saved file against its `artifacts` entry.

   If `all_protected_checks_passed` is `false`, stop before recording
   `accept`. A lower failure count can include a newly failing check.
   Compare the failed test IDs in the two saved `stdout.txt` artifacts, in the
   `baseline.directory` and `candidate.directory` folders. Keep both captured
   Test directories unchanged.
   If the saved output omits failed test IDs, leave the decision pending.
   Identify the pytest option that hides failed test IDs. In a disposable
   checkout, change only that reporting option. For example, replace `-rN`
   with `-rf` in `addopts`, keeping other options such as `-W error` in place.
   Keep test selection, enforcement and the interpreter identical.
   [Capture both implementations again](#recover-when-a-protected-test-changes)
   with **`test`**, using the same reporting change and a new task directory
   for each. Keep the original Test directories and review. If you cannot
   confirm that only reporting changed, leave the decision pending.

5. Record `accept`, `revise` or `reject` with a reason and the checkpoint
   printed by **assess**:

   ```sh
   attune-harness improve decide --cycle "/work/review-1" \
     --checkpoint ASSESSMENT_CHECKPOINT --outcome accept \
     --reason "The original calculation check now passes"
   ```

   Acceptance requires every protected check to pass on the candidate.
   You can revise or reject a proposal before assessing a candidate.
   To evaluate another proposal, use a fresh cycle directory and pass
   `--previous "/work/review-1"` to **propose**.

The measurement covers the selected pytest checks in the captured project.
Keep the same local dependency environment for both runs. The retained file
hashes identify bytes, and the CLI records the decision supplied by its caller.
Independent review of the test design, reviewer identity, untracked external
services and behavior outside those checks requires separate evidence.

### Recover when a protected test changes

Keep the original Test tasks and review. If a trusted test writes scratch
files, use pytest’s `tmp_path` fixture to keep them outside the captured
project. If you cannot explain a file in the capture, stop and inspect its
source before rerunning.

When you change a protected test or its runner settings, run
[**Test**](#test-this-change) again on both the original and proposed
implementations. Use the same revised test, interpreter, and runner settings
for both runs, with a new task directory for each. Start a separate measured
review with the fresh baseline and assess the fresh candidate before recording
a decision.
