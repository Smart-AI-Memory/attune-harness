# Harness 1.10.0 host plugin manifests

Shared skills and MCP configuration for Claude Code and Codex. These manifests
accompany the 1.10.0 Python package. The
[Claude marketplace catalog](../../.claude-plugin/marketplace.json) pins the
published release tag and commit used for plugin installs.
Check the catalog for the selected version and pinned source commit.
The independent `plugins/attune-harness` Codex package retains its own 0.1.0
version. These plugin files are separate from the Python wheel.

The MCP process launches `attune-harness mcp-serve --workspace` from the host
project working directory. Put the tested candidate environment's `bin` (or
Windows `Scripts`) on the launching host's PATH. A normal 0.6.0 executable lacks
`--workspace` and will refuse startup. Do not replace a retained evidence venv.
For hosts that do not launch in the project root, configure explicit `--project`
and a fresh `--state-dir` in their local server registration. State directories
are unique per process by default; inspect their `record.json` with
`attune-harness mcp-inspect <directory>`. No provider SDK/model is called.

Both `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` point at the
shared skills. Load the local directory using the host's plugin installation
flow. No marketplace is published or user settings changed by these files.
Validate each host in a fresh session; static manifest checks are not a display
acceptance receipt. Confirm the three workspace tools, open Spec intake, observe
the widget or Markdown fallback, submit a bound action and verify a replay is
refused. Keep all cold/warm display trial results when measuring acceptance.

Lifecycle gates remain M3: the server refuses lifecycle events, resume and task execution publication. Spec can create and display drafts but cannot enter execution. Roundtable is M4. Memory saving,
opportunities automation and enhanced prompts are still separate follow-on
work. Cross-review and smart-test are adapted host workflows and do not claim
parity with legacy paid tools. Existing approvals remain required.

[Captured testing](../../docs/cli-guide.md#test-this-change) supports POSIX and
Windows. On Windows 11 Pro, the packaged Claude Code smart-test skill previewed
a change, ran the approved pytest check and inspected the saved passing receipt.
To display that run as an accepted Spec result, the plan must contain the
matching acceptance. That presentation step still needs a native Windows check.

Result presentation requires both a persisted task-content binding and the exact
accepted test-run receipt. Rewriting an accepted task invalidates presentation;
old state without a content binding cannot be upgraded by saving it. An explicitly
authorized `clear_state` reset is required before redoing and reaccepting the task.
The binding detects edits after acceptance persistence; it does not establish
what ran before that save or supply the missing M3 execution authority.

If you replaced the project directory and a fresh test passes, inspect the two
records separately. Run `attune-harness spec present progress --plan <plan>`
to see how many Spec tasks were approved. Run
`attune-harness status <fresh-test-directory>` to see what the new test
observed. The earlier approval still refers to its original test run.
The workspace cannot attach the fresh run to that completed task while resume
is unavailable. Keep the plan and both test directories for review.
