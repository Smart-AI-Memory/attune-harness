# Harness 1.9.0 release notes

Harness 1.9.0 requires Python 3.12 or later. The base package includes
Attune Forms 0.17.0, Attune Verify 0.6.1 and Attune RAG 1.2.0.
See the [installation guide](installation.md) and the
[release readiness record](release-readiness-1.9.0.md).

## Review legacy plans before approval

When you import a legacy task with a nonempty `<context>` block, Harness shows
the unmapped content in the preview and blocks approval. Move the requirements
into supported work intent or task fields, remove the unmapped block, then run
`plan --reimport` with the current checkpoint. Review the new checkpoint before
approving the plan. [Legacy context guide](cli-guide.md#resolve-unmapped-legacy-task-context)

## Inspect reviews created with Verify 0.6.0

Use `inspect-review` to read supported historical Verify 0.6.0 records.
Resume requires the saved engine profile to match the current dependencies.
Keep the environment that created the task if you intend to resume it.
[Recovery workflow](recovery-workflow.md)

## Keep existing command configurations working

Commands that omit `environment` continue to inherit the parent environment
through 1.9.0. Their warning gives 1.10.0 as the earliest removal release.
To migrate a participant, configure the `command-env-v1` profile and name the
variables the command needs. [Migration procedure](command-environments.md#migrate-legacy-configurations)

## Use local memory on Windows

Harness can recall configured local Markdown sources, resolve the full source
behind a result and refresh after a source changes. These file operations work
offline. The 1.9.0 Windows checks cover stale references and preservation of
the source files under Windows PowerShell 5.1 and PowerShell 7. Other new checks
cover saved-store history and handing captured tests to a repair workflow.
[Windows capability guide](supported-journeys.md#windows-capabilities-and-reliability)

File-backed scratch and Redis-backed shared memory retain their existing
capabilities. Select the file backend for local scratch, and configure a Redis
service when you need its shared features. [Memory configuration](cli-guide.md#redis-requirements)
