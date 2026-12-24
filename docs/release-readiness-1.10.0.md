# Harness 1.10.0 readiness record

This record covers release preparation, not publication. Use the
[runbook](release-runbook.md) for the final signed commit, installed-wheel
qualification, rehearsal and published distribution hashes.

| Journey | Guidance and expected result |
| --- | --- |
| Install on Python 3.12 | The [installation guide](installation.md), [Get Started](../help/get-started.md) and [Dependencies](../help/dependencies.md) target 1.10.0. Verify the offline arithmetic result and match the three Attune pins to the wheel. |
| Inspect older work | [Recovery](recovery-workflow.md#operator-commands) retains read-only access for matching older profiles. Do not use inspection as permission to resume. |
| Serve file memory and search Markdown | [Local memory](cli-guide.md#serve-local-memory-to-a-session) and [bounded retrieval](code-first-rag.md#search-local-markdown-with-a-coding-assistant) use authorized roots. Redis and Voyage retain their separate requirements. |
| Compare a proposed change | [Improve](cli-guide.md#review-a-measured-improvement) compares captured runs and records a decision without applying changes. |
| Use legacy commands | The [register](deprecations.json) and runtime notice retain inheritance through 1.10.0. The earliest removal is 1.11.0. |

## Local preparation

On Windows with Python 3.12.16, the local wheel and source distribution
passed strict Twine checks. The no-dependency install refused unsupported
operations. The normal install completed the offline journey with no model
calls using an isolated temporary directory. The first run stopped when a
source directory changed during memory refresh.

The rebuilt Windows wheel uses CRLF in its embedded README. All 534 lines
matched the revised source text, but the strict comparison failed. Do not publish without
a passing install-guidance receipt from the Ubuntu rehearsal of the final
commit. The local artifacts are not publishing inputs.

Keep [1.9.0 evidence](release-readiness-1.9.0.md) and older course results
under their original versions. The release tag, PyPI links, public Help and
Learn pages, training derivatives and marketplace update require separate
verification. Do not treat preview links as published destinations.
