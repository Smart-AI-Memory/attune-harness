# Attune Harness

**Give your AI coding assistants a plan, a memory, and a way to show their work.**

Use Attune Harness with Codex, Claude Code or the command line to agree on
what should change, check the results and pick up where you left off.
You decide what to approve and when to start work.

[Try the local demo](#installation) · [Connect your assistant](#connect-your-assistant) · [Follow the reporting course](https://smartaimemory.com/harness/learn/)

<a id="plan-build-review-fix-and-test"></a>

## What you can do

| Your goal | How Harness helps |
| --- | --- |
| [**Plan a change**](https://smartaimemory.com/harness/help/goals/#feature-request) | Review the affected files, tasks and checks before anyone edits code. |
| [**Build from a plan**](https://smartaimemory.com/harness/help/goals/#reviewable-steps) | Give configured agents the tasks you accepted and check their work against the plan. |
| [**Review a document**](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/cli-guide.md#task-oriented-evidence-review) | Compare claims with your criteria and supporting sources. |
| [**Repair a bug**](https://smartaimemory.com/harness/help/goals/#fix-problem) | Limit the files a repair can change and check the result against a test you chose beforehand. |
| [**Test a code change**](https://smartaimemory.com/harness/help/goals/#check-change) | Preview the selected tests, then inspect their output and results. |
| [**Measure an improvement**](#what-changes-in-1100) | Compare captured pytest runs before and after a proposed change while keeping the checks the same. |
| [**Reuse project knowledge**](#keep-your-existing-memory-setup-working) | Save decisions and retrieve relevant context from authorized local files without running Redis. |
| [**Continue saved work**](https://smartaimemory.com/harness/help/goals/#resume-work) | Inspect earlier decisions, results and unresolved work before choosing the next step. |

## How you stay in control

For example, ask your assistant:

> The monthly report counts refunded orders twice. Show me the affected
> files and a test that reproduces the error. Wait for my approval before
> changing anything.

Review the scope and the proposed check. **Accepting the plan does not start
the build.** When you authorize execution, Harness records a **receipt** with
the output, check results and any errors. If you return tomorrow, you can
inspect that receipt instead of reconstructing the work from chat history.

The [local demo](#check-a-local-result) verifies a calculation without an
API key or model calls. Paid workflows require separate authorization.

## Help Center

- [Install Harness 1.10.0](#install-1100) and check a local result.
- [Get started in the Help Center](https://smartaimemory.com/harness/help/get-started/)
  to install Harness, check a local result, and connect your assistant.
- [Set up the reporting course](https://smartaimemory.com/harness/learn/)
  to plan, build, and check an offline report.
- [Choose a goal](https://smartaimemory.com/harness/help/goals/) to find a
  guide for the work you want to do.

Check the version on historical guides before following their commands.

## Installation

Use the installation commands below once [PyPI lists Harness 1.10.0](https://pypi.org/project/attune-harness/1.10.0/).
The [1.9.0 installation guide](https://github.com/Smart-AI-Memory/attune-harness/blob/86fb16f64940d6805430daf77eb8f377ab78398f/docs/installation.md) covers the preceding release.

<a id="install-170"></a>
<a id="install-180-after-publication"></a>

<a id="install-180"></a>
<a id="install-181"></a>

### Install 1.10.0

[Harness 1.10.0](https://pypi.org/project/attune-harness/1.10.0/) requires Python
3.12 or later. Install [uv](https://docs.astral.sh/uv/getting-started/installation/)
if needed. If you already use Harness, [check the update in a separate
environment](#upgrade-and-keep-a-rollback-path) before switching.
On Windows, select x64 CPython 3.12 using the
[installation guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/installation.md#install-1100-with-pipx-or-a-virtual-environment).
Native Windows ARM64 Python still needs separately built dependency wheels; see
[the 1.8.1 results and limits](https://github.com/Smart-AI-Memory/attune-harness/blob/b63b1b4d6990d115d376ae75b1f107e7fec16505/docs/windows-arm64-validation-1.8.1.md).

On macOS or Linux, install with:

```sh
uv tool install --python 3.12 'attune-harness==1.10.0'
```

The base install needs no extras. Add [optional integrations](#optional-integrations)
for Redis or Voyage. Keep Harness and Attune AI in separate Python environments
because they require different MCP SDK versions.

To use pipx or a virtual environment, follow the
[1.10.0 installation steps](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/installation.md#install-1100-with-pipx-or-a-virtual-environment).

### Develop from a source checkout

Use the CPython 3.12 patch in `.python-version`. From the repository root, run `uv venv --seed` to create a development environment and `uv run --no-sync python --version` to check the interpreter. Use a separate environment for the native plan adapter, which requires its original macOS arm64 CPython 3.12.2 runtime and pinned dependencies.

### Check a local result

On macOS or Linux, open a new terminal and check which command will run.

```sh
uv tool list --show-paths
command -v attune-harness
```

Find `attune-harness v1.10.0` in the list. If it's missing, check the install
output before continuing. Compare the path on the `- attune-harness` line
with the result of `command -v`. An older version can pass the same demo.

If the paths differ or `command -v` prints nothing, use the full path on the
`- attune-harness` line under `attune-harness v1.10.0`. Run this command:

```sh
IFS= read -r harness_executable
```

Paste the listed path without quotes and press Enter. Then run:

```sh
test -x "$harness_executable" && "$harness_executable"
```

If the registered executable is missing, check the install output. If uv still
lists the `attune-harness v1.10.0` installation, use the directory in parentheses
on that entry's first line. In the same terminal, run:

```sh
IFS= read -r harness_tool_directory
```

Paste that directory without quotes and press Enter. Then run:

```sh
harness_executable="$harness_tool_directory/bin/attune-harness"
test -x "$harness_executable" && "$harness_executable"
```

If the demo verifies the result, use that full executable path to inspect your
saved task. If the file is missing or the demo fails, stop and check the
installation before continuing.

If the paths match, use the short command instead.

```sh
attune-harness
```

The demonstration prints a JSON receipt with `"status": "verified"` after a local worker and an independent
check agree on the arithmetic result. It needs no API key and makes no
model calls.

If the paths differ, keep using the full executable path for later commands
until you correct your shell’s search path. If the command is missing, follow [uv's instructions for
adding the tool directory to your path](https://docs.astral.sh/uv/concepts/tools/#tool-executables).

<a id="use-harness-with-codex-claude-or-other-models"></a>

## Connect your assistant

After checking the CLI, connect the assistant you use for your project.
The assistant uses the separately installed Harness runtime to run workflows.

### Codex

In a Harness source checkout, Codex discovers the skill in `.agents/skills`.
For another project, [download the Codex setup files](https://github.com/Smart-AI-Memory/attune-harness/archive/b351b5c4018239f63f395e74ad66e90973c5875a.zip),
extract the ZIP, and open the extracted repository folder. Choose how to use Harness in Codex.

- [Install the plugin](https://github.com/Smart-AI-Memory/attune-harness/blob/b351b5c4018239f63f395e74ad66e90973c5875a/docs/codex-plugin.md)
  to find Harness in the Codex **Plugins** list. Run the guide’s packaging command from the extracted folder.
- [Install the standalone skill](https://github.com/Smart-AI-Memory/attune-harness/blob/b351b5c4018239f63f395e74ad66e90973c5875a/docs/cli-guide.md#codex-skill)
  by copying the entire `.agents/skills/attune-harness` folder, including its tutorial assets and references.

The ZIP contains a development snapshot of the Codex instructions and files.
Check your installed Harness CLI’s help for the workflow you want to use.

Once the skill is available, invoke `$attune-harness` and describe your goal.

### Claude Code

Add the marketplace and install the plugin:

```text
/plugin marketplace add Smart-AI-Memory/attune-harness
/plugin install attune-harness@attune-harness
```

The [Claude Code catalog](https://github.com/Smart-AI-Memory/attune-harness/blob/main/.claude-plugin/marketplace.json)
selects a published tag independently of the Python package. For an existing
installation, refresh the marketplace and update the plugin. Verify the selected version and source.
The Python runtime and host plugin are separate installations.

The plugin includes Harness workflows, cross-review, roundtable and smart-test
instructions. It calls the separately installed `attune-harness` runtime.

### Other integrations and direct commands

Use the [CLI guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/cli-guide.md)
for command-based integrations, MCP setup, arguments and exit codes. Run
`attune-harness COMMAND --help` for one command or `attune-harness --help-all`
for the broader tool list.

## What changes in 1.10.0

Compare two captured pytest runs with `attune-harness improve`. You can also
give an assistant a bounded local Markdown search task and serve local memory
from authorized file roots without Redis. The base package uses Attune RAG
1.2.2. Keep the original runtime to resume older work.

Read the [release notes](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/release-notes-1.10.0.md)
for upgrade limits. The [1.10.0 release record](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.10.0)
will identify the published distributions and source.

## What changes in 1.9.0

When an imported legacy plan contains task context that the worker would not
receive, Harness shows the unmapped text and blocks approval. Move the needed
requirements into the plan and reimport it before approving. The base package
also updates Attune Verify to 0.6.1.

Read the [1.9.0 release notes](https://github.com/Smart-AI-Memory/attune-harness/blob/86fb16f64940d6805430daf77eb8f377ab78398f/docs/release-notes-1.9.0.md)
for the Windows workflow checks and their limits.

## What changes in 1.8.1

- **Use Windows paths with spaces and special characters.** Prepared PowerShell
  commands preserve dollar signs, backticks, apostrophes and Unicode characters
  in setup, plan and repair previews, review intake, and roundtable preparation.
- **Keep following options intact.** Paths with spaces and trailing backslashes
  no longer consume the next option in Windows PowerShell 5.1.

The fix covers Windows PowerShell 5.1 and PowerShell 7. Read the
[1.8.1 release notes](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.8.1/docs/release-notes-1.8.1.md)
and [published release record](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.8.1). See
[the PowerShell command fix](https://github.com/Smart-AI-Memory/attune-harness/pull/364)
for the change and [Work on Windows](#work-on-windows) for existing platform
requirements and limits.

## What changes in 1.8.0

Read the
[release notes](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.8.0/docs/release-notes-1.8.0.md)
and [readiness record](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.8.0/docs/release-readiness-1.8.0.md).

- [**Keep legacy command configurations working.**](#grant-one-command-the-credential-it-needs)
  Full parent environment inheritance remains available through 1.8.0. Its
  earliest removal is 1.9.0. The first notice shipped in 1.6.0.
- [**Keep your existing memory setup.**](#keep-your-existing-memory-setup-working)
  Internal preparation adds guarded projection and source freshness checks.
  Use your existing writer and hooks for Redis publication and session startup.

## Choose a development workflow

Start with the [workflow guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/supported-journeys.md)
to choose a procedure and see what it needs.

- [**Goal-driven development**](#goal-driven-development) starts with the
  outcome you want, then defines the work and checks.
- [**Spec-driven development**](#spec-driven-development) develops and
  reviews requirements before starting work that needs more structure.
- [**How people and AI work together**](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/cli-guide.md#how-people-and-ai-work-together)
  explains how you direct decisions and inspect the results.

<a id="your-first-five-minutes"></a>
<a id="choose-your-first-task"></a>

## Goal-driven development

Start with a small goal in a project you know. For example, ask your assistant:

> Use Harness to help me plan an update to this project. Help me define the
> goal, affected files and checks before we build.

Or:

> Use Harness to review README.md against the project sources. Show me which
> claims are supported and which need attention.

Your assistant prepares the inputs for the selected workflow. Review the proposed
scope, configured participants and checks before accepting the work. Accepting a
plan records the agreed work; starting a build is a separate action. Paid model
calls require their own permission and credentials.

You can also use the commands directly:

| Command | Purpose |
| --- | --- |
| **`init`** | Prepare starter files for a supported workflow. |
| **`plan`** | Develop a plan and accept its scope. |
| **`build`** | Execute accepted tasks and their protected checks. |
| **`review`** | Assess a document against selected evidence. |
| **`fix`** | Repair scoped existing files against a fixed check. |
| **`test`** | Test a captured change and retain the results. |
| **`status`** | Inspect saved progress and results. |
| **`resume`** | Continue authorized remaining work. |

For guided examples, [clarify your feature idea](https://smartaimemory.com/harness/help/goals/#feature-request)
or [build in reviewable steps](https://smartaimemory.com/harness/help/goals/#reviewable-steps).
Each procedure supplies its setup, steps and expected result.

For a complete local example, follow
[your first plan and build](https://github.com/Smart-AI-Memory/attune-harness/blob/c1a70c586749034ef236a163d68914a50f80dcf9/docs/cli-guide.md#complete-your-first-plan-and-build).
Prepare a small calculator change, inspect the scope and checks, accept the
current plan, then start the build separately and read its saved evidence.
The example uses local command participants and makes no model calls.
When you select the trusted Python environment for the example, save the
absolute interpreter path you use for `--interpreter` and its SHA-256 in your
private project notes. Use that value if you need to verify the interpreter
before continuing a saved draft.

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

<a id="advanced-planning-for-spec-driven-development"></a>

## Spec-driven development

Use a specification when the work needs more structure than a short request.
Harness connects requirements to tasks, decisions and checks.

1. **Define the intent.** Record the goal, context, affected files, constraints
   and acceptance criteria.
2. **Develop and challenge the plan.** A configured planner proposes tasks;
   a configured critic examines them against your requirements.
3. **Connect tasks to checks.** Identify what will show that each task met its
   requirements and which tasks depend on earlier work.
4. **Review and accept the scope.** Inspect the proposed work before starting
   the build. Use **`status`** to inspect saved decisions and progress.

Follow [Create a spec with roundtable help](https://smartaimemory.com/harness/help/goals/#project-spec)
for a worked example and review points. A reviewed spec still needs a supported,
accepted plan before a build can start.

The [plan-and-build guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/cli-guide.md#plan-and-build)
explains the procedure. You can also [import a supported Markdown plan](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/cli-guide.md#importing-a-plan-from-another-project)
from another project and review it before acceptance.

<a id="150-scope-full-windows-parity-deferred"></a>
<a id="windows-capabilities-and-remaining-limits"></a>

## Work on Windows

Harness includes Windows implementations for captured testing, build and repair
effects, memory-file reads, saved memory and task storage. Fixed local NTFS and
the route's other input checks still apply. If process shutdown is uncertain,
inspect the saved record and original process effects before continuing; an
error does not prove termination or rollback.

Choose a workflow in the [Windows capability table](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/supported-journeys.md#windows-capabilities-and-reliability).
It explains the local NTFS setup and the process, storage and recovery conditions
that matter for each task. Check those requirements before relying on concurrent
writes, interruption recovery or power-loss durability.

The merged repair passed installed-package and full-source checks on both
Windows Server 2022 and 2025 with Python 3.12 in PR #320. Separate supplemental
coverage passed in the `windows-latest` job. Windows 11 desktop observations
remain separate from those server results. A later native ARM64 experiment
installed published 1.8.1 with locally built versions of its two pinned
dependencies and completed bounded local workflows. A binary-only native ARM64
install from PyPI alone remains blocked. Read the
[Windows ARM64 results and limits](https://github.com/Smart-AI-Memory/attune-harness/blob/b63b1b4d6990d115d376ae75b1f107e7fec16505/docs/windows-arm64-validation-1.8.1.md);
these checks do not qualify every Windows desktop workflow.

The linked guides define supported workflows and remaining storage and recovery limits. The [Windows reliability reference](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/windows-reliability.md)
provides the detailed requirements and evidence.

<a id="what-the-install-carries"></a>

## Optional integrations

The base package includes forms, document verification, local Markdown
retrieval, testing, MCP serving and token counting. Select the extras you need:

| You need | Package to select |
| --- | --- |
| Base workflows | `attune-harness==1.10.0` |
| Redis-backed memory with an existing configured service | `attune-harness[redis]==1.10.0` |
| Voyage retrieval with an API key and paid API usage | `attune-harness[voyage]==1.10.0` |
| Both Redis and Voyage | `attune-harness[all]==1.10.0` |
| Plan OAuth software profile, with separate consent and execution gates | `attune-harness[plan-oauth]==1.10.0` |

For example, to install the Redis client integration:

```sh
uv tool install --python 3.12 'attune-harness[redis]==1.10.0'
```

Keep quotes around package names containing extras. The `all` profile combines
Redis and Voyage; `plan-oauth` and experimental native memory remain separate.
The plan adapter accepts only macOS arm64 / CPython 3.12.2 with its pinned
optional dependencies. See [participant funding](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/participant-funding.md)
for software limits and the outstanding live qualification.
The [dependency guide](https://smartaimemory.com/harness/help/dependencies/)
lists the exact pins, service requirements and optional provider setup.
Installing an extra does not configure a service or authorize paid calls.
The existing Redis paths passed bounded disposable-service checks during 1.6.0
preparation. The [requirements and verification record](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/redis-option-verification.md)
identifies the tested development wheel, operations and limits. Use qualification
evidence that identifies the exact wheel hash you install; a dependency pin or
offline check alone does not establish a successful live service operation.

### Grant one command the credential it needs

For example, a trusted command participant can declare:

```json
"environment": {"profile": "command-env-v1", "passthrough": ["SERVICE_TOKEN"]}
```

Set `SERVICE_TOKEN` in the dispatching host's environment without putting its
value in the configuration or shared logs. Use an existing absolute executable
path and the participant's normal preparation/acceptance flow. Missing named
variables refuse dispatch. The profile filters environment inheritance; it is
not an operating-system sandbox.

For configurations without an `environment` policy, see [Migrate legacy configurations](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/command-environments.md#migrate-legacy-configurations)
for the deprecation schedule and migration steps.

<a id="keep-a-working-installation"></a>

## Upgrade and keep a rollback path

Install 1.10.0 in a separate Python 3.12 environment before switching a working
setup. Select the same extras you use today. Keep your previous runtime,
original participant configuration, saved tasks, memory sources and writer
and hook settings.

Version 1.5.1 retains its original Python 3.10 minimum and rejects the new command
`environment` field. To return to that version, select its retained runtime and
original configuration. Keep saved approvals and Redis data unchanged. Inspect older saved tasks with
their original runtime first; reinstalling an older package does not undo file
effects or prove that a newer saved task can safely resume in that version.

The [migration guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/migration.md)
covers command-environment grants, memory-reader selection and retained
Attune AI setups. The v1 compatibility contract remains in effect.

<a id="harness-and-attune-ai"></a>

## Keep your existing memory setup working

Harness can read configured memory files, read an existing Redis memory index
and save memories explicitly. Choose a file or Redis backend explicitly for
scratch memory. Redis-backed scratch requires the `redis` extra and reports
`unavailable` if the configured service can't be reached. The optional
generation reader identifies the snapshot and source associated with its results.

Keep the writer and host hooks that maintain and deliver your existing memory.
A complete Redis projection writer and RedisVL adoption remain unfinished.
Version 1.8.0 extends the internal preparation for a future hydration writer.
Use existing writers and hooks for generation publication, cleanup and
automatic recall. Saving a memory and making it available for session recall
are separate steps. Follow the [memory guidance](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/cli-guide.md#memory)
for the path you use.

Use Harness for new work. If you use Attune AI, keep its existing environment
and host setup until you have verified the workflows you depend on.

<a id="graphical-companion-status"></a>

## Browser forms

Use the forms companion to answer questions in an existing task draft, save your
answers, review the request and inspect its accepted content. Ask the person or
agent running Harness for the complete private launcher link and keep the local
launcher running while using the form.

Saving answers, approving a request and opening a saved form do not execute
work. Browser build dispatch and execution resume are unavailable in this
implementation; use the supported CLI workflow after inspecting its saved scope. Follow the [forms guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/supported-journeys.md#inspect-and-recover)
for setup and available controls.

<a id="what-is-qualified-and-what-is-not"></a>
<a id="evidence-and-reliability"></a>

## Understand the results

Read the receipt to see the output, check results and errors. For a document
review, distinguish the source checks from the model's judgments. For a repair
or build, inspect the agreed checks and their results before deciding what to do
next.

Use **`status`** before continuing saved work. If an operation was interrupted
or its effects are uncertain, inspect the recovery guidance before trying it
again. Trusted commands should run in a dedicated checkout; process supervision
is not an operating-system sandbox.

The [published 1.6.0 release record](https://github.com/Smart-AI-Memory/attune-harness/blob/55d61fe2770337e7723f64fa7320ecfd0f7ea386/help/release-1.6.0.json) identifies its
source, distributions and verification boundaries. The [qualification guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/qualification.md)
explains what the software checks cover.

<a id="links"></a>

## About Attune Harness

Patrick Roebuck develops Attune Harness with AI models from OpenAI, Anthropic,
and Google. Commit trailers identify the model or models that contributed to
each commit.

## Documentation archive

The [published 1.5.1 guide](https://smartaimemory.com/harness/help/1-5-1/)
remains available with its original installation instructions and evidence.

The [documentation archive](https://smartaimemory.com/harness/help/archive/)
keeps earlier guides, release records and screenshots under their original
version labels. Use those labels to distinguish historical observations from
current instructions.

[Repository](https://github.com/Smart-AI-Memory/attune-harness) · [Issues](https://github.com/Smart-AI-Memory/attune-harness/issues) · [CLI guide](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.10.0/docs/cli-guide.md)

**Apache License 2.0.**

Built by Patrick Roebuck, working with Codex and Claude.

Contact: [Patrick Roebuck](mailto:patrick.roebuck@smartaimemory.com).
