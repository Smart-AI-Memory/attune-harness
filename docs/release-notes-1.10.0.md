# Attune Harness 1.10.0

Use Python 3.12 or later. Follow the [installation guide](installation.md)
once the package appears on PyPI. Keep your current installation until you
have verified the workflows you use.

## Work with local evidence

- [Compare captured tests](cli-guide.md#review-a-measured-improvement) with
  `attune-harness improve`. Recording a decision does not apply a patch.
- [Prepare a bounded Markdown search](code-first-rag.md#search-local-markdown-with-a-coding-assistant)
  with `retrieval-task --corpus`. The local route needs no provider key.
- [Serve authorized file memory](cli-guide.md#serve-local-memory-to-a-session)
  without Redis. If your configuration selects Redis, it still uses Redis.
- Check the saved revision in Markdown and HTML assessment draft reports.
  In MCP workspace mode, omit `--participant` rather than passing an empty value.

## Upgrade limits

The base installation uses Attune RAG 1.2.2, Verify 0.6.1 and Forms 0.17.0.
Use [read-only status](recovery-workflow.md#operator-commands) for supported
earlier records. Resume work with the matching original runtime.

Legacy command configurations retain full parent environment inheritance.
The earliest removal is 1.11.0. [Configure explicit grants](command-environments.md#migrate-legacy-configurations)
before switching. No new desktop, ARM64 or live provider qualification is implied.
See the [readiness record](release-readiness-1.10.0.md).
