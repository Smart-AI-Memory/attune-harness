# Install Harness and get started

Updated January 2, 2027.

Harness 1.10.1 requires Python 3.12 or later.

Check [published versions](https://pypi.org/project/attune-harness/#history). If 1.10.1 is unavailable, use the [1.10.0 installation guide](https://github.com/Smart-AI-Memory/attune-harness/blob/dcc27a7403ba307a3d989b6a102734bb1a3059e5/docs/installation.md).

[PyPI package for 1.10.1](https://pypi.org/project/attune-harness/1.10.1/).
See the [release notes](release-notes-1.10.1.md) for new workflows and upgrade limits.

Choose your platform below to install with uv and [check a local result](#check-a-local-result). If you already use Harness,
[keep a rollback path](#upgrade-and-keep-a-rollback-path).

Start with the base package. Add [optional integrations](#choose-optional-integrations-when-needed)
when you need them. The
[published 1.6.0 release record](../help/release-1.6.0.json) and
[historical preparation guide](release-preparation-1.6.0.md) retain their
original artifact identities and limits.

<a id="install-with-pipx-or-a-virtual-environment"></a>
<a id="install-180-with-pipx-or-a-virtual-environment"></a>
<a id="install-181-with-pipx-or-a-virtual-environment"></a>

## Install 1.10.1 with pipx or a virtual environment

<a id="macos-installation"></a>

### Install on macOS

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run:

```sh
uv tool install --python 3.12 'attune-harness==1.10.1'
```

Continue to [check a local result](#check-a-local-result).

<a id="linux-installation"></a>

### Install on Linux

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run:

```sh
uv tool install --python 3.12 'attune-harness==1.10.1'
```

Continue to [check a local result](#check-a-local-result). The base install
needs no extras. Keep Harness and Attune AI in separate Python environments
because they require different MCP SDK versions.

### Other isolated installation options

Install an isolated CLI with
[pipx](https://pipx.pypa.io/latest/reference/cli.html):

```sh
pipx install --python python3.12 'attune-harness==1.10.1'
attune-harness
```

On Windows, use the full path to your Python 3.12 executable for `--python`.

To install in a new, dedicated virtual environment on macOS or Linux, run:

```sh
python3.12 -m venv .venv-harness-1101
.venv-harness-1101/bin/python -m pip install 'attune-harness==1.10.1'
.venv-harness-1101/bin/python -m attune_harness
```

<a id="windows-installation"></a>

### Install on Windows

On Windows, open PowerShell in a new folder. Use
[uv](https://docs.astral.sh/uv/getting-started/installation/) to select x64
CPython 3.12. These commands work without the `py` launcher or an activation
script. For a managed tool installation:

```powershell
uv tool install --python cpython-3.12-windows-x86_64-none 'attune-harness==1.10.1'
```

Use [the PowerShell verification steps](../help/get-started.md#powershell-on-windows)
for the managed tool, or follow these dedicated-environment steps:

```powershell
uv venv --python cpython-3.12-windows-x86_64-none .venv-harness-1101
$harnessPython = Join-Path (Get-Location) '.venv-harness-1101\Scripts\python.exe'
uv pip install --python $harnessPython 'attune-harness==1.10.1'
& $harnessPython -c "import sys, sysconfig; from importlib.metadata import version; print(sys.executable, sys.version, sysconfig.get_platform(), version('attune-harness'))"
```

Confirm that the path points inside `.venv-harness-1101` and the output shows
Python 3.12, `win-amd64` and Harness `1.10.1`. Run the demo with the same
interpreter, even if PowerShell can't find the `attune-harness` command.

```powershell
& $harnessPython -m attune_harness
```

An ARM64 device can run x64 Python under emulation. The earlier native ARM64
run used separately built dependencies. See the
[1.8.1 native ARM64 installation results](windows-arm64-validation-1.8.1.md).
The demonstration prints a JSON receipt with `"status": "verified"`. For
platform requirements, see the [Windows capability table](supported-journeys.md#windows-capabilities-and-reliability).

<a id="install-the-runtime"></a>

## Install the 1.7.0 runtime

Use 1.7.0 when reproducing the versioned Help Center walkthroughs and archived
course that name it. The maintained reporting course records its tested runtimes
in the [compatibility results](../training/reporting/assets/compatibility.json).
The [1.7.0 release record](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.7.0)
lists the published files, their hashes and the checks that ran.

If Harness is already installed, inspect its version and path with
`uv tool list --show-paths`. Follow
[Upgrade and keep a rollback path](#upgrade-and-keep-a-rollback-path) before
switching a working installation.

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) if needed.
Select Python 3.12 when installing Harness.

On Windows, the release checks used x64 Python. The binary-only base install
cannot complete on native Windows ARM64 with Python 3.12. See the
[release record](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.7.0)
for the tested configurations.

```sh
uv tool install --python 3.12 'attune-harness==1.7.0'
```

uv manages an isolated environment and exposes the `attune-harness` command;
you do not need to create or activate a project virtual environment. See
[uv's tool guide](https://docs.astral.sh/uv/guides/tools/) for how it manages
executables and dependencies. Keep Harness and Attune AI in separate
environments: they require different MCP SDK versions.

Check the selected installation:

```sh
uv tool list --show-paths
attune-harness --help
```

Expect `attune-harness v1.7.0` in the tool list and the command help with
`init`, `plan`, `build`, `review`, `fix`, `test`, `status` and `resume`.
If the command is not found, follow uv's reported executable-directory guidance
or its tool guide before continuing.

You can also install the base package with
[pipx](https://pipx.pypa.io/latest/reference/cli.html) with
`pipx install --python python3.12 'attune-harness==1.7.0'`, or use
`python -m pip install 'attune-harness==1.7.0'` in a dedicated Python 3.12
virtual environment. On Windows, select the full path to your Python 3.12
executable for pipx's `--python` option.

## Build your first report offline

After checking the installation,
[preview the course from source](../training/README.md#preview-the-course).
Open **Get ready for the course**, then follow **Build your first report**.
The setup creates a separate environment for the published Harness package
and pytest. Download the example and dependencies before working offline.

The lesson uses a disposable Git project and fixed local commands. You
review and accept a plan, authorize the build separately, then check the
resulting HTML report. You can complete it without connecting an assistant,
configuring an API key or calling a model.

## Select Python for module and fixture examples

The `attune-harness` command uses the managed runtime. Commands such as
`python -m attune_harness.gui` and source-checkout fixture scripts also need
that runtime's interpreter; an unrelated `python` command may not contain
Harness. Use the environment path shown beside `attune-harness` in
`uv tool list --show-paths`.

For a normal uv installation, select it on macOS or Linux:

```sh
harness_python="$(uv tool dir)/attune-harness/bin/python"
"$harness_python" --version
"$harness_python" -c "import importlib.metadata; print(importlib.metadata.version('attune-harness'))"
"$harness_python" -m attune_harness
```

On Windows, use PowerShell:

```powershell
$harnessPython = Join-Path (uv tool dir) 'attune-harness\Scripts\python.exe'
& $harnessPython --version
& $harnessPython -c "import importlib.metadata; print(importlib.metadata.version('attune-harness'))"
& $harnessPython -m attune_harness
```

Expect the Python and Harness versions you selected, then a JSON receipt with
status `verified` for the deterministic arithmetic example. If the listed environment is at a different
path, use its `bin/python` on macOS/Linux or `Scripts\python.exe` on Windows.
Substitute that same interpreter for `python` in module and fixture commands
in the linked guides; for example, use `"$harness_python" -m attune_harness.gui`
on macOS/Linux. The GUI still requires an existing registered task and the
documented launch options. Check the selected interpreter's version before
running those examples; no shell activation is needed.

## Choose optional integrations when needed

Select a profile when installing or deliberately updating your managed tool.
Check a new version in a separate environment before replacing a working setup.

| You need | Install |
| --- | --- |
| Forms, verification, local retrieval and the task workflows | `uv tool install --python 3.12 'attune-harness==1.10.1'` |
| Redis memory access, with a separately configured reachable Redis service | `uv tool install --python 3.12 'attune-harness[redis]==1.10.1'` |
| Voyage retrieval, with a Voyage API key and separate paid-call authority | `uv tool install --python 3.12 'attune-harness[voyage]==1.10.1'` |
| Both Redis and Voyage | `uv tool install --python 3.12 'attune-harness[all]==1.10.1'` |

Selecting another profile changes that tool's environment; it does not start a
Redis service, configure credentials or authorize model calls. `all` excludes
both experimental `memory-native` and `plan-oauth`. The separate
**`openai-plan`** adapter requires the explicit `plan-oauth` extra and currently
admits only macOS arm64 / CPython 3.12.2. See
[participant funding](participant-funding.md) for its setup and unqualified live
account, quota and billing boundaries. For native memory and other platform
limits, see the [CLI guide](cli-guide.md) and
[qualification guide](qualification.md).
The Redis profile installs the pinned Python client. Check the
[operation-specific Redis requirements](cli-guide.md#redis-requirements): hydrated
recall needs Search, Functions and existing indexed records; scratch and the saved
mirror have different requirements. The hydration capture, secret-check and
payload-accounting primitives in 1.7.0 are groundwork. Keep existing writers and
host hooks. A supported **`memory hydrate`** command, generation publication and
cleanup, and automatic fresh-session delivery remain unfinished.

## Connect the agent and open a first task

The Python runtime and the agent integration are separate installations.
Choose the host you use:

- **Codex:** Follow the [Harness plugin guide](codex-plugin.md), or the
  [standalone skill instructions](cli-guide.md#codex-skill). Confirm that the
  selected integration uses the runtime checked above.
- **Claude Code:** Follow the marketplace instructions below. The marketplace
  installs the skills; the runtime remains separately installed.
- **Gemini consultation:** Follow [Google Antigravity setup](model-consultation.md#direct-antigravity-seat).
  This is a configured consultation route, not a native Gemini CLI plugin.
- **Direct CLI:** Read [checks and receipts](cli-guide.md#checks-and-receipts)
  or use `attune-harness COMMAND --help` for the chosen task.

### Claude Code marketplace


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

Choose a task in the [goals guide](https://smartaimemory.com/harness/help/goals/).
For a historical walkthrough, use the version and example checkout it names.
Ask the agent or operator running Harness for a fresh practice form and its
complete private launcher link. Saving answers, approving the request and
executing work remain separate actions. Keep the launcher running while using
the form; saved work is stored in its task directory, not in the launcher URL.

## Check a local result

For Windows, use the interpreter shown in the Windows instructions above or
the [managed tool verification](../help/get-started.md#powershell-on-windows).


On macOS or Linux, open a new terminal and check which command will run.

```sh
uv tool list --show-paths
command -v attune-harness
```

Find `attune-harness v1.10.1` in the list. If it's missing, check the install
output before continuing. Compare the path on the `- attune-harness` line
with the result of `command -v`. An older version can pass the same demo.

If the paths differ or `command -v` prints nothing, use the full path on the
`- attune-harness` line under `attune-harness v1.10.1`. Run this command:

```sh
IFS= read -r harness_executable
```

Paste the listed path without quotes and press Enter. Then run:

```sh
test -x "$harness_executable" && "$harness_executable"
```

If the registered executable is missing, check the install output. If uv still
lists the `attune-harness v1.10.1` installation, use the directory in parentheses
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

## Develop from a source checkout


Use the CPython 3.12 patch in `.python-version`. From the repository root, run `uv venv --seed` to create a development environment and `uv run --no-sync python --version` to check the interpreter. Use a separate environment for the native plan adapter, which requires its original macOS arm64 CPython 3.12.2 runtime and pinned dependencies.

## Verify your installation

Confirm that your selected interpreter reports Harness `1.10.1` and that the
arithmetic demo returns `"status": "verified"`. Compare downloaded files with
the [SHA-256 hashes on PyPI](https://pypi.org/project/attune-harness/1.10.1/#files).
Browse the [1.10.1 source files](https://github.com/Smart-AI-Memory/attune-harness/tree/v1.10.1)
or check the [v1.10.1 tag](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.10.1).

The [readiness record](release-readiness-1.10.1.md) describes the preparation checks. The
[1.8.1 ARM64 validation summary](windows-arm64-validation-1.8.1.md) records
the earlier native experiment. A verified arithmetic result does not qualify every
workflow or platform.
The [1.8.0 release](https://github.com/Smart-AI-Memory/attune-harness/releases/tag/v1.8.0)
retains that version's distribution hashes and checks. Earlier observations remain in the
[documentation archive](https://smartaimemory.com/harness/help/archive/).

<a id="validate-160-and-retain-rollback"></a>
<a id="validate-170-and-retain-rollback"></a>

## Upgrade and keep a rollback path

Inspect the current runtime and retain its environment before switching your
host integration. Check 1.10.1 in a separate environment.
Use an unused path. For a historical walkthrough, keep the runtime it
names, including the [1.7.0 setup](#install-the-170-runtime).

On Windows, follow the [PowerShell steps for a new environment](#windows-installation).
On macOS or Linux, run the following commands.

```sh
python3.12 -m venv .venv-harness-1101
.venv-harness-1101/bin/python -m pip install 'attune-harness==1.10.1'
.venv-harness-1101/bin/python -c "from importlib.metadata import version; print(version('attune-harness'))"
.venv-harness-1101/bin/python -m attune_harness
```

Expect version `1.10.1` and a JSON receipt with a verified arithmetic result.
Check the workflow you need before switching a working installation.
If you pinned a version, **`uv tool upgrade`** respects that pin.
Select 1.10.1 explicitly when updating the managed tool.

Keep the old runtime and its original participant registry for rollback.
Version 1.5.1 retains its Python 3.10 minimum and rejects the new command
`environment` field. To roll back, select that retained runtime and its original
registry. Preserve saved tasks, approval records, memory sources, writers, hooks
and Redis data. See the [migration guide](migration.md) before replacing an
existing memory or host path.

## Reproduce the pre-release setup

<a id="select-a-candidate-without-replacing-a-working-runtime"></a>

To reproduce a preparation result, follow the
[installation guide at the release tag](https://github.com/Smart-AI-Memory/attune-harness/blob/v1.7.0/docs/installation.md#select-a-candidate-without-replacing-a-working-runtime)
with the exact rehearsal wheel and interpreter named in the observation.
Use the published wheel for a new installation.

<a id="check-the-1100-candidate"></a>

## Reproduce the 1.10.0 rehearsal

Use the wheel and SHA-256 receipt from the same release build. The build-only
rehearsal provides the `distributions` and `release-evidence` artifacts.
Compare the wheel's SHA-256 with that receipt. In a new Python
3.12 virtual environment, install that local wheel and run the offline example:

```sh
python -m pip install ./attune_harness-1.10.0-py3-none-any.whl
python -c "from importlib.metadata import version; print(version('attune-harness'))"
python -m attune_harness
```

Expect `1.10.0` and a JSON result with status `verified`. The package check
exercises the offline arithmetic example. Use the [readiness record](release-readiness-1.10.0.md)
for the scope of Windows and memory testing.

## Check the 1.8.1 candidate

This historical procedure reproduces release preparation. For a new installation,
follow the [current installation guide](#install-with-pipx-or-a-virtual-environment).
To reproduce a candidate result, use the exact wheel identified in the
[1.8.1 readiness record](release-readiness-1.8.1.md). Match its SHA-256 to that
record before installing.
Keep your working runtime and use an unused environment path. Run one command
at a time from the folder containing the wheel; stop if a command fails.

On macOS or Linux:

```sh
python3.12 -m venv .venv-harness-181-candidate
.venv-harness-181-candidate/bin/python -m pip install ./attune_harness-1.8.1-py3-none-any.whl
.venv-harness-181-candidate/bin/python -c "from importlib.metadata import version; print(version('attune-harness'))"
.venv-harness-181-candidate/bin/python -m attune_harness
```

On Windows, replace the example path with your selected x64 Python 3.12
executable. Check the version and platform first; continue only when they show
Python 3.12 and `win-amd64`. Then create the candidate environment:

```powershell
$HarnessPython = 'C:\path\to\Python312\python.exe'
& $HarnessPython -c "import sys, sysconfig; print(sys.version); print(sysconfig.get_platform())"
& $HarnessPython -m venv .venv-harness-181-candidate
& '.\.venv-harness-181-candidate\Scripts\python.exe' -m pip install .\attune_harness-1.8.1-py3-none-any.whl
& '.\.venv-harness-181-candidate\Scripts\python.exe' -c "from importlib.metadata import version; print(version('attune-harness'))"
& '.\.venv-harness-181-candidate\Scripts\python.exe' -m attune_harness
```

Use the PowerShell call operator `&` before a variable or quoted executable
path. A launcher version tag alone does not establish the interpreter architecture.

Expect `1.8.1` and a JSON receipt with status `verified`. The arithmetic example
makes no model calls. Record the wheel hash, source commit, Python version and
architecture, operating system and result. This checks the local installation;
read the readiness record and [Windows capability table](supported-journeys.md#windows-capabilities-and-reliability)
for the separately tested workflows and remaining limits.

## Check the 1.8.0 candidate

To reproduce the 1.8.0 release preparation, use the wheel from the reviewed
build. Match its SHA-256 to the build record before installing. Keep the
published 1.7.0 environment available.
For example, from the directory containing the wheel, use a new environment
on macOS or Linux:

```sh
python3.12 -m venv .venv-harness-180
.venv-harness-180/bin/python -m pip install ./attune_harness-1.8.0-py3-none-any.whl
.venv-harness-180/bin/python -c "from importlib.metadata import version; print(version('attune-harness'))"
.venv-harness-180/bin/python -m attune_harness
```

Expect `1.8.0` and a JSON receipt with status `verified`. This arithmetic
example makes no model calls. Record the wheel hash, source commit and
platform with the result. See the [1.8.0 readiness record](release-readiness-1.8.0.md)
for the remaining qualification and publication steps.

For a new installation, follow
[Install Harness with pipx or a virtual environment](#install-with-pipx-or-a-virtual-environment).
